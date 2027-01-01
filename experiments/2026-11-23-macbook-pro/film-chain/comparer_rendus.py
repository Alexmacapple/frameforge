"""Compare deux rendus d'un film, scène par scène, sans exiger des MP4 identiques.

Usage :
  python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport R.json [--changee SCENE]

Sont comparés : durée, nombre d'images, image et son de chaque scène, repères et textes. Une scène
nommée par `--changee` peut différer, et son image ou son son doit différer : sinon le nouveau rendu
est l'ancien. Les textes des autres scènes restent comparés. Une scène va du début de sa phrase au début de la suivante ; la première commence avec le film.

Tolérances mesurées le 26 décembre 2026 sur le film de réservation. Chaque image est réduite à
96 × 54 cases ; l'écart est celui de la pire case et de la pire couleur, sur 255. Même Mac : 0. Deux
Mac différents : 4. Réencodage fort (CRF 28) : 12. Image décalée d'un pixel : 116. Le seuil est à 16 :
un détail plus petit qu'une case, comme un chiffre changé en petits caractères, peut passer. Le son est
la différence des deux pistes, en moyenne quadratique par dixième de seconde. Réencodage AAC : -40 dBFS.
AAC à 96 kbit/s : -33, refusé. Volume baissé de 3 dB : -28. Mot coupé : -19. Le seuil est à -34 ; un écart
de volume de 1 dB passe donc.

Synchronisation (#126). Une scène annoncée changée peut l'être, pas se désynchroniser. Chaque
demi-seconde de voix est cherchée dans le son du film livré, à partir du clip de la fiche, et chaque
changement d'image déclaré dans ses images ; les instants sont ceux du MP4, trous et départ tardif
d'une piste compris. Le fichier synchronisation-reference.json du film donne la tolérance, son origine,
les coupes et les images attendues. Sans lui, ou sans repère exploitable : `UNVERIFIED`.
Relevé du 1er janvier 2027 sur 44 films du dépôt : voix à 0,0 ms de sa place, ressemblance de 0,996 à
1 ; un film révoqué à 50 ms. Une ressemblance sous 0,9, ou égalée ailleurs à 0,02 près, ne date rien.

Sortie : 0 (`PASS`), 1 (`FAIL`), 2 (`UNVERIFIED`, synchronisation sans preuve). Un `PASS` dit que les
rendus se valent, pas qu'ils sont bons.
"""

import argparse
import array
import json
import math
import subprocess
import sys
from itertools import accumulate
from pathlib import Path

from atomic_text import write_text
from check_manifest import cues, is_time

COLONNES, LIGNES = 96, 54
VALEURS = 3 * COLONNES * LIGNES
CADENCE = 30
ECHANTILLONS = 48000
ECART_IMAGE = 16
TRANCHE = ECHANTILLONS // 10
ECART_SON_DBFS = -34.0
ECART_DUREE = 0.08
SYNCHRO = "synchronisation-reference.json"
HERTZ = 2000
MORCEAU, RECHERCHE = HERTZ // 2, HERTZ
RESSEMBLANCE, DOUTE = 0.9, 0.02
VOIX_MUETTE_DBFS = -50
# Au-delà, la recette refuse déjà un son hors de son créneau : une tolérance plus large cacherait tout.
TOLERANCE_MAX = 0.1
CALME, AUTOUR = 0.2, 0.5
ARRONDI = 1e-6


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


def ecarts_image(avant, apres):
    """Pire case de chaque image, de 0 à 255 : rouge, vert et bleu sont comptés à part."""
    filtre = (
        "[0:v]format=gbrp[a];[1:v]format=gbrp[b];[a][b]blend=all_mode=difference,"
        f"scale={COLONNES}:{LIGNES}:flags=area,format=rgb24"
    )
    brut = ffmpeg("-i", str(avant), "-i", str(apres), "-lavfi", filtre,
                  "-f", "rawvideo", "-")  # fmt: skip
    return [max(brut[i : i + VALEURS]) for i in range(0, len(brut), VALEURS)]


def ecart_son(avant, apres, duree):
    """Différence des deux pistes, échantillon par échantillon.

    La plus courte est prolongée par du silence : une voix coupée doit donner un écart.
    """
    mono = (
        f"aformat=channel_layouts=mono:sample_rates={ECHANTILLONS},"
        f"apad=whole_dur={duree + 1:.3f}"
    )
    filtre = f"[0:a]{mono}[a];[1:a]{mono}[b];[a][b]amerge,pan=mono|c0=c0-c1"
    return array.array(
        "h",
        ffmpeg("-i", str(avant), "-i", str(apres), "-filter_complex", filtre,
               "-f", "s16le", "-"),
    )  # fmt: skip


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
    if not scenes:
        return contenu
    if nom == fiche["film"]["transcript_ref"]:
        lignes = contenu.splitlines()
        for scene in scenes:
            if scene["narration"]["text"] in lignes:
                lignes.remove(scene["narration"]["text"])
        return lignes
    fenetres = [(s["caption"]["start_s"], s["caption"]["end_s"]) for s in scenes]
    return [
        repere
        for repere in cues(contenu)
        if not any(
            a - 0.002 <= repere[0] <= repere[1] <= b + 0.002 for a, b in fenetres
        )
    ]


def son_date(media):
    """Son mono où l'échantillon n est à n / HERTZ seconde, selon les horodatages du fichier."""
    filtre = (
        "aresample=async=1:min_hard_comp=0.001:first_pts=0,"
        f"aformat=channel_layouts=mono,aresample={HERTZ}"
    )
    brut = ffmpeg("-copyts", "-i", str(media), "-map", "0:a:0", "-af", filtre,
                  "-f", "f32le", "-")  # fmt: skip
    return array.array("d", array.array("f", brut))


def morceaux(clip):
    """Demi-secondes audibles d'un clip : leur rang et leurs échantillons."""
    rangs = [*range(0, len(clip) - MORCEAU, MORCEAU), max(0, len(clip) - MORCEAU)]
    seuil = MORCEAU * 10 ** (VOIX_MUETTE_DBFS / 10)
    lus = [(rang, clip[rang : rang + MORCEAU]) for rang in rangs]
    return [(rang, m) for rang, m in lus if math.sumprod(m, m) > seuil]


def retrouver(morceau, son, cumul, debut, fin, tolerance):
    """Rang du son le plus ressemblant, ou None s'il n'y en a pas un seul possible."""
    n, force = len(morceau), math.sqrt(math.sumprod(morceau, morceau))
    notes = []
    for rang in range(max(0, debut), min(len(son) - n, fin) + 1):
        energie = cumul[rang + n] - cumul[rang]
        if energie > ARRONDI:
            produit = math.sumprod(son[rang : rang + n], morceau)
            notes.append((produit / (force * math.sqrt(energie)), rang))
    note, place = max(notes, default=(0, None))
    loin = (x for x, rang in notes if abs(rang - place) > tolerance * HERTZ)
    if note < RESSEMBLANCE or max(loin, default=0) > note - DOUTE:
        return None
    return place


def instants_des_images(video):
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "frame=best_effort_timestamp_time", "-of", "json", str(video)],
            timeout=600,
        )
    )  # fmt: skip
    return [float(i["best_effort_timestamp_time"]) for i in lu["frames"]]


def changements(video, instants):
    """Instants où l'image change, et ceux de ces instants qui suivent un moment de calme."""
    filtre = (
        "format=gbrp,tblend=all_mode=difference,"
        f"scale={COLONNES}:{LIGNES}:flags=area,format=rgb24"
    )
    brut = ffmpeg("-i", str(video), "-map", "0:v:0", "-vf", filtre, "-fps_mode",
                  "passthrough", "-f", "rawvideo", "-")  # fmt: skip
    if len(brut) != VALEURS * (len(instants) - 1):
        raise ValueError("images et horodatages en nombre différent")
    tous, debuts = [], []
    for rang, instant in enumerate(instants[1:]):
        if max(brut[rang * VALEURS : (rang + 1) * VALEURS]) > ECART_IMAGE:
            if not tous or instant - tous[-1] > CALME:
                debuts.append(instant)
            tous.append(instant)
    return tous, debuts


def synchronisation(film, video):
    """Défauts, manques et mesures : où le MP4 livré fait entendre et voir ce qui était prévu."""
    problemes, manques, mesures, sons, images = [], [], [], [], []
    film = Path(film)
    if not (film / SYNCHRO).is_file():
        return [], [f"{SYNCHRO} absent : ni tolérance ni repère déclaré"], ""
    try:
        plan = json.loads((film / SYNCHRO).read_text("utf-8"))
        tolerance, coupes, vues = (plan[c] for c in ("tolerance_s", "cuts_s", "images_s"))
        retirees = [str(r) for r in plan.get("removed_refs", [])]
        if not all(is_time(t) for t in (tolerance, *coupes, *vues)):
            raise ValueError("instant ou tolérance illisible")
        if not 0 < tolerance <= TOLERANCE_MAX:
            raise ValueError(f"tolérance hors de 0 à {TOLERANCE_MAX} s")
        if not all(str(plan[c]).strip() for c in ("tolerance_origin", "images_origin")):
            raise ValueError("origine de la tolérance ou des images non déclarée")
        fiche = json.loads((film / "provenance-manifest.json").read_text("utf-8"))
        scenes = [
            (s["scene_id"], s["narration"]["audio_ref"], s["narration"]["start_s"])
            for s in fiche["scenes"]
        ]
        instants = instants_des_images(video)
        depart, son = instants[0], son_date(video)
        cumul = [0, *accumulate(x * x for x in son)]
    except (KeyError, IndexError, TypeError, ValueError, OSError, subprocess.SubprocessError) as erreur:
        raison = f"champ absent {erreur}" if isinstance(erreur, KeyError) else erreur
        return [], [f"synchronisation non mesurable : {raison}"], ""

    def noter(nom, prevu, mesure):
        ecart = mesure - prevu
        sens = "écart" if abs(ecart) < 0.0005 else "en retard de" if ecart > 0 else "en avance de"
        dit = (
            f"{nom} prévu {prevu:.3f} s, mesuré {mesure:.3f} s, "
            f"{sens} {abs(ecart) * 1000:.0f} ms, tolérance {tolerance * 1000:.0f} ms"
        )
        mesures.append(dit)
        if abs(ecart) > tolerance + ARRONDI:
            problemes.append(dit)

    for nom, clip, debut in scenes:
        try:
            audibles = morceaux(son_date(film / clip))
        except ValueError:
            audibles = []
        trouves, perdus = [], []
        for rang, morceau in audibles:
            prevu = debut + rang / HERTZ
            vers = round((prevu + depart) * HERTZ)
            place = retrouver(morceau, son, cumul, vers - RECHERCHE, vers + RECHERCHE, tolerance)
            if place is None and not trouves and not perdus:
                # Une phrase partie loin de sa place, comme deux scènes interverties.
                place = retrouver(morceau, son, cumul, 0, len(son), tolerance)
            if place is None:
                perdus.append(f"{prevu:.3f} s")
            else:
                trouves.append((prevu, place / HERTZ - depart))
        if perdus or not audibles:
            manques.append(f"{nom} : voix sans repère fiable à {', '.join(perdus) or 'aucun instant'}")
        if trouves:
            noter(f"{nom} : voix", *max(trouves, key=lambda t: abs(t[1] - t[0])))
        sons += [(prevu, mesure - prevu) for prevu, mesure in trouves]

    for ref in retirees:
        try:
            audibles = morceaux(son_date(film / ref))
        except ValueError:
            audibles = []
        # Sans limite de doute : présente deux fois, elle est encore là.
        places = [retrouver(m, son, cumul, 0, len(son), math.inf) for _, m in audibles]
        restes = [f"{p / HERTZ - depart:.3f} s" for p in places if p is not None]
        if restes:
            problemes.append(f"{ref} : voix retirée encore présente à {', '.join(restes)}")
        elif not audibles:
            manques.append(f"{ref} : voix retirée illisible ou muette")
        else:
            mesures.append(f"{ref} : voix retirée absente")

    try:
        tous, debuts = ([d - depart for d in dates] for dates in changements(video, instants))
    except ValueError as erreur:
        tous, debuts = [], []
        manques.append(f"image : {erreur}")
    for prevu in vues:
        proches = [d for d in debuts if abs(d - prevu) <= AUTOUR]
        a_l_heure = any(abs(d - prevu) <= tolerance + ARRONDI for d in tous)
        if len(proches) == 1 and a_l_heure and abs(proches[0] - prevu) > tolerance + ARRONDI:
            # L'image change bien à l'instant prévu, mais elle bougeait déjà : rien n'est daté.
            manques.append(f"image : mouvement déjà commencé autour de {prevu:.3f} s")
        elif len(proches) == 1:
            noter("image :", prevu, proches[0])
            images.append((prevu, proches[0] - prevu))
        else:
            manques.append(f"image : {len(proches)} changement(s) autour de {prevu:.3f} s, un seul attendu")

    # Chaque côté d'une coupe, puis chaque scène de la fiche : une coupe oubliée se voit ainsi.
    coupees = [0, *sorted(coupes), math.inf]
    jouees = [0, *(debut for _, _, debut in scenes[1:]), math.inf]
    zones = [*zip(coupees, coupees[1:]), *zip(jouees, jouees[1:])]
    for debut, fin in dict.fromkeys(zones):
        ici = [[e for t, e in reperes if debut <= t < fin] for reperes in (sons, images)]
        for quoi, ecarts in zip(("de voix", "d'image"), ici):
            if not ecarts:
                jusque = "la fin" if fin == math.inf else f"{fin:.3f} s"
                manques.append(f"aucun repère {quoi} mesuré entre {debut:.3f} s et {jusque}")
        pires = [abs(a - b) for a in ici[0] for b in ici[1]]
        seuls = all(abs(e) <= tolerance + ARRONDI for e in (*ici[0], *ici[1]))
        if seuls and max(pires, default=0) > tolerance + ARRONDI:
            problemes.append(
                f"son et image séparés de {max(pires) * 1000:.0f} ms après {debut:.3f} s, "
                f"tolérance {tolerance * 1000:.0f} ms"
            )
    return problemes, manques, " ; ".join(mesures)


def comparer(avant, apres, changees=()):
    (fiche_a, video_a), (fiche_b, video_b) = lire(avant), lire(apres)
    noms = [s["scene_id"] for s in fiche_a["scenes"]]
    for nom in changees:
        if nom not in noms:
            raise ValueError(f"scene_inconnue:{nom}")
    ecarts, scenes = [], []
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
    if not ecarts:
        images, son = (
            ecarts_image(video_a, video_b),
            ecart_son(video_a, video_b, duree_a),
        )
        bornes = [0, *debuts[1:], duree_a + 1]
        for rang, nom in enumerate(noms):
            debut, fin = bornes[rang], bornes[rang + 1]
            image = max(images[round(debut * CADENCE) : round(fin * CADENCE)])
            niveau = dbfs(son[round(debut * ECHANTILLONS) : round(fin * ECHANTILLONS)])
            a, b = fiche_a["scenes"][rang], fiche_b["scenes"][rang]
            differences = []
            if image > ECART_IMAGE:
                differences.append(f"{nom} : image différente ({image} sur 255)")
            if niveau > ECART_SON_DBFS:
                differences.append(f"{nom} : son différent ({niveau:.0f} dBFS)")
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
        ecarts += [
            f"{nom} : contenu différent"
            for nom in textes_a
            if hors_scenes(avant, fiche_a, nom, changees)
            != hors_scenes(apres, fiche_b, nom, changees)
        ]
    decales, non_verifies, mesures = [], [], ""
    # Un défaut présent des deux côtés ne fait aucune différence : un film qui déclare ses repères
    # est toujours mesuré.
    if changees or (apres / SYNCHRO).is_file():
        decales, non_verifies, mesures = synchronisation(apres, video_b)
        ecarts += decales
    return {
        "statut": "FAIL" if ecarts else "UNVERIFIED" if non_verifies else "PASS",
        "duree_s": [duree_a, duree_b],
        "images": [images_a, images_b],
        "scenes": scenes,
        "ecarts": ecarts,
        "synchronisation": {"non_verifie": non_verifies, "mesures": mesures},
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
        print(json.dumps({"statut": "FAIL", "raison": str(erreur)}, ensure_ascii=False))
        return 1
    write_text(
        options.rapport, json.dumps(rapport, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
    return {"FAIL": 1, "UNVERIFIED": 2, "PASS": 0}[rapport["statut"]]


if __name__ == "__main__":
    sys.exit(main())
