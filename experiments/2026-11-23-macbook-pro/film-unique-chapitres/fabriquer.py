"""Décline le tutoriel long en neuf chapitres autonomes, avec sous-titres et preuves."""
from array import array
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
from html import escape
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "film-unique-assemblage"
CHAIN = ROOT.parent / "film-chain"
sys.path.insert(0, str(CHAIN))
from build_from_fiche import caption_cues

LOCAL = ROOT / "local"
OUT = ROOT / "Tutoriels"
ASSEMBLY = json.loads((SOURCE / "assemblage.json").read_text())
VOICE_DIRS = (LOCAL / "nouvelles-phrases", LOCAL / "introduction-outlook")
DIRECTIONS = [
    ("Ouvrir l’atelier", "Accéder à l’atelier dans le navigateur et repérer l’option d’installation."),
    ("Créer une newsletter à partir d’un exemple", "Prévisualiser un exemple et créer sa propre newsletter depuis cet exemple."),
    ("Personnaliser les textes et les liens", "Ouvrir une newsletter existante et remplacer ses contenus."),
    ("Vérifier et copier le courriel", "Corriger les éléments signalés, puis copier le courriel pour la messagerie."),
    ("Coller dans Outlook et faire un envoi de test", "Coller dans Outlook classique ou nouveau, puis vérifier le message reçu."),
    ("Gérer et sauvegarder ses newsletters", "Retrouver, dupliquer, exporter, importer et restaurer ses newsletters."),
    ("Composer une newsletter à partir d’un plan", "Choisir un plan, organiser les blocs, ajouter une image et alléger le courriel."),
    ("Réutiliser ses modèles et son identité de service", "Partir d’une newsletter existante pour conserver un modèle ou une identité de service."),
    ("Trouver de l’aide dans le guide", "Repérer les ressources sur le JSON, les fenêtres, la récupération et les mises à jour."),
]
TIME_RE = r"(\d\d):(\d\d):(\d\d)\.(\d{3})"


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    text: str


def ms(parts):
    h, m, s, millis = map(int, parts)
    return ((h * 60 + m) * 60 + s) * 1000 + millis


def cues_from(path):
    pattern = rf"^{TIME_RE} --> {TIME_RE}\n(.*?)(?:\n\n|\Z)"
    return [Cue(ms(match.groups()[:4]), ms(match.groups()[4:8]), match[9].strip())
            for match in re.finditer(pattern, path.read_text(), re.M | re.S)]


def timestamp(value, sep="."):
    whole, fraction = divmod(value, 1000)
    minutes, seconds = divmod(whole, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}{sep}{fraction:03}"


def seconds(value):
    return f"{value / 1000:.3f}"


def snap(value):
    return round(round(value * 30 / 1000) * 1000 / 30)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def voice_data():
    found = {}
    for folder in VOICE_DIRS:
        fiche = json.loads((folder / "provenance-manifest.json").read_text())
        synthesis = json.loads((folder / "narration-synthesis.json").read_text())
        clips = {clip["audio_ref"]: clip for clip in synthesis["clips"]}
        for scene in fiche["scenes"]:
            ref = scene["narration"]["audio_ref"]
            clip = clips[ref]
            path = folder / ref
            assert sha(path) == clip["sha256"]
            found[scene["scene_id"]] = (path, clip["text"], round(clip["duration_s"] * 1000))
    return found


def new_cues(text, start, duration):
    narration = {"text": text}
    interval = {"start_s": start / 1000, "end_s": (start + duration + 260) / 1000}
    groups = caption_cues({"manifest_version": 3, "scenes": [{"narration": narration, "caption": interval}]})
    return [Cue(round(a * 1000), round(b * 1000), "\n".join(lines))
            for a, b, lines in groups[0]]


def save_cues(stem, cues, duration):
    last = 0
    for cue in cues:
        assert last <= cue.start < cue.end <= duration + 1
        last = cue.end
    for extension, sep, header in ((".vtt", ".", "WEBVTT\n\n"), (".srt", ",", "")):
        blocks = [f"{i}\n{timestamp(c.start, sep)} --> {timestamp(c.end, sep)}\n{c.text}\n\n"
                  for i, c in enumerate(cues, 1)]
        stem.with_suffix(extension).write_text(header + "".join(blocks))
    stem.with_suffix(".txt").write_text("\n\n".join(c.text.replace("\n", " ") for c in cues) + "\n")


def draw_caption(lines, path, background=None):
    canvas = Image.new("RGBA", (1920, 230))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 42)
    rows = lines.splitlines()
    width = math.ceil(max(draw.textlength(line, font=font) for line in rows)) + 72
    height = 36 + 55 * len(rows)
    left = (1920 - width) // 2
    top = 230 - 44 - height
    draw.rounded_rectangle((left, top, left + width, top + height), radius=14, fill=(17, 17, 17, 232))
    for i, line in enumerate(rows):
        draw.text((960, top + 18 + i * 55 + 27), line, font=font, anchor="mm", fill="white")
    if background:
        background.alpha_composite(canvas, dest=(0, 850))
        background.convert("RGB").save(path)
    else:
        canvas.save(path)


def intro_images(work, text, duration):
    canvas = Image.new("RGBA", (1920, 1080), "#edf0f7")
    draw = ImageDraw.Draw(canvas)
    bold = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 70)
    draw.rectangle((0, 0, 24, 1080), fill="#000091")
    draw.text((960, 435), "Avant d’ouvrir Outlook", anchor="mm", font=bold, fill="#161635")
    draw_caption(text, work, canvas)
    return new_cues(text, 0, duration)


def active(a, b):
    return f"gte(t,{seconds(a)})*lt(t,{seconds(b)})"


def verified_audio(video, track, start, duration):
    """Retrouve la forme d’onde synthétisée dans le MP4, indépendamment du fichier SRT."""
    def pcm(path, offset, length):
        samples = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", seconds(offset),
                                           "-i", str(path), "-t", seconds(length),
                                           "-vn", "-ac", "1", "-ar", "2000", "-f", "s16le", "-"])
        return array("h", samples)

    original = pcm(track, 60, duration - 120)
    rendered = pcm(video, start, duration)
    best = 0.0
    aa = sum(v * v for v in original)
    for skip in range(0, 242, 2):
        section = rendered[skip:skip + len(original)]
        bb = sum(v * v for v in section)
        if bb:
            best = max(best, sum(x * y for x, y in zip(original, section)) / math.sqrt(aa * bb))
    assert best > 0.75, f"phrase audio absente ou décalée dans {video.name} (corrélation {best:.3f})"
    return round(best, 3)


def produce(index, start, end, part, original_cues, voices):
    title, description = DIRECTIONS[index]
    folder = ROOT.parent / part["partie"]
    movie = folder / "media" / part["video"]
    part_start = round(part["debut_s"] * 1000)
    relative = start - part_start
    duration = end - start
    stem = OUT / "Vidéos" / f"{index + 1:02d} {title}"
    outfile = stem.with_suffix(".mp4")
    work = LOCAL / f"chapitre-{index + 1:02d}"
    work.mkdir(exist_ok=True)
    fiche = json.loads((folder / "provenance-manifest.json").read_text())
    # Les points de coupe tombent avant les cartons et entre les phrases.
    assert not any(c.start < start - 1 < c.end or c.start < end - 1 < c.end for c in original_cues)
    original = [Cue(c.start - start, c.end - start, c.text) for c in original_cues
                if c.start >= start and c.end <= end]
    modified = []
    for scene in fiche["scenes"]:
        key = scene["scene_id"].split("-")[0]
        if key not in voices:
            continue
        a, b = [round(scene["caption"][field] * 1000) - relative for field in ("start_s", "end_s")]
        if not (0 <= a < b <= duration):
            continue
        voice, phrase, spoken = voices[key]
        fresh = new_cues(phrase, a, spoken)
        assert fresh[-1].end <= b
        removed = [c for c in original if a <= c.start < b]
        assert removed and removed[0].start == a and removed[-1].end == b
        original = [c for c in original if c not in removed]
        modified.append((key, a, b, voice, spoken, fresh))
    all_cues = sorted(original + [c for _, _, _, _, _, items in modified for c in items], key=lambda c: c.start)

    inputs = ["-ss", seconds(relative), "-t", seconds(duration), "-i", str(movie)]
    filters = []
    video, audio = "0:v", "0:a"
    verify = []
    if modified:
        inputs += ["-ss", seconds(relative), "-t", seconds(duration), "-i", str(folder / "capture.mp4")]
        zoom = fiche["film"]["capture_zoom"]
        scaled = f"scale={round(1920 * zoom)}:{round(1080 * zoom)}," if zoom != 1 else ""
        filters += [f"[1:v]{scaled}crop=1920:230:{round((1920 * zoom - 1920) / 2)}:850[clean]"]
        switches = "+".join(active(a, b) for _, a, b, *_ in modified)
        filters += [f"[0:v][clean]overlay=0:850:enable='{switches}'[restored]",
                    f"[0:a]volume=0:enable='{switches}'[silenced]"]
        video, audio = "restored", "silenced"
        n = 2
        for key, a, _, wave, spoken, subs in modified:
            inputs += ["-i", str(wave)]
            filters += [f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={a}:all=1[voice{n}]",
                        f"[{audio}][voice{n}]amix=inputs=2:duration=first:normalize=0[a{n}]"]
            audio = f"a{n}"
            n += 1
            verify.append((key, wave, a, spoken))
            for k, cue in enumerate(subs):
                picture = work / f"{key}-{k}.png"
                draw_caption(cue.text, picture)
                inputs += ["-i", str(picture)]
                filters.append(f"[{video}][{n}:v]overlay=0:850:enable='{active(cue.start, cue.end)}'[v{n}]")
                video = f"v{n}"
                n += 1

    intro = 0
    if index == 4:
        wave, phrase, spoken = voices["intro-outlook"]
        intro = math.ceil((spoken + 550) * 30 / 1000) * 1000 / 30
        intro = round(intro)
        card = work / "introduction.png"
        intro_cues = intro_images(card, phrase, spoken)
        assert intro_cues[-1].end <= intro
        inputs += ["-loop", "1", "-framerate", "30", "-t", seconds(intro), "-i", str(card), "-i", str(wave)]
        filters += [
            f"[1:v]format=yuv420p,trim=duration={seconds(intro)},setpts=PTS-STARTPTS[card]",
            f"[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={seconds(intro)}[premise]",
            f"[card][premise][0:v][0:a]concat=n=2:v=1:a=1[vstart][astart]",
        ]
        video, audio = "vstart", "astart"
        all_cues = intro_cues + [Cue(c.start + intro, c.end + intro, c.text) for c in all_cues]
        verify.append(("intro-outlook", wave, 0, spoken))

    expected = duration + intro
    assert not any(re.search(r"chapitre [57]|pour la suite", c.text, re.I) for c in all_cues)
    output_maps = [f"[{video}]" if ":" not in video else video, f"[{audio}]" if ":" not in audio else audio]
    options = ["-filter_complex_threads", "2", "-filter_complex", ";".join(filters)] if filters else []
    if not outfile.exists():
        pending = work / "en-cours.mp4"
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, *options,
               "-map", output_maps[0], "-map", output_maps[1], "-map_metadata", "-1",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "4", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
               "-t", seconds(expected), "-movflags", "+faststart", str(pending)]
        (work / "commande.json").write_text(json.dumps(cmd, ensure_ascii=False))
        subprocess.run(cmd, check=True)
        pending.rename(outfile)
    save_cues(stem, all_cues, expected)
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(outfile),
                    "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                       "stream=codec_name,width,height,avg_frame_rate:format=duration",
                       "-of", "json", str(outfile)]))
    measured = round(float(probe["format"]["duration"]) * 1000)
    assert abs(measured - expected) <= 68
    assert [s["codec_name"] for s in probe["streams"]] == ["h264", "aac"]
    assert (probe["streams"][0]["width"], probe["streams"][0]["height"]) == (1920, 1080)
    checks = {key: verified_audio(outfile, wave, a, spoken) for key, wave, a, spoken in verify}
    level = json.loads(subprocess.check_output([sys.executable, str(CHAIN / "measure_audio.py"), str(outfile)]))
    assert level["status"] == "PASS" and not level["digital_silence"]
    if not (work / "planche.png").exists():
        subprocess.run([sys.executable, str(CHAIN / "contact_sheet.py"), str(outfile),
                        "--out", str(work / "planche.png"), "--cols", "3", "--rows", "2"],
                       check=True, stdout=subprocess.DEVNULL)
    print(f"PASS {index + 1:02d} {title} ({seconds(measured)} s)", flush=True)
    return {"title": title, "description": description, "file": outfile.name, "source": part["partie"],
            "start_ms": start, "end_ms": end, "intro_ms": intro, "duration_ms": measured,
            "sha256": sha(outfile), "replacements_audio": checks, "audio": level,
            "cues": len(all_cues)}


def main():
    voices = voice_data()
    original = cues_from(SOURCE / "sous-titres.vtt")
    assert original
    parts = ASSEMBLY["parties"]
    for part in parts:
        source_movie = ROOT.parent / part["partie"] / "media" / part["video"]
        assert sha(source_movie) == part["sha256"], source_movie
    assert sha(SOURCE / "film-unique.mp4") == ASSEMBLY["film_unique_sha256"]
    published = cues_from(SOURCE / "chapitres.vtt")
    assert len(published) == len(DIRECTIONS)
    (OUT / "Vidéos").mkdir(parents=True, exist_ok=True)
    tasks = []
    for index, chapter in enumerate(published):
        start, end = snap(chapter.start), snap(chapter.end)
        part = max((part for part in parts if part["debut_s"] * 1000 <= start), key=lambda p: p["debut_s"])
        assert end <= round((part["debut_s"] + part["duree_s"]) * 1000)
        tasks.append((index, start, end, part, original, voices))
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(produce, *task) for task in tasks]
        results = [f.result() for f in futures]
    assert sum(r["end_ms"] - r["start_ms"] for r in results) == 757000
    assert sum(len(r["replacements_audio"]) for r in results) == 5
    (OUT / "provenance.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    cards = []
    for i, r in enumerate(results, 1):
        filename = Path(r["file"])
        href = quote(f"Vidéos/{filename}")
        alt = quote(f"Vidéos/{filename.with_suffix('.srt')}")
        script = quote(f"Vidéos/{filename.with_suffix('.txt')}")
        length = round(r["duration_ms"] / 1000)
        cards.append(f'<li><h2><a href="{href}">{escape(r["title"])}</a></h2>'
                     f'<p>{escape(r["description"])}</p><small>{length // 60} min {length % 60:02d} s · '
                     f'<a href="{alt}" aria-label="Sous-titres — {escape(r["title"])}">Sous-titres</a> · '
                     f'<a href="{script}" aria-label="Transcription — {escape(r["title"])}">Transcription</a></small></li>')
    (OUT / "Ouvrir les tutoriels.html").write_text("""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tutoriels de l’atelier de courriels</title>
<style>
:root{color:#161635;background:#edf0f7;font:1.13rem/1.5 system-ui,sans-serif}
body{max-width:60rem;margin:auto;padding:2rem clamp(1rem,4vw,3rem)}
header{border-top:.25rem solid #000091;padding:1rem 0} h1{line-height:1.15}
ol{padding-left:2.1rem}li{margin:0 0 .75rem;padding:1rem 1.4rem;background:white;border-radius:.5rem}
h2{font-size:1.24rem;margin:0}p{margin:.5rem 0}a{color:#000091;text-underline-offset:.18em}
a:focus-visible{outline:2px solid #000091;outline-offset:3px}
</style></head>
<body><header><h1>Tutoriels de l’atelier de courriels</h1>
<p>Choisissez le geste que vous voulez apprendre. Chaque vidéo est narrée et sous-titrée.</p>
<p><a href="../../film-unique-assemblage/film-unique.mp4">Voir le parcours complet</a> ·
<a href="../../essai-builder-composants/serie/Catalogue/Ouvrir%20le%20catalogue.html">Voir les vidéos par composant</a></p>
</header><main><ol>
""" + "\n".join(cards) + "\n</ol></main></body></html>\n")
    report = [
        "# Recette des tutoriels autonomes", "",
        "4 décembre 2026. Découpage du film unique préparé à partir du builder `cef7d83`. Les coupes suivent les neuf cartons du montage original. Le départ est calé sur l’image la plus proche à 30 images/s. Le film long garde son empreinte.",
        "",
        "| Vidéo | Plage dans le film long | Durée | SHA-256 |",
        "|---|---|---:|---|",
    ]
    for row in results:
        report.append(f"| {row['title']} | {timestamp(row['start_ms'])} à {timestamp(row['end_ms'])} | {seconds(row['duration_ms'])} s | `{row['sha256']}` |")
    report += [
        "",
        "- **PASS** — Décodage complet des deux pistes par FFmpeg, présence du son et mesure audio associée à chaque empreinte. Les repères SRT et VTT restent dans leur vidéo, sans recouvrement. Les cinq nouvelles phrases ont été retrouvées dans le MP4 par comparaison de leur forme d’onde.",
        "- **PASS** — Les plages sources se suivent et couvrent les 12 min 37 s du montage. La capsule Outlook ajoute une consigne d’ouverture. Les phrases des scènes 5, 47, 73 et 83 et leurs sous-titres ont été adaptés pour le visionnage par sujet.",
        "- **UNVERIFIED** — Écoute humaine et revue éditoriale de ce nouveau lot. Les captures Outlook gardent le masquage et les limites décrites dans le relevé de fabrication d’origine. Les vidéos sont des brouillons locaux.",
        "- **NOT_APPLICABLE** — Contrôle d’un support de diffusion.",
        "",
        "Les commandes, synthèses et planches se trouvent dans `local/`, à côté du dossier Tutoriels.",
    ]
    (OUT / "RECETTE.md").write_text("\n".join(report) + "\n")


if __name__ == "__main__":
    main()
