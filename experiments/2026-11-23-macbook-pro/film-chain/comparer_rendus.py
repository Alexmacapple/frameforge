"""Compare deux rendus d'un film, scène par scène, sans exiger des MP4 identiques.

Usage :
  python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport R.json [--changee SCENE]

Sont comparés : durée, nombre d'images, image et son de chaque scène, repères et textes. Une scène
nommée par `--changee` peut différer, et son image ou son son doit différer : sinon le nouveau rendu
est l'ancien. Les textes des autres scènes restent comparés. Une scène va du début de sa phrase au début de la suivante ; la première commence avec le film.

Sans `--changee`, un fichier de sous-titres doit garder le même texte, fins de ligne à part. Avec
`--changee`, les sous-titres de ces scènes sont mis à part et le reste est comparé tel qu'il est écrit,
sans chercher quel style vise quel sous-titre : ce qui change hors des sous-titres est à relire
(`UNVERIFIED`), sauf un bloc `STYLE` ou `REGION` de moins, qui est une perte (issue 132).

Tolérances mesurées le 26 décembre 2026 sur le film de réservation. Chaque image est réduite à
96 × 54 cases ; l'écart est celui de la pire case et de la pire couleur, sur 255. Même Mac : 0. Deux
Mac différents : 4. Réencodage fort (CRF 28) : 12. Image décalée d'un pixel : 116. Le seuil est à 16 :
un détail plus petit qu'une case, comme un chiffre changé en petits caractères, peut passer. Le son est
la différence des deux pistes, en moyenne quadratique par dixième de seconde. Réencodage AAC : -40 dBFS.
AAC à 96 kbit/s : -33, refusé. Volume baissé de 3 dB : -28. Mot coupé : -19. Le seuil est à -34 ; un écart
de volume de 1 dB passe donc.

Les pistes des deux films doivent être les mêmes : nombre, nature, ordre parmi celles de même nature,
langue (sauf pour l'image), rôle et début, compté depuis l'origine commune que FFmpeg retire. Chaque
piste son est comparée à part et à ses vrais instants ; seule, elle peut commencer 0,08 s plus tôt ou
plus tard. Le résultat est `UNVERIFIED` si une piste ne se lit pas sans faute, si un autre de ses
réglages ou un titre de chapitre a changé, si ce qui ne se mesure pas n'a pas les mêmes paquets, ou si
le film d'avant n'est pas à 30 images par seconde (issue 131).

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
from check_manifest import CLOCK, cues

COLONNES, LIGNES = 96, 54
VALEURS = 3 * COLONNES * LIGNES
CADENCE = 30
ECHANTILLONS = 48000
ECART_IMAGE = 16
TRANCHE = ECHANTILLONS // 10
ECART_SON_DBFS = -34.0
ECART_DUREE = 0.08
# Une piste baissée de moitié s'écarte de son propre niveau moins 6,02 dB : il lui faut cette marge.
SON_JUGEABLE_DBFS = ECART_SON_DBFS + 6.1
# Le son est replacé à ses instants, à 10 ms près : un retard ou un trou compte comme un écart.
RECALAGE = "aresample=async=1:first_pts=0:min_hard_comp=0.01"
# Deux canaux opposés s'annulent dans leur somme : leur différence est mesurée aussi.
MELANGES = {1: ["c0"], 2: ["0.5*c0+0.5*c1", "0.5*c0-0.5*c1"]}
CODES = {"PASS": 0, "FAIL": 1, "UNVERIFIED": 2}
# Faits de ffprobe déjà comparés à part, ou qui ne disent que la place ou la date de la piste.
HORS_FAITS = {
    *("index", "id", "étiquette creation_time"),
    *("disposition", "start_time", "start_pts"),
}
# Faits qu'un réencodage sain change, relevés le 2 janvier 2027. Tout autre fait doit être le même.
REENCODAGE = {
    *("codec_name", "codec_long_name", "codec_tag", "codec_tag_string", "mime_codec_string"),
    *("profile", "level", "extradata_size", "initial_padding", "étiquette encoder"),
    *("bit_rate", "bits_per_raw_sample", "sample_fmt", "sample_rate", "time_base"),
    *("duration", "duration_ts", "nb_frames", "has_b_frames", "coded_height"),
    *("is_avc", "nal_length_size", "view_ids_available", "view_pos_available"),
}  # fmt: skip
NATURES = {
    "video": "vidéo",
    "audio": "son",
    "subtitle": "sous-titres",
    "data": "données",
}
PRESENTATION = ("STYLE", "REGION")
MINUTAGE_SRT = re.compile(rf"{CLOCK}[ \t]*-->[ \t]*{CLOCK}")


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


def trop_loin(a, b):
    """Deux instants écartés de plus que la tolérance, en microsecondes entières."""
    return round(abs(a - b) * 1e6) > round(ECART_DUREE * 1e6)


def pistes(video):
    """Ce que ffprobe dit de chaque piste, rangée par nature : « son 2 » est le deuxième son."""
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters",
             "-of", "json", str(video)],
            timeout=60,
        )
    )  # fmt: skip
    # FFmpeg retire cet instant à toutes les pistes : décalées ensemble, elles n'ont pas changé.
    origine = float(lu["format"]["start_time"])
    # Les paquets ne livrent pas tous les titres des chapitres, qui sont ceux du film entier.
    titres = [chapitre.get("tags", {}).get("title") for chapitre in lu["chapters"]]
    inventaire, rangs = {}, Counter()
    for piste in lu["streams"]:
        nature = NATURES.get(piste["codec_type"], piste["codec_type"])
        rangs[nature] += 1
        etiquettes = piste.pop("tags", {})
        langue = etiquettes.pop("language", "und")
        role = "+".join(r for r, actif in piste["disposition"].items() if actif)
        if piste.get("codec_name") == "h264":
            # La norme H.264 lit une plage de couleurs non annoncée comme réduite, « tv ».
            piste.setdefault("color_range", "tv")
        cle = f"{nature} {rangs[nature]}"
        inventaire[cle] = {
            "nom": f"{cle} (langue {langue}, rôle {role or 'aucun'})",
            "codec_type": piste["codec_type"],
            "index": piste["index"],
            "rang": rangs[nature] - 1,
            "langue": langue,
            "role": role or "aucun",
            "debut": float(piste["start_time"]) - origine,
            "canaux": piste.get("channels"),
            "faits": {**piste, **{f"étiquette {e}": v for e, v in etiquettes.items()}},
        }
    inventaire["vidéo 1"]["faits"]["chapitres"] = titres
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
        if trop_loin(a["debut"], b["debut"]):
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


def lisible(video, index):
    """La piste se décode jusqu'au bout sans que FFmpeg signale une seule faute.

    Sans `-nofind_stream_info`, les fautes du début des autres pistes lui seraient attribuées.
    """
    lu = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-nofind_stream_info", "-i", str(video),
         "-map", f"0:{index}", "-c:s", "text", "-f", "null", "-"],
        check=False, capture_output=True, timeout=1800,
    )  # fmt: skip
    return not lu.returncode and not lu.stderr


def ecart_son(avant, apres, duree, retard, rang, melange, rendu="c0-c1"):
    """Différence d'un mélange de canaux entre les deux films, échantillon par échantillon.

    La plus courte est prolongée par du silence : une voix coupée doit donner un écart.
    """
    mono = (
        f"{RECALAGE},pan=mono|c0={melange},"
        f"aformat=channel_layouts=mono:sample_rates={ECHANTILLONS},"
        f"apad=whole_dur={duree + 1:.3f}"
    )
    filtre = (
        f"[0:a:{rang}]{mono}[a];[1:a:{rang}]asetpts=PTS-{retard:.6f}/TB,{mono}[b];"
        f"[a][b]amerge,pan=mono|c0={rendu}"
    )
    return array.array(
        "h",
        ffmpeg("-i", str(avant), "-i", str(apres), "-filter_complex", filtre,
               "-f", "s16le", "-"),
    )  # fmt: skip


def niveaux(son, bornes):
    """Niveau de l'écart dans chaque scène."""
    instants = [round(borne * ECHANTILLONS) for borne in bornes]
    return [dbfs(son[debut:fin]) for debut, fin in pairwise(instants)]


def presence(video, piste, duree, bornes, retard=0):
    """Niveau d'une piste son dans chaque scène, `retard` retiré, mélange le plus fort retenu."""
    reglage = video, video, duree, retard, piste["rang"]
    sons = [ecart_son(*reglage, m, rendu="c1") for m in MELANGES[piste["canaux"]]]
    return [max(scene) for scene in zip(*(niveaux(son, bornes) for son in sons))]


def juger_son(avant, apres, a, b, duree, retard, bornes):
    """Écart d'une piste son dans chaque scène, pire mélange retenu, et ce qui empêche d'en juger."""
    canaux = a["canaux"]
    if canaux != b["canaux"]:
        return [], f"{b['canaux']} canaux au lieu de {canaux}"
    if canaux not in MELANGES:
        return [], f"{canaux} canaux, mesure prévue pour 1 ou 2"
    force = max(presence(avant, a, duree, bornes))
    reglage = avant, apres, duree, retard, a["rang"]
    ecarts = [niveaux(ecart_son(*reglage, m), bornes) for m in MELANGES[canaux]]
    faible = f"son trop faible pour être jugé ({force:.0f} dBFS)"
    return (
        [max(scene) for scene in zip(*ecarts)],
        faible if force <= SON_JUGEABLE_DBFS else "",
    )


def juger_pistes(avant, apres, pistes_a, pistes_b, duree, retard, bornes):
    """Écart de chaque son par scène, réserves sur les faits lus, et pistes non jugées."""
    sons, reserves, inconnues = {}, [], []
    for cle, a in pistes_a.items():
        b, nom, raison = pistes_b[cle], a["nom"], ""
        films = ("avant", avant, a), ("après", apres, b)
        fautes = [quand for quand, film, p in films if not lisible(film, p["index"])]
        if fautes:
            inconnues.append(f"{nom} : lecture impossible ({' et '.join(fautes)})")
            continue
        if a["codec_type"] == "audio":
            son, raison = juger_son(avant, apres, a, b, duree, retard, bornes)
            if son:
                sons[nom] = son
        elif cle != "vidéo 1":
            raison = "contenu changé, que rien ne mesure ici"
        hors = HORS_FAITS
        if not raison or not memes_paquets(avant, apres, a, b):
            hors = hors | REENCODAGE
            if raison:
                inconnues.append(f"{nom} : {raison}")
        faits_a, faits_b = a["faits"], b["faits"]
        reserves += [
            f"{nom} : {fait} « {faits_b.get(fait)} » au lieu de « {faits_a.get(fait)} »"
            for fait in sorted((faits_a.keys() | faits_b.keys()) - hors)
            if faits_a.get(fait) != faits_b.get(fait)
        ]
    return sons, reserves, inconnues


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
    return contenu.removeprefix("\ufeff"), [creneau(s) for s in scenes]


def creneau(scene):
    """Début et fin du sous-titre d'une scène, selon la fiche, en millisecondes entières."""
    return [round(scene["caption"][borne] * 1000) for borne in ("start_s", "end_s")]


def creneaux_hors_scene(fiche):
    """Scènes dont le créneau de sous-titre, selon la fiche, déborde sur une autre scène."""
    scenes = fiche["scenes"]
    debuts = [0, *(round(s["narration"]["start_s"] * 1000) for s in scenes[1:])]
    for scene, debut, suivant in zip(scenes, debuts, [*debuts[1:], math.inf]):
        a, b = creneau(scene)
        if a < debut or b > suivant:
            yield scene["scene_id"]


def genre(nom, contenu):
    """Seuls formats dont l'outil sait reconnaître les sous-titres ; sinon rien."""
    if re.match(r"WEBVTT(?![^ \t\n])", contenu):
        return "webvtt"
    return "srt" if nom.lower().endswith(".srt") else None


def lire_sous_titres(contenu, fenetres, lu_comme):
    """Blocs d'un fichier de sous-titres, tels qu'ils sont écrits : (nature, endroit, bloc).

    N'y figurent ni les sous-titres des scènes annoncées, ni les notes d'un fichier WebVTT.
    """
    if lu_comme is None:
        return [("autre contenu", "format non reconnu", contenu)]
    webvtt, place, blocs = lu_comme == "webvtt", "avant tout sous-titre", []
    for debut, fin, bloc in cues(contenu, whole=True):
        mot = re.match(r"[^ \t\n]*", bloc)[0]
        # Dans un SRT, un minutage incomplet s'affiche avec le sous-titre d'avant.
        if debut >= 0 and (webvtt or MINUTAGE_SRT.search(bloc)):
            # Même mis à part, un sous-titre situe les blocs qui le suivent.
            place = f"après le sous-titre à {debut:.3f} s"
            d, f = round(debut * 1000), round(fin * 1000)
            # 2 ms de marge, sans prendre un sous-titre qui finit ou commence à la borne.
            if not any(
                a - 2 <= d <= f <= b + 2 and d < b and a < f for a, b in fenetres
            ):
                endroit = f"sous-titre à {debut:.3f} s"
                if not webvtt:
                    # La valeur d'un numéro de SRT ne compte pas ; son absence, si.
                    bloc, numero = re.subn(r"\A[0-9]+\n", "", bloc)
                    endroit += "" if numero else ", sans numéro"
                blocs.append(("sous-titre", endroit, bloc))
        elif not webvtt or mot != "NOTE" or "-->" in bloc:
            nature = mot if mot in PRESENTATION else "autre contenu"
            blocs.append((nature, f"{nature} {place}", bloc))
    return blocs


def montrer(valeur):
    """Valeur citée dans un message, sauf longue, ou qui peut porter un chemin ou une adresse."""
    if len(valeur) > 80 or re.search(r"(?<!<)/|[\\@]", valeur):
        return f"{len(valeur)} caractères non recopiés"
    return repr(valeur) if valeur else "rien"


def ecarts_sous_titres(nom, avant, apres):
    """Différences établies entre deux fichiers, puis celles qu'une personne doit relire."""
    etablis, doutes, absent = [], [], ("", "")
    genres = {genre(nom, contenu) for contenu, _ in (avant, apres)}
    # Deux formats différents ne se comparent pas bloc à bloc.
    lu_comme = genres.pop() if len(genres) == 1 else None
    avant, apres = (lire_sous_titres(*x, lu_comme) for x in (avant, apres))
    for nature in ("sous-titre", *PRESENTATION, "autre contenu"):
        a, b = ([lu[1:] for lu in blocs if lu[0] == nature] for blocs in (avant, apres))
        perdu = nature in PRESENTATION and len(a) > len(b)
        messages = etablis if nature == "sous-titre" or perdu else doutes
        for _, i, j, k, l in SequenceMatcher(None, a, b).get_opcodes():
            for (ici, x), (la, y) in zip_longest(a[i:j], b[k:l], fillvalue=absent):
                lignes = [(x, y)]
                if x and y:
                    lignes = zip_longest(x.split("\n"), y.split("\n"), fillvalue="")
                # La première ligne qui diffère ; si aucune ne diffère, l'endroit.
                attendu, lu = next((p for p in lignes if p[0] != p[1]), (ici, la))
                if attendu != lu:
                    message = f"attendu {montrer(attendu)}, lu {montrer(lu)}"
                    messages.append(f"{nom}, {ici or la} : {message}")
    if avant != apres and not etablis and not doutes:
        doutes.append(f"{nom} : mêmes blocs, dans un autre ordre")
    relire = "à relire : l'outil ne sait pas ce que cela change"
    return etablis, [f"{doute} ; {relire}" for doute in doutes]


def comparer(avant, apres, changees=()):
    (fiche_a, video_a), (fiche_b, video_b) = lire(avant), lire(apres)
    noms = [s["scene_id"] for s in fiche_a["scenes"]]
    if not noms:
        raise ValueError(f"fiche_sans_scene:{avant.name}")
    for nom in changees:
        if nom not in noms:
            raise ValueError(f"scene_inconnue:{nom}")
    ecarts, reserves, scenes = [], [], []
    duree_a, images_a = duree_et_images(video_a)
    duree_b, images_b = duree_et_images(video_b)
    if trop_loin(duree_a, duree_b) or images_a != images_b:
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
        faits = pistes_a["vidéo 1"]["faits"]
        cadences = {faits["r_frame_rate"], faits["avg_frame_rate"]}
        reguliere = cadences == {f"{CADENCE}/1"}
        bornes = [0, *debuts[1:], duree_a + 1]
        seules = film_guard.one_picture_one_sound(pistes_a.values())
        # Un son seul peut commencer 0,08 s plus tôt ou plus tard ; à plusieurs, aucun ne bouge.
        son_a, son_b = pistes_a["son 1"], pistes_b["son 1"]
        retard = 0 if "son 2" in pistes_a else son_b["debut"] - son_a["debut"]
        sons, reserves, inconnues = juger_pistes(
            video_a, video_b, pistes_a, pistes_b, duree_a, retard, bornes
        )
        sons = {"son" if seules else nom: son for nom, son in sons.items()}
        if not reguliere:
            lues = " et ".join(sorted(cadences))
            inconnues.append(
                f"{pistes_a['vidéo 1']['nom']} : {lues} images par seconde, "
                f"mesure prévue pour {CADENCE}"
            )
        reserves += inconnues
        for rang, nom in enumerate(noms):
            debut, fin = bornes[rang], bornes[rang + 1]
            vues = images[round(debut * CADENCE) : round(fin * CADENCE)]
            image = max(vues) if reguliere else 0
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
            elif not rendue and inconnues:
                reserves.append(f"{nom} : annoncée changée, changement non mesuré")
            elif not rendue:
                ecarts.append(
                    f"{nom} : annoncée changée, aucun changement dans le film"
                )
            elif changes and not seules:
                # Rien ne dit si une description changée avec sa scène est la bonne.
                reserves.append(f"{nom} : à écouter, {' et '.join(changes)} différent")
            elif (
                changes
                # À sa place, puis calé sur le film d'avant : une voix voisine ne cache pas le silence.
                and min(
                    presence(video_b, son_b, duree_a, bornes, recul)[rang]
                    for recul in (0, retard)
                )
                <= ECART_SON_DBFS
            ):
                reserves.append(f"{nom} : à écouter, son devenu muet")
            scenes.append(
                {
                    "scene": nom,
                    "annoncee_changee": nom in changees,
                    "ecart_image": image if reguliere else None,
                    "ecart_son_dbfs": None if niveau == -math.inf else round(niveau, 1),
                    "differences": differences,
                }
            )
    for cote, fiche in (("avant", fiche_a), ("après", fiche_b)) if changees else ():
        reserves += [
            f"{nom} : créneau de sous-titre hors de la scène, fiche d'{cote}"
            for nom in creneaux_hors_scene(fiche)
        ]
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
            if changees and nom != textes_a[0]:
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
