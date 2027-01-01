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
Ces deux images situent l'élément : le rectangle qui entoure leurs différences. Chaque image décodée
de la fenêtre est ensuite comparée à l'image attendue dans tout ce rectangle et pour les trois
couleurs, car une partie de l'élément peut avoir la couleur du fond. Le fond doit donc être fixe dans
tout le rectangle. Une case perdue sur une seule image est un refus. Sans repère, sur un fond mobile,
pour un film qui n'est pas à 30 images par seconde, ou pour les images d'un fondu sans repère,
l'élément reste non vérifié : ni refus, ni succès. Une présence mesurée ne dit rien de la lisibilité,
et le contrôle ne peut pas prouver qu'un repère est indépendant du film.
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
import check_manifest
import comparer_rendus
import film_guard
import retouche_locale

FPS = comparer_rendus.CADENCE
PRESENCE = "presence-reference.json"
ONE_TRACK_EACH = "une piste vidéo et une piste son attendues, rien d'autre"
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


def shown(start, end):
    """Début et fin à l'écran : la composition écrit un début et une durée, arrondis au millième."""
    start, length = (float(build_from_fiche.number(x)) for x in (start, end - start))
    return start, start + length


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
    return {name: (scene, *shown(*times)) for name, (scene, *times) in out.items()}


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
    """Image du repère, si c'est bien le PNG déclaré et s'il est opaque.

    La mesure lit les couleurs, pas la transparence : un repère invisible y passerait pour plein.
    """
    path = Path(film) / mark[f"{name}_ref"]
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n"):
        raise ValueError(f"{path.name} n'est pas une image PNG")
    if hashlib.sha256(data).hexdigest() != mark[f"{name}_sha256"]:
        raise ValueError(f"{path.name} a changé depuis sa déclaration")
    alpha = comparer_rendus.ffmpeg(
        "-i", str(path), "-vf", "format=rgba,alphaextract", "-pix_fmt", "gray", "-f", "rawvideo", "-",
    )  # fmt: skip
    if min(alpha) < 255:
        raise ValueError(f"{path.name} n'est pas opaque")
    return path


def zone(picture, without):
    """Valeurs à comparer : tout le rectangle qui entoure les cases où l'élément se voit.

    Les seules valeurs différentes ne suffisent pas. Un trait de la couleur du fond, ou la composante
    bleue d'un rose posé sur du bleu, n'y figure pas, alors que sa perte montre autre chose.
    """
    width = comparer_rendus.COLONNES
    gaps = tiles(without, picture)[0]
    cells = [i // 3 for i, gap in enumerate(gaps) if gap > comparer_rendus.ECART_IMAGE]
    if not cells:
        raise ValueError("le repère ne distingue pas l'élément de son absence")
    rows, columns = [c // width for c in cells], [c % width for c in cells]
    return [
        3 * (row * width + column) + color
        for row in range(min(rows), max(rows) + 1)
        for column in range(min(columns), max(columns) + 1)
        for color in range(3)
    ]


def lost_frames(film, draft, mark, frames):
    """Images où l'élément n'est pas celui du repère, pire écart relevé et part de l'image mesurée."""
    if mark["fixed_background"] is not True:
        raise ValueError("fond mobile ou élément animé, hors du périmètre de la mesure")
    if not comparer_rendus.visible(mark["origin"]):
        raise ValueError("origine du repère non déclarée")
    picture = landmark_picture(film, mark, "image")
    without = landmark_picture(film, mark, "without")
    useful = zone(picture, without)
    seen = tiles(draft, picture, frames)
    worst = [max(tile[i] for i in useful) for tile in seen]
    lost = [n for n, gap in zip(frames, worst) if gap > comparer_rendus.ECART_IMAGE]
    share = round(100 * len(useful) / comparer_rendus.VALEURS)
    return lost + list(frames[len(seen) :]), max(worst, default=255), share


def presence(film, draft, period=None):
    """Éléments prévus et absents, éléments non vérifiés, et ce qui a été mesuré.

    `period` : durée d'une image, si l'appelant a déjà décodé le film pour contrôler sa cadence.
    """
    film = Path(film)
    fiche = json.loads((film / "provenance-manifest.json").read_text())
    try:
        expected = expected_elements(fiche)
    except (KeyError, IndexError, TypeError) as exc:
        return [], [f"éléments prévus illisibles dans la fiche : {exc}"], ""
    path = film / PRESENCE
    try:
        content = path.read_bytes() if path.is_file() else b'{"elements": []}'
        marks = [dict(mark) for mark in json.loads(content)["elements"]]
        if marks:
            if not film_guard.one_video_one_sound(film_guard.probe(draft)["streams"]):
                raise ValueError(ONE_TRACK_EACH)
            # Le rang d'une image ne donne son instant que si la cadence est constante.
            period = period or retouche_locale.cadence(retouche_locale.frames(draft))
            if period * FPS != 1:
                raise ValueError(
                    f"film à {float(1 / period):g} images par seconde, éléments prévus à {FPS}"
                )
    except (KeyError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        return [], [f"présence non mesurable : {exc}"], ""
    problems, gaps, measured = [], [], []
    left = {name: set(window(*bounds[1:])) for name, bounds in expected.items()}
    for mark in marks:
        name = mark.get("element")
        try:
            if not comparer_rendus.visible(name):
                raise ValueError("élément sans nom")
            scene, start, end = expected.get(name) or (mark["scene_id"], None, None)
            start, end = mark.get("start_s", start), mark.get("end_s", end)
            if not comparer_rendus.visible(scene):
                raise ValueError("scène non déclarée")
            label = f"{scene}, {name}"
            timed = check_manifest.is_time(start) and check_manifest.is_time(end)
            frames = window(start, end) if timed else ()
            if not frames:
                raise ValueError("fenêtre vide ou négative, ou instant qui n'est pas un nombre")
            lost, worst, share = lost_frames(film, draft, mark, frames)
        except (KeyError, TypeError, ValueError, OverflowError, OSError) as exc:
            reason = f"champ absent {exc}" if isinstance(exc, KeyError) else exc
            gaps.append(f"{name} : repère inutilisable, {reason}")
            continue
        left.get(name, set()).difference_update(frames)
        gap = f"écart {worst} sur 255, zone de {share} % de l'image"
        measured.append(f"{label} {spans(frames)}, {gap}")
        if lost:
            problems.append(
                f"{label} : attendu {spans(frames)}, perdu {spans(lost)}, "
                f"{gap} ; absent, recouvert ou altéré"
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
