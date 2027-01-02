"""Compare deux rendus d'un film, scène par scène, sans exiger des MP4 identiques.

Usage :
  python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport R.json [--changee SCENE]

Sont comparés : durée, nombre d'images, image et son de chaque scène, repères et textes. Une scène
nommée par `--changee` peut différer, et son image ou son son doit différer : sinon le nouveau rendu
est l'ancien. Les textes des autres scènes restent comparés. Une scène va du début de sa phrase au début de la suivante ; la première commence avec le film.

Sans `--changee`, un fichier de sous-titres doit garder le même texte, fins de ligne à part. Avec
`--changee`, les sous-titres des autres scènes doivent garder texte, balises, temps, place, styles et
régions. Un style écrit autrement, ou dont rien ne dit qui il vise, donne `UNVERIFIED` (issue 132).

Tolérances mesurées le 26 décembre 2026 sur le film de réservation. Chaque image est réduite à
96 × 54 cases ; l'écart est celui de la pire case et de la pire couleur, sur 255. Même Mac : 0. Deux
Mac différents : 4. Réencodage fort (CRF 28) : 12. Image décalée d'un pixel : 116. Le seuil est à 16 :
un détail plus petit qu'une case, comme un chiffre changé en petits caractères, peut passer. Le son est
la différence des deux pistes, en moyenne quadratique par dixième de seconde. Réencodage AAC : -40 dBFS.
AAC à 96 kbit/s : -33, refusé. Volume baissé de 3 dB : -28. Mot coupé : -19. Le seuil est à -34 ; un écart
de volume de 1 dB passe donc.

Les pistes des deux films doivent être les mêmes : nombre, nature, ordre parmi celles de même nature,
langue (sauf pour l'image), rôle et début. Quand un film porte autre chose qu'une vidéo et un son,
chaque piste son est comparée à part, canal par canal et à ses vrais instants ; ce qui ne se mesure
pas ainsi doit avoir les mêmes paquets, sinon le résultat est `UNVERIFIED` (issue 131).

Sortie : 0 (`PASS`), 1 (`FAIL`), 2 (`UNVERIFIED` : preuve impossible, à regarder ou à écouter). Un
`PASS` dit que les rendus se valent, pas qu'ils sont bons.
"""

import argparse
import array
import json
import math
import re
import subprocess
import sys
from collections import Counter
from difflib import SequenceMatcher
from itertools import pairwise, zip_longest
from pathlib import Path

import film_guard
from atomic_text import write_text
from check_manifest import cues

COLONNES, LIGNES = 96, 54
VALEURS = 3 * COLONNES * LIGNES
CADENCE = 30
ECHANTILLONS = 48000
ECART_IMAGE = 16
TRANCHE = ECHANTILLONS // 10
ECART_SON_DBFS = -34.0
ECART_DUREE = 0.08
# 6 dB au-dessus du seuil : au-delà, une piste baissée de moitié ou plus dépasse toujours le seuil.
SON_JUGEABLE_DBFS = ECART_SON_DBFS + 6
# Le son est replacé à ses instants, à 10 ms près : un retard ou un trou compte comme un écart.
RECALAGE = "aresample=async=1:first_pts=0:min_hard_comp=0.01"
CODES = {"PASS": 0, "FAIL": 1, "UNVERIFIED": 2}
NATURES = {
    "video": "vidéo",
    "audio": "son",
    "subtitle": "sous-titres",
    "data": "données",
}


def ffmpeg(*arguments):
    lu = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", *arguments],
        check=False,
        capture_output=True,
        timeout=1800,
    )
    if lu.returncode:
        raise ValueError("film_illisible")
    return lu.stdout


def duree_et_images(video):
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
             "-show_entries", "format=duration:stream=nb_read_frames", "-of", "json",
             str(video)],
            timeout=600,
        )
    )  # fmt: skip
    if not lu["streams"]:
        raise ValueError(f"piste_video_absente:{video.name}")
    return float(lu["format"]["duration"]), int(lu["streams"][0]["nb_read_frames"])


def pistes(video):
    """Ce que ffprobe dit de chaque piste, rangée par nature : « son 2 » est le deuxième son."""
    champs = (
        "stream=index,codec_type,channels,start_time:stream_disposition:"
        "stream_tags=language,title,name,handler_name"
    )
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", champs, "-of", "json",
             str(video)],
            timeout=60,
        )
    )  # fmt: skip
    inventaire, rangs = {}, Counter()
    for piste in lu["streams"]:
        nature = NATURES.get(piste["codec_type"], piste["codec_type"])
        rangs[nature] += 1
        titres = piste.get("tags", {})
        langue = titres.pop("language", "und")
        role = "+".join(r for r, actif in piste["disposition"].items() if actif)
        cle = f"{nature} {rangs[nature]}"
        inventaire[cle] = {
            "nom": f"{cle} (langue {langue}, rôle {role or 'aucun'})",
            "codec_type": piste["codec_type"],
            "index": piste["index"],
            "rang": rangs[nature] - 1,
            "langue": langue,
            "role": role or "aucun",
            "debut": float(piste["start_time"]),
            "canaux": piste.get("channels"),
            "titre": ", ".join(f"{t}={titres[t]}" for t in sorted(titres)),
        }
    return inventaire


def ecarts_pistes(avant, apres):
    """Différences établies entre deux inventaires ; celui d'avant dit ce qui est attendu."""
    if avant.keys() != apres.keys():
        attendu, mesure = (
            ", ".join(p["nom"] for p in inventaire.values())
            for inventaire in (avant, apres)
        )
        return [f"pistes : attendu {attendu} ; mesuré {mesure}"]
    ecarts = []
    for cle, a in avant.items():
        b = apres[cle]
        if a["codec_type"] != "video" and a["langue"] != b["langue"]:
            ecarts.append(f"{a['nom']} : langue {b['langue']} au lieu de {a['langue']}")
        if a["role"] != b["role"]:
            ecarts.append(f"{a['nom']} : rôle {b['role']} au lieu de {a['role']}")
        if abs(a["debut"] - b["debut"]) > ECART_DUREE:
            ecarts.append(
                f"{a['nom']} : début à {b['debut']:.3f} s au lieu de {a['debut']:.3f} s"
            )
    return ecarts


def paquets(video, index):
    """Paquets d'une piste, instants et en-tête compris, dans la liste que dresse le garde."""
    liste = film_guard.packets_listing(video).decode()
    return re.findall(rf"^(?:#(\w+) )?{index}[:,](.*)$", liste, re.MULTILINE)


def memes_paquets(avant, apres, a, b):
    try:
        attendus = paquets(avant, a["index"])
        return bool(attendus) and attendus == paquets(apres, b["index"])
    except subprocess.CalledProcessError:
        return False


def ecarts_image(avant, apres):
    """Pire case de chaque image, de 0 à 255 : rouge, vert et bleu sont comptés à part."""
    filtre = (
        "[0:v]format=gbrp[a];[1:v]format=gbrp[b];[a][b]blend=all_mode=difference,"
        f"scale={COLONNES}:{LIGNES}:flags=area,format=rgb24"
    )
    brut = ffmpeg("-i", str(avant), "-i", str(apres), "-lavfi", filtre,
                  "-f", "rawvideo", "-")  # fmt: skip
    return [max(brut[i : i + VALEURS]) for i in range(0, len(brut), VALEURS)]


def ecart_son(avant, apres, duree, piste="a", avant_mono="", rendu="c0-c1"):
    """Différence des deux pistes, échantillon par échantillon.

    La plus courte est prolongée par du silence : une voix coupée doit donner un écart.
    """
    mono = (
        f"{avant_mono}aformat=channel_layouts=mono:sample_rates={ECHANTILLONS},"
        f"apad=whole_dur={duree + 1:.3f}"
    )
    filtre = (
        f"[0:{piste}]{mono}[a];[1:{piste}]{mono}[b];[a][b]amerge,pan=mono|c0={rendu}"
    )
    # Une piste à part doit se lire sans faute : ailleurs, FFmpeg saute ce qu'il ne décode pas.
    strict = ["-xerror"] if avant_mono else []
    return array.array(
        "h",
        ffmpeg(*strict, "-i", str(avant), "-i", str(apres), "-filter_complex", filtre,
               "-f", "s16le", "-"),
    )  # fmt: skip


def niveaux(son, bornes):
    """Niveau de l'écart dans chaque scène."""
    instants = [round(borne * ECHANTILLONS) for borne in bornes]
    return [dbfs(son[debut:fin]) for debut, fin in pairwise(instants)]


def son_a_part(avant, apres, a, b, duree, bornes):
    """Écart d'une piste son dans chaque scène, pire canal retenu, et ce qui empêche d'en juger."""
    canaux = a["canaux"]
    if canaux != b["canaux"]:
        return [], f"{b['canaux']} canaux au lieu de {canaux}"
    if canaux not in (1, 2):
        return [], f"{canaux} canaux, mesure prévue pour 1 ou 2"
    force, ecarts = -math.inf, []
    for canal in range(canaux):
        reglage = duree, f"a:{a['rang']}", f"{RECALAGE},pan=mono|c0=c{canal},"
        force = max(force, dbfs(ecart_son(avant, apres, *reglage, rendu="c0")))
        ecarts.append(niveaux(ecart_son(avant, apres, *reglage), bornes))
    faible = f"son trop faible pour être jugé ({force:.0f} dBFS)"
    return (
        [max(scene) for scene in zip(*ecarts)],
        faible if force <= SON_JUGEABLE_DBFS else "",
    )


def juger_pistes(avant, apres, pistes_a, pistes_b, duree, bornes):
    """Écart de chaque son par scène, et réserves sur ce que la mesure ne sait pas juger."""
    sons, reserves = {}, []
    for cle, a in pistes_a.items():
        b, nom, raison = pistes_b[cle], a["nom"], ""
        if a["titre"] != b["titre"]:
            reserves.append(
                f"{nom} : titre « {b['titre']} » au lieu de « {a['titre']} »"
            )
        if a["codec_type"] == "audio":
            try:
                son, raison = son_a_part(avant, apres, a, b, duree, bornes)
            except ValueError:
                reserves.append(f"{nom} : lecture impossible dans l'un des deux films")
                continue
            if son:
                sons[nom] = son
        elif cle != "vidéo 1":
            raison = "contenu changé, que rien ne mesure ici"
        if raison and not memes_paquets(avant, apres, a, b):
            reserves.append(f"{nom} : {raison}")
    return sons, reserves


def dbfs(valeurs):
    """Niveau de la tranche la plus différente."""
    pire = max(
        (
            sum(v * v for v in valeurs[i : i + TRANCHE]) / TRANCHE
            for i in range(0, len(valeurs), TRANCHE)
        ),
        default=0,
    )
    return 10 * math.log10(pire / 32768**2) if pire else -math.inf


def lire(film):
    fiche = json.loads((film / "provenance-manifest.json").read_text("utf-8"))
    video = film / fiche["film"]["output_ref"]
    if not video.is_file():
        raise ValueError(f"film_absent:{film.name}")
    return fiche, video


def hors_scenes(film, fiche, nom, changees):
    """Contenu d'un fichier de texte, sans ce qui revient aux scènes annoncées changées."""
    if not (film / nom).is_file():
        raise ValueError(f"texte_absent:{film.name}/{nom}")
    contenu = (film / nom).read_text("utf-8")
    scenes = [s for s in fiche["scenes"] if s["scene_id"] in changees]
    if not changees:
        return contenu
    if nom == fiche["film"]["transcript_ref"]:
        lignes = contenu.splitlines()
        for scene in scenes:
            if scene["narration"]["text"] in lignes:
                lignes.remove(scene["narration"]["text"])
        return lignes
    fenetres = [(s["caption"]["start_s"], s["caption"]["end_s"]) for s in scenes]
    return lire_sous_titres(contenu, fenetres)


# Réglages que WebVTT définit, et leurs valeurs possibles. Le reste n'est pas interprété.
POURCENT = r"(?:100(?:\.0+)?|[0-9]{1,2}(?:\.[0-9]+)?)%"
REGLAGES = {
    "vertical": "rl|lr",
    "line": rf"(?:-?[0-9]+|{POURCENT})(?:,(?:start|center|end))?",
    "position": rf"{POURCENT}(?:,(?:line-left|center|line-right))?",
    "size": POURCENT,
    "align": "start|center|end|left|right",
    "region": ".+",
}
REGLAGES_REGION = {
    "id": ".+",
    "width": POURCENT,
    "lines": "[0-9]+",
    "regionanchor": f"{POURCENT},{POURCENT}",
    "viewportanchor": f"{POURCENT},{POURCENT}",
    "scroll": "up",
}
NON_LU = "mots non interprétés"
# Ce qui précède un minutage collé, sans ligne vide : un autre minutage, ou deux lignes.
COLLE = r"(\n[^\n]*-->[^\n]*|\n[^\n]+\n[^\n]+)(?=\n[ \t]*[0-9]+:[0-9:.,]+[ \t]*-->)"
# Mots d'un sélecteur, d'une balise ou d'une valeur : « .nom » est une classe, « #nom » un identifiant.
MOTS = r"[.#]?[\w-]+"
NOMBRE = r"[0-9]+(?:\.[0-9]+)?|\.[0-9]+"
# Deux valeurs de style différentes, écrites de la même de ces façons, n'ont pas le même sens.
ECRITURES = ("[a-z-]+", "#[0-9a-f]{3}", "#[0-9a-f]{6}")


def reglages(texte, definis=REGLAGES):
    """Réglages WebVTT par nom ; le dernier compte. Les mots non interprétés restent ensemble."""
    lus, autres = {}, []
    for mot in re.findall(r"\n|[^ \t\n]+", texte):
        nom, _, valeur = mot.partition(":")
        if re.fullmatch(definis.get(nom, "(?!)"), valeur):
            lus[nom] = valeur
        else:
            autres.append(mot)
    return {**lus, NON_LU: " ".join(autres)}


def net(texte):
    """Texte d'une feuille de style sans ses espaces inutiles ; avec des guillemets, tous comptent."""
    texte = texte.strip(" \t\n")
    if re.search("[\"']", texte):
        return texte
    return re.sub(" ?, ?", ", ", re.sub(r"[ \t\n]+", " ", texte))


def regles(feuille):
    """Déclarations d'une feuille de style : ((sélecteur, propriété), valeur), dans l'ordre."""
    # Un commentaire collé à un mot de chaque côté reste : l'ôter pourrait réunir deux mots.
    seul = r"(?<![^ \t\n;{}])/\*.*?\*/|/\*.*?\*/(?![^ \t\n;{}])"
    feuille = re.sub(seul, "", feuille, flags=re.DOTALL)
    regle = r"([^{}]*)\{([^{}]*)\}"
    if net(re.sub(regle, "", feuille)):
        return [((net(feuille), "feuille non interprétée"), net(feuille))]
    return [
        ((net(selecteur), net(propriete)), net(valeur))
        for selecteur, corps in re.findall(regle, feuille)
        for propriete, _, valeur in (d.partition(":") for d in corps.split(";"))
        if net(propriete)
    ]


def lire_sous_titres(contenu, fenetres):
    """Tout ce qu'un fichier de sous-titres porte, sauf les sous-titres des scènes annoncées."""
    contenu = contenu.removeprefix("\ufeff")
    webvtt = re.match(r"WEBVTT(?![^ \t\n])", contenu) is not None
    if webvtt:
        # Un minutage ouvre un sous-titre, même sans ligne vide ; une seule ligne au-dessus le nomme.
        contenu = re.sub(COLLE, r"\1\n", "\n" + contenu)
    else:
        contenu = re.sub(r"(?m)^[ \t]+$", "", contenu)
    lu = {"webvtt": webvtt, "reperes": [], "styles": [], "regions": {}, "autres": []}
    # Un style ou une région n'agit que dans un fichier WebVTT, avant le premier sous-titre.
    actif = webvtt
    for rang, (debut, fin, dit, lignes, temps, suite) in enumerate(
        cues(contenu, whole=True)
    ):
        if debut is not None:
            actif = actif and not re.search(r"[0-9]:[0-9.]+[ \t]*-->", temps + suite)
            if not any(a - 0.002 <= debut <= fin <= b + 0.002 for a, b in fenetres):
                faits = {"temps": temps, "texte": dit, **reglages(suite)}
                lu["reperes"].append((debut, fin, "".join(lignes), faits))
            elif re.search(r"[0-9]:[0-9.,]+[ \t]*-->", dit):
                lu["autres"] += ["sous-titres collés", *dit.split("\n")]
            continue
        titre, corps = lignes[0].rstrip(" \t"), "\n".join(lignes[1:])
        if webvtt and rang == 0:
            lu["autres"] += lignes[1:] and ["en-tête", *lignes[1:]]
        elif actif and titre == "STYLE":
            lu["styles"] += regles(corps)
        elif actif and titre == "REGION":
            region = reglages(" ".join(lignes[1:]), REGLAGES_REGION)
            lu["regions"][region.get("id", "")] = region
        elif not (webvtt and re.match(r"NOTE(?![^ \t])", titre)):
            lu["autres"] += ["bloc", *lignes]
    return lu


def montrer(valeur):
    """Valeur citée dans un message, sauf longue, ou proche d'un chemin ou d'une adresse."""
    if re.fullmatch(r"(?:[^/\\@]|</){1,80}", valeur):
        return valeur
    return f"{len(valeur)} caractères non recopiés" if valeur else "rien"


def forme(valeur):
    """Écriture d'une valeur, chaque nombre remplacé par zéro, puis ses nombres."""
    nombres = [float(n) for n in re.findall(NOMBRE, valeur)]
    return re.sub(NOMBRE, "0", valeur), nombres


def autre_sens(a, b):
    """Vrai si deux valeurs de style écrites de la même façon diffèrent par un mot ou un nombre."""
    a, b = a.lower(), b.lower()
    if any(re.fullmatch(e, a) and re.fullmatch(e, b) for e in ECRITURES):
        return a != b
    (ecriture_a, nombres_a), (ecriture_b, nombres_b) = forme(a), forme(b)
    return "#" not in a and ecriture_a == ecriture_b and nombres_a != nombres_b


def style_change(cle, styles_a, styles_b, vises):
    """Vrai si cette déclaration a changé à coup sûr, et vise un des sous-titres comparés."""
    if cle in styles_a and cle in styles_b:
        change = autre_sens(styles_a[cle], styles_b[cle])
    else:
        # Perdue ou ajoutée ; peut-être écrite autrement dans ce que l'autre feuille est seule à dire.
        ici, ailleurs = (
            (styles_a, styles_b) if cle in styles_a else (styles_b, styles_a)
        )
        mots = set(re.findall(MOTS, ici[cle]))
        seuls = [set(re.findall(MOTS, v)) for c, v in ailleurs.items() if c not in ici]
        change = not any(
            autres and (mots <= autres or autres <= mots) for autres in seuls
        )
    cibles = [set(re.findall(MOTS, partie)) for partie in cle[0].split(",")]
    return change and any(cible and cible <= mots for cible in cibles for mots in vises)


def ecarts_sous_titres(nom, a, b):
    """Différences établies entre deux lectures, puis celles dont le sens reste à juger."""
    ecarts, reserves = [], []

    def noter(ou, attendu, lu, doute=""):
        message = f"{nom}, {ou} : attendu {montrer(attendu)}, lu {montrer(lu)}"
        if doute:
            reserves.append(f"{message} ({doute})")
        else:
            ecarts.append(message)

    def confronter(ou, x, y, doute=""):
        for cle in {**x, **y}:
            attendu, lu = x.get(cle, ""), y.get(cle, "")
            if attendu == lu:
                continue
            raison = doute
            if cle == NON_LU:
                raison = "effet inconnu"
            elif cle != "texte" and forme(attendu) == forme(lu):
                raison = "peut-être la même valeur"
            noter(f"{ou}, {cle}", attendu, lu, raison)

    if a["webvtt"] != b["webvtt"]:
        noter("en-tête WEBVTT", *("présent" if f["webvtt"] else "" for f in (a, b)))
    styles_a, styles_b = dict(a["styles"]), dict(b["styles"])
    selecteurs = " ".join(selecteur for selecteur, _ in {**styles_a, **styles_b})
    vises, citees = [], set()
    temps_a, temps_b = ([repere[:2] for repere in f["reperes"]] for f in (a, b))
    suite = SequenceMatcher(None, temps_a, temps_b).get_opcodes()
    for _, i, j, k, l in suite:
        paires = zip_longest(a["reperes"][i:j], b["reperes"][k:l])
        for x, y in paires:
            debut, *_ = x or y
            _, _, ident_a, faits_a = x or (None, None, "", {})
            _, _, ident_b, faits_b = y or (None, None, "", {})
            ou = f"sous-titre à {debut:.3f} s" if debut >= 0 else "minutage illisible"
            confronter(ou, faits_a, faits_b)
            if ident_a != ident_b and "#" in selecteurs:
                nomme = any(
                    n and re.search(rf"#{re.escape(n)}(?![\w-])", selecteurs)
                    for n in (ident_a, ident_b)
                )
                doute = "" if nomme else "un style vise un identifiant"
                noter(f"{ou}, identifiant", ident_a, ident_b, doute)
            balises = re.findall("<([^<>]*)>", faits_a.get("texte", ""))
            portes = re.findall(MOTS, " ".join(balises))
            vises.append({"cue", "voice", f"#{ident_a}", *portes})
            citees.add(faits_a.get("region"))
    for cle in {**styles_a, **styles_b}:
        attendu, lu = styles_a.get(cle), styles_b.get(cle)
        if attendu != lu:
            etabli = style_change(cle, styles_a, styles_b, vises)
            doute = "" if etabli else "équivalence ou sous-titres visés non établis"
            ou = f"STYLE {montrer(cle[0])}, {montrer(cle[1])}"
            noter(ou, attendu or "", lu or "", doute)
    if styles_a == styles_b and a["styles"] != b["styles"]:
        reserves.append(f"{nom}, STYLE : mêmes valeurs, ordre ou répétition différents")
    for region in {**a["regions"], **b["regions"]}:
        confronter(
            f"REGION {montrer(region)}",
            a["regions"].get(region, {}),
            b["regions"].get(region, {}),
            "" if region in citees else "aucun sous-titre comparé ne la cite",
        )
    for attendu, lu in zip_longest(a["autres"], b["autres"], fillvalue=""):
        if attendu != lu:
            noter("ligne non interprétée", attendu, lu, "effet inconnu")
            break
    return ecarts, reserves


def comparer(avant, apres, changees=()):
    (fiche_a, video_a), (fiche_b, video_b) = lire(avant), lire(apres)
    noms = [s["scene_id"] for s in fiche_a["scenes"]]
    for nom in changees:
        if nom not in noms:
            raise ValueError(f"scene_inconnue:{nom}")
    ecarts, reserves, scenes = [], [], []
    duree_a, images_a = duree_et_images(video_a)
    duree_b, images_b = duree_et_images(video_b)
    if abs(duree_a - duree_b) > ECART_DUREE or images_a != images_b:
        ecarts.append(
            f"durée : {duree_a:.3f} s et {images_a} images, "
            f"puis {duree_b:.3f} s et {images_b} images"
        )
    debuts = [s["narration"]["start_s"] for s in fiche_a["scenes"]]
    if noms != [s["scene_id"] for s in fiche_b["scenes"]] or debuts != [
        s["narration"]["start_s"] for s in fiche_b["scenes"]
    ]:
        ecarts.append("scènes : liste ou débuts différents")
    pistes_a, pistes_b = pistes(video_a), pistes(video_b)
    memes_natures = pistes_a.keys() == pistes_b.keys()
    if memes_natures and "son 1" not in pistes_a:
        raise ValueError(f"piste_son_absente:{video_a.name}")
    mesurable = memes_natures and not ecarts
    ecarts += ecarts_pistes(pistes_a, pistes_b)
    if mesurable:
        images = ecarts_image(video_a, video_b)
        bornes = [0, *debuts[1:], duree_a + 1]
        seules = film_guard.one_picture_one_sound(pistes_a.values())
        if seules:
            sons = {"son": niveaux(ecart_son(video_a, video_b, duree_a), bornes)}
        else:
            sons, reserves = juger_pistes(
                video_a, video_b, pistes_a, pistes_b, duree_a, bornes
            )
        for rang, nom in enumerate(noms):
            debut, fin = bornes[rang], bornes[rang + 1]
            image = max(images[round(debut * CADENCE) : round(fin * CADENCE)])
            niveau = max((son[rang] for son in sons.values()), default=-math.inf)
            a, b = fiche_a["scenes"][rang], fiche_b["scenes"][rang]
            differences = []
            if image > ECART_IMAGE:
                differences.append(f"{nom} : image différente ({image} sur 255)")
            changes = [s for s in sons if sons[s][rang] > ECART_SON_DBFS]
            differences += [
                f"{nom} : {son} différent ({sons[son][rang]:.0f} dBFS)"
                for son in changes
            ]
            if any(a[cle] != b[cle] for cle in ("narration", "caption")):
                differences.append(f"{nom} : texte ou repères différents")
            # La fiche dit ce qui était voulu ; seul le film dit ce qui a été rendu.
            rendue = image > ECART_IMAGE or niveau > ECART_SON_DBFS
            if nom not in changees:
                ecarts += differences
            elif not rendue:
                ecarts.append(
                    f"{nom} : annoncée changée, aucun changement dans le film"
                )
            elif changes and not seules:
                # Rien ne dit si une description changée avec sa scène est la bonne.
                reserves.append(f"{nom} : à écouter, {' et '.join(changes)} différent")
            scenes.append(
                {
                    "scene": nom,
                    "annoncee_changee": nom in changees,
                    "ecart_image": image,
                    "ecart_son_dbfs": None if niveau == -math.inf else round(niveau, 1),
                    "differences": differences,
                }
            )
    textes_a, textes_b = (
        [f["film"]["transcript_ref"], *f["film"]["caption_refs"]]
        for f in (fiche_a, fiche_b)
    )
    if textes_a != textes_b:
        ecarts.append("sous-titres ou transcription : liste différente")
    else:
        for nom in textes_a:
            a = hors_scenes(avant, fiche_a, nom, changees)
            b = hors_scenes(apres, fiche_b, nom, changees)
            if isinstance(a, dict):
                etablis, doutes = ecarts_sous_titres(nom, a, b)
                ecarts, reserves = ecarts + etablis, reserves + doutes
            elif a != b:
                ecarts.append(f"{nom} : contenu différent")
    return {
        "statut": "FAIL" if ecarts else "UNVERIFIED" if reserves else "PASS",
        "duree_s": [duree_a, duree_b],
        "images": [images_a, images_b],
        "pistes": {
            "avant": [p["nom"] for p in pistes_a.values()],
            "apres": [p["nom"] for p in pistes_b.values()],
        },
        "scenes": scenes,
        "ecarts": ecarts,
        "reserves": reserves,
    }


def main():
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyseur.add_argument("avant", type=Path)
    analyseur.add_argument("apres", type=Path)
    analyseur.add_argument("--rapport", type=Path, required=True)
    analyseur.add_argument("--changee", action="append", default=[], metavar="SCENE")
    options = analyseur.parse_args()
    try:
        if options.rapport.exists():
            raise ValueError("rapport_deja_present")
        rapport = comparer(
            options.avant.resolve(), options.apres.resolve(), options.changee
        )
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as erreur:
        # Un outil absent ou trop lent ne prouve rien, ni pour le film ni contre lui.
        sans_outil = isinstance(erreur, subprocess.TimeoutExpired) or (
            getattr(erreur, "filename", None) in ("ffmpeg", "ffprobe")
        )
        statut = "UNVERIFIED" if sans_outil else "FAIL"
        print(json.dumps({"statut": statut, "raison": str(erreur)}, ensure_ascii=False))
        return CODES[statut]
    write_text(
        options.rapport, json.dumps(rapport, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
    return CODES[rapport["statut"]]


if __name__ == "__main__":
    sys.exit(main())
