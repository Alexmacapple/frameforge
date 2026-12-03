"""Assemble les quatre parties du film unique en une copie de relecture, avec ses chapitres.

Usage : python3 assembler_film_unique.py DOSSIER_DE_SORTIE

Pour chaque partie, la vidéo prise est le film figé (media/<partie>.mp4) s'il existe, sinon le
brouillon témoin (media/<partie>-draft.mp4) : le rapport dit lequel. La copie assemblée n'est pas
un film gardé par la chaîne : aucune fiche ne la décrit, elle sert à regarder le film d'un tenant.
Les durées sont mesurées par ffprobe ; les sous-titres de chaque partie sont décalés d'autant.
Écrit : film-unique.mp4 (concaténation sans réencodage), chapitres.vtt, sous-titres.vtt et
assemblage.json (parties, vidéos prises, empreintes, durées). N'écrase rien.
"""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
PARTIES = [
    "film-unique-partie1",
    "film-unique-partie2",
    "film-unique-partie3",
    "film-unique-partie4",
]
# Chapitres : (titre, partie, scène qui l'ouvre) ; un chapitre qui ouvre une partie commence à 0.
CHAPITRES = [
    ("1. Ouvrir l'atelier", 0, None),
    ("2. Partir d'un exemple", 0, "s04"),
    ("3. Remplacer les contenus", 0, "s09"),
    ("4. Vérifier et copier", 0, "s17"),
    ("5. Coller dans Outlook, puis s'envoyer un test", 1, None),
    ("6. Gérer et sauvegarder ses newsletters", 2, None),
    ("7. Composer sa newsletter sans exemple", 3, None),
    ("8. Gagner du temps le mois suivant", 3, "s74"),
    ("9. Pour aller plus loin", 3, "s82"),
]
AVANCE_CARTON = (
    4.0  # le carton d'un chapitre s'affiche avant la première phrase de sa scène
)


def duree(video):
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(video),
        ]
    )
    return float(out)


def horodatage(t):
    h, reste = divmod(t, 3600)
    m, s = divmod(reste, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def secondes(txt):
    h, m, s = txt.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def main(sortie):
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    cibles = ["film-unique.mp4", "chapitres.vtt", "sous-titres.vtt", "assemblage.json"]
    if any((sortie / c).exists() for c in cibles):
        sys.exit("une sortie existe déjà : rien n'est écrasé")
    parties, debut = [], 0.0
    for nom in PARTIES:
        dossier = ICI / nom
        fige = dossier / "media" / f"{nom}.mp4"
        video = fige if fige.exists() else dossier / "media" / f"{nom}-draft.mp4"
        fiche = json.loads((dossier / "provenance-manifest.json").read_text())
        d = duree(video)
        parties.append(
            {
                "partie": nom,
                "video": video.name,
                "figee": video == fige,
                "sha256": hashlib.sha256(video.read_bytes()).hexdigest(),
                "debut_s": round(debut, 3),
                "duree_s": round(d, 3),
                "fiche": fiche,
            }
        )
        debut += d
    liste = sortie / "concat.txt"
    liste.write_text(
        "".join(f"file '{ICI / p['partie'] / 'media' / p['video']}'\n" for p in parties)
    )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(liste),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(sortie / "film-unique.mp4"),
        ],
        check=True,
    )
    liste.unlink()
    lignes = ["WEBVTT", ""]
    reperes = []
    for i, (titre, k, scene) in enumerate(CHAPITRES):
        p = parties[k]
        t = p["debut_s"]
        if scene:
            sc = next(
                s for s in p["fiche"]["scenes"] if s["scene_id"].startswith(scene)
            )
            t += max(0.0, sc["narration"]["start_s"] - AVANCE_CARTON)
        reperes.append((titre, t))
    total = debut
    for i, (titre, t) in enumerate(reperes):
        fin = reperes[i + 1][1] if i + 1 < len(reperes) else total
        lignes += [f"{horodatage(t)} --> {horodatage(fin)}", titre, ""]
    (sortie / "chapitres.vtt").write_text("\n".join(lignes))
    cues = ["WEBVTT", ""]
    for p in parties:
        vtt = (ICI / p["partie"] / "captions.vtt").read_text()
        for m in re.finditer(
            r"(\d\d:\d\d:\d\d\.\d{3}) --> (\d\d:\d\d:\d\d\.\d{3})\n(.*?)(?:\n\n|\Z)",
            vtt,
            re.DOTALL,
        ):
            a, b = (
                secondes(m.group(1)) + p["debut_s"],
                secondes(m.group(2)) + p["debut_s"],
            )
            cues += [f"{horodatage(a)} --> {horodatage(b)}", m.group(3).strip(), ""]
    (sortie / "sous-titres.vtt").write_text("\n".join(cues))
    rapport = {
        "duree_s": round(total, 3),
        "parties": [{k: v for k, v in p.items() if k != "fiche"} for p in parties],
        "chapitres": [{"titre": t, "debut_s": round(s, 3)} for t, s in reperes],
        "film_unique_sha256": hashlib.sha256(
            (sortie / "film-unique.mp4").read_bytes()
        ).hexdigest(),
        "duree_mesuree_s": round(duree(sortie / "film-unique.mp4"), 3),
    }
    (sortie / "assemblage.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=1) + "\n"
    )
    print(
        json.dumps(
            {k: rapport[k] for k in ("duree_s", "duree_mesuree_s", "chapitres")},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main(sys.argv[1])
