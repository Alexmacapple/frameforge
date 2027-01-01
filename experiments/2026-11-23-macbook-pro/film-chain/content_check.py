"""Contrôle le contenu d'un brouillon témoin avant qu'il devienne la référence du film (ticket 78).

Usage :
  python3 content_check.py DOSSIER_DU_FILM TEMOIN

La référence d'un film neuf est mesurée sur son témoin, puis le garde exige que tout rendu la
reproduise : un témoin muet deviendrait la norme. Ce contrôle regarde le témoin, sans le modifier,
avec trois filtres de FFmpeg (blackdetect, freezedetect, silencedetect) et sa mesure de niveau.

Refusé :
- son_muet           le son de tout le film est sous -50 LUFS ;
- voix_absente:N     le créneau de la phrase N de la fiche est silencieux à 80 % ou plus ;
- image_noire:P      l'écran est noir pendant la moitié du film ou plus (P en pour cent) ;
- image_figee:P      une seule image tient 90 % du film ou plus ;
- son_illisible, temoin_illisible   FFmpeg ne lit pas le son, ou pas le fichier.

Les seuils viennent d'une mesure du 28 novembre 2026 sur six témoins approuvés : aucun noir, et un
film immobile 88 à 96 % du temps, en 9 à 31 plans fixes dont le plus long tient au plus 34 % de la
durée. Une capture d'écran bouge peu : seule une image unique sur presque tout le film est une panne.

Limites : ce contrôle voit un film vide ou amputé, pas un film faux. Une voix qui dit autre chose,
une image qui montre la mauvaise page ou un son trop fort passent. Un témoin accepté reste à
regarder et à écouter.

Présence des éléments prévus (#126). Sous-titres, titre, capture et insert viennent de la fiche, avec
leur fenêtre ; une couche de plus se déclare avec la sienne. Le fichier presence-reference.json du
film donne pour chacun une image attendue et la même sans lui, dessinées sans lire le film jugé.
Chaque image décodée de la fenêtre est comparée, sur les seules cases où ces deux images diffèrent.
Une case perdue sur une seule image est un refus. Sans repère, sur un fond mobile, ou pour les images
d'un fondu sans repère, l'élément reste non vérifié : ni refus, ni succès. Une présence mesurée ne dit
rien de la lisibilité, et le contrôle ne peut pas prouver qu'un repère est indépendant du film.
"""

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import build_from_fiche
import comparer_rendus
import retouche_locale

FPS = 30
PRESENCE = "presence-reference.json"
SILENT_LUFS = -50.0
SILENCE = "silencedetect=noise=-50dB:d=0.2"
PICTURE = "blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=0.5"
ABSENT_VOICE, BLACK_FILM, STILL_FILM = 0.8, 0.5, 0.9


def ffmpeg(draft, *filters):
    return subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-i",
            str(draft),
            *filters,
            "-f",
            "null",
            "-",
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=600,
    )


def measure(draft):
    """Durée, noir, plus long plan fixe, niveau et silences du témoin ; ValueError s'il est illisible."""
    try:
        duration = float(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "csv=p=0",
                    str(draft),
                ],
                stderr=subprocess.DEVNULL,
                timeout=60,
            )
        )
        picture = ffmpeg(draft, "-an", "-vf", PICTURE)
        if picture.returncode != 0 or duration <= 0:
            raise ValueError("temoin_illisible")
    except (subprocess.SubprocessError, ValueError) as exc:
        raise ValueError("temoin_illisible") from exc
    sound = ffmpeg(draft, "-vn", "-af", f"{SILENCE},loudnorm=print_format=json")
    try:
        text = sound.stderr
        lufs = float(
            json.loads(text[text.rindex("{") : text.rindex("}") + 1])["input_i"]
        )
    except (ValueError, KeyError) as exc:
        raise ValueError("son_illisible") from exc
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", text)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", text)]
    # Un silence qui dure jusqu'à la fin du film n'a pas de fin annoncée.
    ends += [duration] * (len(starts) - len(ends))
    stills = [
        float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", picture.stderr)
    ]
    opened = len(re.findall(r"freeze_start: ", picture.stderr)) - len(stills)
    last_start = re.findall(r"freeze_start: ([\d.]+)", picture.stderr)
    if opened > 0 and last_start:
        stills.append(duration - float(last_start[-1]))
    return {
        "duration_s": duration,
        "black_s": sum(
            float(x) for x in re.findall(r"black_duration:([\d.]+)", picture.stderr)
        ),
        "longest_still_s": max(stills, default=0.0),
        "lufs": lufs,
        "silences": list(zip(starts, ends)),
    }


def failures(measured, narrations):
    """Motifs de refus, dans un ordre fixe ; liste vide si le témoin est accepté."""
    reasons = []
    if measured["lufs"] < SILENT_LUFS:
        reasons.append("son_muet")
    for rank, narration in enumerate(narrations, 1):
        start = narration["start_s"]
        end = start + narration["duration_s"]
        silent = sum(
            max(0.0, min(end, stop) - max(start, begin))
            for begin, stop in measured["silences"]
        )
        if end > start and silent / (end - start) >= ABSENT_VOICE:
            reasons.append(f"voix_absente:{rank}")
    duration = measured["duration_s"]
    if measured["black_s"] / duration >= BLACK_FILM:
        reasons.append(f"image_noire:{round(100 * measured['black_s'] / duration)}")
    if measured["longest_still_s"] / duration >= STILL_FILM:
        reasons.append(
            f"image_figee:{round(100 * measured['longest_still_s'] / duration)}"
        )
    return reasons


def expected_elements(fiche):
    """Ce que la composition affiche selon la fiche : nom, scène, premières et dernières secondes."""
    film, scenes = fiche["film"], fiche["scenes"]
    out = {"form-capture": ("capture", 0, build_from_fiche.capture_end(fiche))}
    if fiche["manifest_version"] >= 2:
        start, end = build_from_fiche.TITLE_START, build_from_fiche.title_end(fiche)
        out["title"] = ("ouverture", start, end)
    for scene in build_from_fiche.inserts(fiche):
        start = scene["narration"]["start_s"]
        out["insert1"] = (scene["scene_id"], start, film["duration_s"])
    rank = 0
    for scene, cues in zip(scenes, build_from_fiche.caption_cues(fiche)):
        for start, end, _ in cues:
            rank += 1
            out[f"caption{rank}"] = (scene["scene_id"], start, end)
    return out


def window(start, end):
    """Images affichées de start compris à end exclu, la première du film portant le numéro zéro."""
    return range(math.ceil(start * FPS - 1e-6), math.ceil(end * FPS - 1e-6))


def spans(images):
    """Écrit une liste d'images par suites, avec leurs instants."""
    runs = []
    for n in sorted(images):
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return ", ".join(
        f"image {a} ({a / FPS:.3f} s)"
        if a == b
        else f"images {a} à {b} ({a / FPS:.3f} à {b / FPS:.3f} s)"
        for a, b in runs
    )


def tiles(source, picture, frames=None):
    """Écart de chaque case entre le repère et la source : une suite de cases par image."""
    cut = f"trim=start_frame={frames[0]}:end_frame={frames[-1] + 1}," if frames else ""
    grid = f"{comparer_rendus.COLONNES}:{comparer_rendus.LIGNES}"
    raw = comparer_rendus.ffmpeg(
        "-i", str(source), "-loop", "1", "-i", str(picture), "-filter_complex",
        f"[0:v:0]{cut}setpts=N/{FPS}/TB,format=gbrp[a];[1:v]format=gbrp[b];"
        f"[a][b]blend=all_mode=difference:shortest=1,scale={grid}:flags=area,format=rgb24",
        "-fps_mode", "passthrough", "-f", "rawvideo", "-",
    )  # fmt: skip
    size = comparer_rendus.VALEURS
    return [raw[i : i + size] for i in range(0, len(raw), size)]


def landmark_picture(film, mark, name):
    """Image du repère, si c'est bien le PNG déclaré."""
    path = Path(film) / mark[f"{name}_ref"]
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n"):
        raise ValueError(f"{path.name} n'est pas une image PNG")
    if hashlib.sha256(data).hexdigest() != mark[f"{name}_sha256"]:
        raise ValueError(f"{path.name} a changé depuis sa déclaration")
    return path


def lost_frames(film, draft, mark, frames):
    """Images où l'élément n'est pas celui du repère, et pire écart relevé."""
    if mark["fixed_background"] is not True:
        raise ValueError("fond mobile ou élément animé, hors du périmètre de la mesure")
    if not str(mark["origin"]).strip():
        raise ValueError("origine du repère non déclarée")
    picture = landmark_picture(film, mark, "image")
    without = landmark_picture(film, mark, "without")
    limit = comparer_rendus.ECART_IMAGE
    # Les cases qui changent quand l'élément manque : sans elles, son absence ne se verrait pas.
    useful = [i for i, gap in enumerate(tiles(without, picture)[0]) if gap > limit]
    if not useful:
        raise ValueError("le repère ne distingue pas l'élément de son absence")
    seen = tiles(draft, picture, frames)
    worst = [max(tile[i] for i in useful) for tile in seen]
    lost = [n for n, gap in zip(frames, worst) if gap > limit]
    return lost + list(frames[len(seen) :]), max(worst, default=255)


def presence(film, draft):
    """Éléments prévus et absents, éléments non vérifiés, et ce qui a été mesuré."""
    film = Path(film)
    fiche = json.loads((film / "provenance-manifest.json").read_text())
    try:
        expected = expected_elements(fiche)
    except (KeyError, IndexError, TypeError) as exc:
        return [], [f"éléments prévus illisibles dans la fiche : {exc}"], ""
    path = film / PRESENCE
    try:
        content = path.read_bytes() if path.is_file() else b'{"elements": []}'
        marks = [dict(m, element=str(m["element"])) for m in json.loads(content)["elements"]]
        # Le rang d'une image ne donne son instant que si la cadence est constante.
        if marks:
            retouche_locale.cadence(retouche_locale.frames(draft))
    except (KeyError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        return [], [f"présence non mesurable : {exc}"], ""
    problems, gaps, measured = [], [], []
    left = {name: set(window(*bounds[1:])) for name, bounds in expected.items()}
    for mark in marks:
        name = mark["element"]
        try:
            scene, start, end = expected.get(name) or (mark["scene_id"], None, None)
            start, end = mark.get("start_s", start), mark.get("end_s", end)
            label = f"{scene}, {name}"
            frames = window(start, end)
            if not frames or frames[0] < 0:
                raise ValueError("fenêtre vide ou négative")
            lost, worst = lost_frames(film, draft, mark, frames)
        except (KeyError, TypeError, ValueError, OverflowError, OSError) as exc:
            reason = f"champ absent {exc}" if isinstance(exc, KeyError) else exc
            gaps.append(f"{name} : repère inutilisable, {reason}")
            continue
        left.get(name, set()).difference_update(frames)
        measured.append(f"{label} {spans(frames)}, écart {worst} sur 255")
        if lost:
            problems.append(
                f"{label} : attendu {spans(frames)}, perdu {spans(lost)}, "
                f"écart {worst} sur 255 ; absent, recouvert ou altéré"
            )
    for name, frames in left.items():
        if frames:
            gaps.append(f"{expected[name][0]}, {name} : sans repère, {spans(frames)}")
    return problems, gaps, " ; ".join(measured)


def run(film, draft):
    """Motifs de refus du témoin d'un film, lus contre les phrases de sa fiche."""
    fiche = json.loads((Path(film) / "provenance-manifest.json").read_text())
    narrations = [s["narration"] for s in fiche.get("scenes", []) if s.get("narration")]
    try:
        return failures(measure(draft), narrations)
    except ValueError as exc:
        return [str(exc)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("film", type=Path)
    parser.add_argument("draft", type=Path)
    args = parser.parse_args()
    try:
        reasons = run(args.film.resolve(), args.draft.resolve())
        lost, gaps, _ = presence(args.film.resolve(), args.draft.resolve())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2
    reasons = [*reasons, *lost]
    status = "FAIL" if reasons else "UNVERIFIED" if gaps else "PASS"
    said = {"status": status, "reasons": reasons, "unverified": gaps}
    print(json.dumps(said, ensure_ascii=False))
    return {"FAIL": 1, "UNVERIFIED": 2, "PASS": 0}[status]


if __name__ == "__main__":
    sys.exit(main())
