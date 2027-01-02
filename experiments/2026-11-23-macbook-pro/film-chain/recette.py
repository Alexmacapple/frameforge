"""Recette du film livré : confronte le MP4 et ses textes à la fiche et à la capture.

Usage :
  python3 recette.py DOSSIER_DU_FILM --rapport RAPPORT.json [--ecouter] [--images DOSSIER]

`--ecouter` fait entendre les phrases, prises dans le MP4, au moteur local de
`controler_narration.py`. `--images` garde pour chaque geste l'image d'avant et l'image d'après.

Quatre statuts : PASS (mesuré et conforme), FAIL (défaut établi), UNVERIFIED (à regarder, à
écouter, ou mesure impossible), NOT_APPLICABLE (rien à contrôler dans ce film). Sortie : 0 tout
passe, 1 au moins un FAIL, 2 aucun FAIL mais des UNVERIFIED. Un PASS n'autorise aucune diffusion.

Seuils relevés le 26 décembre 2026 sur 46 films et 232 phrases : aucun son hors des créneaux,
aucun passage noir, silence interne de 1,12 s au plus, et au moins 0,16 s de silence en fin de
créneau, à un claquement de 16 ms près.
"""

import argparse
import contextlib
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from types import SimpleNamespace

import check_manifest
import content_check
import controler_narration
import narration_paths
from atomic_text import write_text
from build_from_fiche import capture_end

MOTEUR = "http://127.0.0.1:8777"
IMAGES_PAR_SECONDE = 30
ECART_DUREE = 0.08
FIN_DE_CRENEAU, SILENCE_FINAL = 0.15, 0.05
SON_HORS_CRENEAU = 0.1
SILENCE_INTERNE = 1.5
LARGEUR, HAUTEUR = 960, 540
AVANT, APRES = 0.2, 0.3
ECART_VALEUR = 24
VALEURS_CHANGEES = 40
NON_MONTRE = "résultat non montré à l'instant prévu"
PRIVE = {
    "chemin du poste": rb"(?<![\w.])/(?:Users|home)/[A-Za-z0-9._-]+",
    "jeton": rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|(?<![\w-])sk-[A-Za-z0-9_-]{20,}"
    rb"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY",
}
COURRIEL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}")


def ffmpeg(*arguments):
    return subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", *arguments],
        check=False,
        capture_output=True,
        timeout=600,
    )


def sorties(fiche, film):
    """Chaque fichier du lot doit exister et n'être pas vide ; SRT et VTT sont tous deux dus."""
    declares = fiche["film"]
    noms = [
        declares["output_ref"],
        declares["transcript_ref"],
        *declares["caption_refs"],
    ]
    manques = [
        f"{nom} absent ou vide"
        for nom in noms
        if not (film / nom).is_file() or not (film / nom).stat().st_size
    ]
    for suffixe in (".srt", ".vtt"):
        if not any(nom.endswith(suffixe) for nom in declares["caption_refs"]):
            manques.append(f"aucun fichier {suffixe} dans la fiche")
    return manques


def duree(video, attendue):
    donnees = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-select_streams",
                "v:0",
                "-show_entries",
                "format=duration:stream=nb_read_frames",
                "-of",
                "json",
                str(video),
            ],
            timeout=600,
        )
    )
    if not donnees["streams"]:
        return ["piste vidéo absente"]
    reelle = float(donnees["format"]["duration"])
    images = int(donnees["streams"][0]["nb_read_frames"])
    prevues = round(attendue * IMAGES_PAR_SECONDE)
    problemes = []
    if abs(reelle - attendue) > ECART_DUREE:
        problemes.append(f"{reelle:.3f} s au lieu de {attendue} s")
    if images != prevues:
        problemes.append(f"{images} images décodées au lieu de {prevues}")
    return problemes


def fin_du_son(video):
    """Instant où la piste son s'arrête : après lui, le film est muet."""
    lue = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=start_time,duration", "-of", "json", str(video)],
        timeout=60,
    )  # fmt: skip
    piste = json.loads(lue)["streams"][0]
    return float(piste["start_time"]) + float(piste["duration"])


def silences_du_film(mesures, fin_son):
    """Silences mesurés, plus celui qui suit la fin de la piste son, sans compter un instant deux fois."""
    silences, fin = sorted(mesures["silences"]), mesures["duration_s"]
    if fin_son >= fin:
        return silences
    if silences and silences[-1][1] >= fin_son - 0.05:
        return [*silences[:-1], (silences[-1][0], fin)]
    return [*silences, (fin_son, fin)]


def voix(mesures, scenes):
    """Défauts et alertes du son livré, lus contre les créneaux des phrases."""
    creneaux = [
        (n["start_s"], n["start_s"] + n["duration_s"])
        for n in (s["narration"] for s in scenes)
    ]
    silences = sorted(mesures["silences"])

    def silence_entre(debut, fin):
        return sum(max(0.0, min(fin, b) - max(debut, a)) for a, b in silences)

    problemes = [
        motif
        for motif in content_check.failures(mesures, [s["narration"] for s in scenes])
        if motif.startswith(("son_", "voix_"))
    ]
    alertes = []
    for rang, (debut, fin) in enumerate(creneaux, 1):
        absente = f"voix_absente:{rang}" in problemes
        if not absente and silence_entre(fin - FIN_DE_CRENEAU, fin) < SILENCE_FINAL:
            problemes.append(f"voix_coupee:{rang}")
        for a, b in silences:
            # Bords compris : une phrase coupée tôt laisse un silence jusqu'à la fin du créneau.
            depart, muet = max(a, debut), min(b, fin) - max(a, debut)
            if not absente and muet > SILENCE_INTERNE:
                alertes.append(
                    f"silence_interne:{rang} à {depart:.2f} s ({muet:.2f} s)"
                )
    bornes = [0.0, *(x for c in creneaux for x in c), mesures["duration_s"]]
    for debut, fin in zip(bornes[::2], bornes[1::2]):
        if fin - debut - silence_entre(debut, fin) > SON_HORS_CRENEAU:
            problemes.append(f"son_hors_creneau entre {debut:.2f} et {fin:.2f} s")
    return problemes, alertes


def image(video, instant, zoom=1.0):
    """Image en couleurs ; la capture reçoit l'agrandissement que la composition lui donne.

    En gris, un message orange qui devient vert ne changerait presque pas.
    """
    filtre = (
        f"scale={round(LARGEUR * zoom)}:{round(HAUTEUR * zoom)},"
        f"crop={LARGEUR}:{HAUTEUR}:(iw-ow)/2:0,format=rgb24"
    )
    lue = ffmpeg(
        "-ss", f"{instant:.3f}", "-i", str(video), "-frames:v", "1",
        "-vf", filtre, "-f", "rawvideo", "-",
    )  # fmt: skip
    if lue.returncode or len(lue.stdout) != 3 * LARGEUR * HAUTEUR:
        raise ValueError(f"image illisible à {instant:.2f} s")
    return lue.stdout


def resultat_visible(capture_avant, capture_apres, livree):
    """Dit si l'image livrée montre l'état d'après le geste, là où la capture a changé.

    Les valeurs rouges, vertes et bleues sont comptées une à une. Rend None si la capture ne
    change pas assez pour conclure. Une valeur livrée qui ne ressemble
    ni à l'avant ni à l'après est recouverte : titre, sous-titre ou autre élément.
    """
    changes = apres = avant = 0
    for a, b, f in zip(capture_avant, capture_apres, livree):
        if abs(a - b) <= ECART_VALEUR:
            continue
        changes += 1
        vers_avant, vers_apres = abs(f - a), abs(f - b)
        if min(vers_avant, vers_apres) > ECART_VALEUR:
            continue
        if vers_apres < vers_avant:
            apres += 1
        else:
            avant += 1
    if changes < VALEURS_CHANGEES:
        return None
    if apres + avant < changes / 2:
        return "résultat masqué"
    return "" if apres > avant else NON_MONTRE


def gestes(fiche, film, dossier=None):
    """Compare le film à sa capture juste avant et juste après chaque résultat daté du journal."""
    reference = fiche["capture"]["events_ref"]
    filmees = [s for s in fiche["scenes"] if s["shot_type"] != "insert"]
    if not filmees:
        return [], [], 0
    journal = json.loads((film / reference).read_text()) if reference else None
    if journal is None or not check_manifest.journal_is_readable(journal):
        return [], ["journal de capture absent ou illisible"], 0
    instants = {e["name"]: e["script_s"] for e in journal["events"]}
    video, capture = (
        film / fiche["film"]["output_ref"],
        film / fiche["capture"]["media_ref"],
    )
    if not capture.is_file():
        return [], ["capture absente en local"], 0
    zoom = fiche["film"].get("capture_zoom", 1.0)
    fin = capture_end(fiche) - 1 / IMAGES_PAR_SECONDE
    problemes, alertes, vus = [], [], 0
    for scene in filmees:
        nom, resultat = scene["scene_id"], scene["result"]["event"]
        dates = [instants[g] for g in scene["gesture_events"] if g in instants]
        if resultat not in instants or not dates:
            alertes.append(f"{nom} : résultat non daté")
            continue
        avant = max(0.0, min(dates) - AVANT)
        apres = min(fin, instants[resultat] + APRES)
        filmee_avant, filmee_apres = (
            image(capture, avant, zoom),
            image(capture, apres, zoom),
        )
        verdict = resultat_visible(filmee_avant, filmee_apres, image(video, apres))
        # Une attente coupée au montage montre le résultat avant le geste. Un titre qui couvre
        # la zone avant le geste ne gêne pas : seul le résultat déjà présent compte.
        if verdict == "" and (
            resultat_visible(filmee_apres, filmee_avant, image(video, avant))
            == NON_MONTRE
        ):
            verdict = "résultat montré trop tôt"
        # La capture dit si le résultat doit encore être là quand son sous-titre s'en va.
        tard = min(fin, scene["caption"]["end_s"] - 1 / IMAGES_PAR_SECONDE)
        if verdict == "" and tard > apres:
            encore = image(capture, tard, zoom)
            if resultat_visible(filmee_avant, encore, image(video, tard)):
                verdict = "résultat effacé ou masqué avant la fin du sous-titre"
        if dossier:
            for moment, instant in (("avant", avant), ("apres", apres)):
                gardee = ffmpeg(
                    "-n", "-ss", f"{instant:.3f}", "-i", str(video), "-frames:v", "1",
                    str(dossier / f"{nom}-{moment}.png"),
                )  # fmt: skip
                if gardee.returncode:
                    raise ValueError(f"image non gardée : {nom}-{moment}.png")
        if verdict is None:
            alertes.append(f"{nom} : changement trop petit pour être mesuré")
        elif verdict:
            problemes.append(f"{nom} : {verdict} ({apres:.2f} s)")
        else:
            vus += 1
    return problemes, alertes, vus


def metadonnees(fiche, film):
    """Cherche chemins, jetons et adresses dans le MP4 et les textes livrés ou publiés.

    Un courriel peut être fictif : il est à confirmer. Il n'est pas cherché dans les octets du
    MP4, où une suite compressée peut y ressembler, mais dans ses étiquettes.
    """
    declares = fiche["film"]
    video = film / declares["output_ref"]
    etiquettes = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "format_tags:stream_tags:chapter_tags", "-of", "json", str(video)],
        timeout=60,
    )  # fmt: skip
    textes = {
        nom: (film / nom).read_bytes()
        for nom in (
            declares["transcript_ref"],
            *declares["caption_refs"],
            declares["composition_ref"],
            fiche["capture"]["events_ref"],
            "provenance-manifest.json",
        )
        if nom and (film / nom).is_file()
    }
    textes["étiquettes du MP4"] = etiquettes
    problemes = [
        f"{nom} : {nature}"
        for nom, contenu in {**textes, declares["output_ref"]: video.read_bytes()}.items()
        for nature, motif in PRIVE.items()
        if re.search(motif, contenu)
    ]  # fmt: skip
    alertes = [
        f"{nom} : adresse électronique à confirmer"
        for nom, contenu in textes.items()
        if COURRIEL.search(contenu)
    ]
    return problemes, alertes


def en_json(donnees):
    """JSON lisible ; un caractère impossible à écrire en UTF-8 y garde sa forme échappée."""
    texte = json.dumps(donnees, ensure_ascii=False, indent=2) + "\n"
    return texte.encode("utf-8", "backslashreplace").decode("utf-8")


# Onze jours : au-delà, un nombre n'est pas un instant de film.
INSTANT_MAXIMAL = 1_000_000


def extrait_son(video, debut, duree, cible, *options):
    """Écrit en WAV le son d'un passage, calé sur l'horloge du film.

    Sans ce calage, un trou de la piste son, ou une piste qui commence tard, avance tout ce qui suit.
    Tout trou de plus d'un millième de seconde est comblé ; sans `min_hard_comp`, FFmpeg en laisse
    jusqu'à un dixième.
    """
    return ffmpeg(
        "-ss", str(debut), "-i", str(video), "-t", str(duree), "-vn", *options,
        "-af", "aresample=async=1:first_pts=0:min_hard_comp=0.001", str(cible),
    )  # fmt: skip


def longueur(extrait):
    """Durée d'un extrait WAV, comptée dans ses échantillons."""
    with wave.open(str(extrait)) as son:
        return son.getnframes() / son.getframerate()


def sans_repere(video):
    """Dit pourquoi l'instant d'un extrait ne se reporte pas dans ce fichier ; vide s'il s'y reporte."""
    try:
        lu = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries",
                 "format=format_name,start_time:stream=codec_type", "-of", "json", str(video)],
                timeout=60,
            )
        )  # fmt: skip
        en_mp4 = "mp4" in lu["format"]["format_name"].split(",")
        # Passé par le texte : pour float, « false » vaudrait zéro.
        depart = float(str(lu["format"]["start_time"]))
        pistes = sum(piste["codec_type"] == "audio" for piste in lu["streams"])
    except (
        subprocess.SubprocessError,
        AttributeError,
        LookupError,
        TypeError,
        ValueError,
    ):
        return "la forme du fichier est illisible"
    if not en_mp4:
        return "le fichier n'est pas un MP4"
    if pistes != 1:
        return f"le film a {pistes} pistes son"
    # Écrit à l'envers pour refuser aussi un départ qui n'est pas un nombre.
    if not abs(depart) <= 1 / IMAGES_PAR_SECONDE:
        return "le film ne commence pas à zéro"
    return ""


def alerte(rang, scene, ecart, duree, obstacle, empreinte):
    """Un écart à écouter, avec de quoi le retrouver dans ce fichier de film, et dans lui seul."""
    # Le contrôleur arrondit l'instant à 0,01 s : il peut dépasser l'extrait de 5 millièmes.
    if not 0 <= round(ecart["instant_s"] * 1000) <= round(duree * 1000) + 5:
        obstacle = "instant annoncé hors de l'extrait"
    instant_film = round(scene["narration"]["start_s"] + ecart["instant_s"], 3)
    if not obstacle and instant_film >= INSTANT_MAXIMAL:
        obstacle = "la fiche place ce passage hors de tout film"
    repere = "mesuré" if ecart["entendu"] else "estimé"
    return {
        "id": f"phrase-{rang}-mot-{ecart['position'] + 1}",
        "statut": "UNVERIFIED",
        "scene": scene["scene_id"],
        "prevu": ecart["prevu"],
        "entendu": ecart["entendu"],
        "niveau": ecart["niveau"],
        "instant_extrait_s": ecart["instant_s"],
        "instant_film_s": None if obstacle else instant_film,
        "repere": f"impossible : {obstacle}" if obstacle else repere,
        "film_sha256": empreinte,
    }


def annonces(alertes):
    """Ce que le contrôle « parole » dit de ces alertes ; la réécoute le confronte à leur liste."""
    return [
        f"{a['scene']} : prévu « {a['prevu']} », entendu « {a['entendu']} »"
        for a in alertes
    ]


def parole(fiche, film, moteur):
    """Fait entendre chaque phrase telle qu'elle sort du MP4, pas telle que le clip la porte.

    Rend une alerte par écart à écouter, à son instant dans le film.
    """
    video = film / fiche["film"]["output_ref"]
    empreinte, obstacle = check_manifest.sha(video), sans_repere(video)
    longueurs = []
    with tempfile.TemporaryDirectory(prefix="recette-") as temporaire:
        dossier, paires = Path(temporaire), []
        for rang, scene in enumerate(fiche["scenes"], 1):
            phrase, extrait = scene["narration"], dossier / f"{rang}.wav"
            lu = extrait_son(
                video, phrase["start_s"], phrase["duration_s"], extrait, "-ac", "1"
            )
            if lu.returncode:
                raise ValueError(f"extrait illisible : {scene['scene_id']}")
            longueurs.append(longueur(extrait))
            paires.append(
                {
                    "nom": scene["scene_id"],
                    "audio": extrait.name,
                    "texte": phrase["text"],
                }
            )
        liste = dossier / "paires.json"
        liste.write_text(json.dumps(paires, ensure_ascii=False))
        with contextlib.redirect_stdout(sys.stderr):
            rapport = controler_narration.controler(
                SimpleNamespace(
                    film=None,
                    paires=liste,
                    rapport=dossier / "ecoute.json",
                    ecoutes=None,
                    moteur=moteur,
                )
            )
    noms = [scene["scene_id"] for scene in fiche["scenes"]]
    if [clip["nom"] for clip in rapport["clips"]] != noms:
        raise ValueError("le résultat d'écoute ne suit pas les phrases de la fiche")
    return [
        alerte(rang, scene, e, duree, obstacle, empreinte)
        for rang, (scene, duree, clip) in enumerate(
            zip(fiche["scenes"], longueurs, rapport["clips"]), 1
        )
        for e in clip["ecarts"]
        if e["niveau"] in controler_narration.A_ECOUTER
    ]


def recetter(film, rapport, moteur=None, images=None):
    """Joue tous les contrôles, écrit le rapport et le rend."""
    if rapport.exists() or rapport.is_symlink():
        raise ValueError("rapport_deja_present")
    contenu = (film / "provenance-manifest.json").read_bytes()
    fiche = json.loads(contenu)
    formes = check_manifest.schema_problems(fiche)
    if formes:
        raise ValueError("fiche_illisible : " + " ; ".join(formes))
    video = film / fiche["film"]["output_ref"]
    controles = []

    def noter(controle, statut, detail=""):
        # Un substitut Unicode isolé empêcherait d'écrire le rapport.
        detail = detail.encode("utf-8", "backslashreplace").decode("utf-8")
        controles.append({"controle": controle, "statut": statut, "detail": detail})

    def conclure(controle, problemes, alertes=(), detail=""):
        statut = "FAIL" if problemes else "UNVERIFIED" if alertes else "PASS"
        noter(controle, statut, " ; ".join([*problemes, *alertes]) or detail)

    def mesurer(controle, mesure):
        # Une mesure qui n'aboutit pas n'est ni un succès ni un défaut du film.
        try:
            conclure(controle, *mesure())
        except (
            OSError,
            LookupError,
            OverflowError,
            TypeError,
            ValueError,
            subprocess.SubprocessError,
        ) as erreur:
            noter(controle, "UNVERIFIED", f"mesure impossible : {erreur}")

    if images:
        images.mkdir(parents=True, exist_ok=True)
        if any(images.iterdir()):
            raise ValueError("dossier_images_non_vide")
    conclure("sorties", sorties(fiche, film))
    try:
        lus = check_manifest.check_data(fiche, film)
        defauts, manques = (
            [f"{r['check']} : {r['detail']}" for r in lus if r["status"] == statut]
            for statut in ("FAIL", "UNVERIFIED")
        )
        conclure("fiche", defauts, manques)
    except OSError as erreur:
        noter(
            "fiche", "FAIL", f"fichier cité absent : {Path(erreur.filename or '').name}"
        )
    except ValueError as erreur:
        noter("fiche", "FAIL", f"fichier cité illisible : {erreur}")

    mesurer("synthese", lambda: narration_paths.compare(film, fiche))

    def lire_reglages():
        problemes, alertes, sans_debit = narration_paths.compare_settings(film, fiche)
        if sans_debit:
            noter("debit_voix", "NOT_APPLICABLE", "ce moteur ne reçoit aucun débit")
        return problemes, alertes, "réglages conformes ; écoute humaine à faire"

    mesurer("reglages_voix", lire_reglages)

    empreinte, illisible = None, True
    if video.is_file() and video.stat().st_size:
        empreinte = check_manifest.sha(video)
        lecture = ffmpeg("-xerror", "-i", str(video), "-f", "null", "-")
        illisible = lecture.returncode or lecture.stderr
        conclure("decodage", ["le MP4 ne se décode pas en entier"] if illisible else [])
    alertes_parole = None
    if not illisible:
        mesurer("duree", lambda: (duree(video, fiche["film"]["duration_s"]),))
        try:
            mesures = content_check.measure(video)
            mesures["silences"] = silences_du_film(mesures, fin_du_son(video))
        except (LookupError, ValueError) as erreur:
            noter("voix", "FAIL", str(erreur))
            noter("image", "FAIL", str(erreur))
        else:
            conclure("voix", *voix(mesures, fiche["scenes"]))
            noires = [m for m in content_check.failures(mesures, []) if "image" in m]
            passage = mesures["black_s"]
            conclure(
                "image",
                noires,
                [f"{passage:.2f} s d'écran noir, à confirmer"] if passage else [],
                f"plus long plan fixe : {mesures['longest_still_s']:.2f} s",
            )

        def lire_gestes():
            problemes, alertes, vus = gestes(fiche, film, images)
            return problemes, alertes, f"{vus} résultat(s) visibles à l'instant prévu"

        mesurer("gestes", lire_gestes)
        mesurer("metadonnees", lambda: metadonnees(fiche, film))

        def lire_parole():
            nonlocal alertes_parole
            lues = parole(fiche, film, moteur)
            if check_manifest.sha(video) != empreinte:
                raise ValueError("film modifié pendant la recette")
            alertes_parole = lues
            return [], annonces(alertes_parole)

        if moteur:
            mesurer("parole", lire_parole)
        else:
            noter("parole", "UNVERIFIED", "écoute non demandée (--ecouter)")
    else:
        for nom in ("duree", "voix", "image", "gestes", "metadonnees", "parole"):
            noter(nom, "UNVERIFIED", "film absent ou illisible")
    if not any(s["shot_type"] == "insert" for s in fiche["scenes"]):
        noter("inserts", "NOT_APPLICABLE", "aucun insert dans ce film")
    # L'approbation est contrôlée avec la fiche ; ici, seulement ce qu'aucune mesure ne remplace.
    relu = fiche["film"]["approval"]["status"] == "REVIEWED"
    liee = empreinte is not None and empreinte == fiche["film"]["output_sha256"]
    noter(
        "revue_humaine",
        "PASS" if relu and liee else "UNVERIFIED",
        "approbation éditoriale de ce fichier"
        if relu and liee
        else "personne n'a approuvé ce fichier",
    )
    statuts = {c["statut"] for c in controles}
    resultat = {
        "statut": next((s for s in ("FAIL", "UNVERIFIED") if s in statuts), "PASS"),
        "film": fiche["film"]["id"].encode("utf-8", "backslashreplace").decode("utf-8"),
        "film_sha256": empreinte,
        "fiche_sha256": hashlib.sha256(contenu).hexdigest(),
        "controles": controles,
        # Liste vide : rien à réécouter. null : la parole n'a pas été mesurée.
        "alertes_parole": alertes_parole,
    }
    write_text(rapport, en_json(resultat))
    return resultat


def main():
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyseur.add_argument("film", type=Path)
    analyseur.add_argument("--rapport", type=Path, required=True)
    analyseur.add_argument("--images", type=Path)
    analyseur.add_argument("--ecouter", action="store_true")
    analyseur.add_argument("--moteur", default=MOTEUR)
    options = analyseur.parse_args()
    try:
        resultat = recetter(
            options.film.resolve(),
            options.rapport,
            options.moteur if options.ecouter else None,
            options.images,
        )
    except (OSError, ValueError) as erreur:
        print(json.dumps({"statut": "FAIL", "raison": str(erreur)}, ensure_ascii=False))
        return 1
    for controle in resultat["controles"]:
        suite = f" : {controle['detail']}" if controle["detail"] else ""
        print(f"{controle['statut']:14} {controle['controle']}{suite}")
    return {"FAIL": 1, "UNVERIFIED": 2, "PASS": 0}[resultat["statut"]]


if __name__ == "__main__":
    sys.exit(main())
