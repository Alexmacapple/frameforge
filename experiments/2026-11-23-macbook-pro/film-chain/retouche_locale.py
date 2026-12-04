"""Assemble et contrôle une retouche visuelle locale sur un MP4, sans changer l’audio."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class Frame:
    time: Fraction
    duration: Fraction
    digest: str


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def streams(path):
    result = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
    )
    return json.loads(result)["streams"]


def frames(path):
    report = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0",
         "-fps_mode", "passthrough", "-enc_time_base", "demux",
         "-f", "framehash", "-hash", "sha256", "-"],
        text=True,
    )
    match = re.search(r"^#tb 0: (\d+/\d+)$", report, re.MULTILINE)
    if not match:
        raise ValueError(f"base de temps introuvable dans {path.name}")
    unit = Fraction(match[1])
    result = []
    for line in report.splitlines():
        if line.startswith("#"):
            continue
        _, _, timestamp, duration, _, checksum = line.split(",")
        result.append(Frame(int(timestamp) * unit, int(duration) * unit, checksum.strip()))
    if not result:
        raise ValueError(f"aucune image décodée dans {path.name}")
    return result


def cadence(decoded):
    period = decoded[0].duration
    if period <= 0 or any(
        image.time != index * period or image.duration != period
        for index, image in enumerate(decoded)
    ):
        raise ValueError("cadence constante et premier horodatage à zéro requis")
    return period


def audio_packets(path):
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_packets",
         "-show_data_hash", "sha256", "-show_entries",
         "packet=pts_time,dts_time,duration_time,data_hash,side_data_list",
         "-of", "json", str(path)]
    )
    return json.loads(raw)["packets"]


def audio_pcm(path):
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:a:0",
         "-c:a", "pcm_s32le", "-f", "hash", "-hash", "sha256", "-"],
        text=True,
    ).strip().removeprefix("SHA256=")


def ffmpeg_version():
    return subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]


def image_format(stream):
    return tuple(stream.get(key) for key in ("width", "height", "pix_fmt", "sample_aspect_ratio",
                                              "color_range", "color_space", "color_transfer",
                                              "color_primaries", "field_order"))


def assemble(original, patch, output, start, end):
    receipt = output.with_name(output.name + ".retouche.json")
    if output.exists() or output.is_symlink() or receipt.exists() or receipt.is_symlink():
        raise ValueError("la sortie ou son reçu existe déjà")
    if output.suffix.lower() != ".mp4":
        raise ValueError("la sortie doit être un fichier MP4")

    source_sha, patch_sha = digest(original), digest(patch)
    source_streams, patch_streams = streams(original), streams(patch)
    if [stream["codec_type"] for stream in source_streams] != ["video", "audio"]:
        raise ValueError("la source doit porter une piste vidéo suivie d’une piste audio")
    if [stream["codec_type"] for stream in patch_streams] != ["video"]:
        raise ValueError("la retouche doit contenir seulement la vidéo de la scène")
    if ([source_streams[0]["pix_fmt"], patch_streams[0]["pix_fmt"]] != ["yuv420p"] * 2
            or image_format(source_streams[0]) != image_format(patch_streams[0])):
        raise ValueError("format d’image de la retouche différent de la source YUV 4:2:0")

    source_frames, patch_frames = frames(original), frames(patch)
    period = cadence(source_frames)
    if not 0 <= start < end <= len(source_frames):
        raise ValueError("fenêtre d’images en dehors de la source")
    if len(patch_frames) != end - start or cadence(patch_frames) != period:
        raise ValueError("la retouche doit couvrir exactement la fenêtre à la cadence de la source")
    changed = sum(a.digest != b.digest for a, b in zip(source_frames[start:end], patch_frames))
    if not changed:
        raise ValueError("aucune image de la scène retouchée ne diffère de la source")

    expected = source_frames[:start] + [
        Frame(image.time + start * period, image.duration, image.digest) for image in patch_frames
    ] + source_frames[end:]
    offset = start * period
    # L’horodatage final est contrôlé sur les images décodées, indépendamment du choix de FFmpeg.
    overlay = (
        f"[1:v]setpts=PTS-STARTPTS+{offset.numerator}/{offset.denominator}/TB[scene];"
        f"[0:v][scene]overlay=repeatlast=0:eof_action=pass:"
        f"enable='gte(n,{start})*lt(n,{end})'[video]"
    )
    with TemporaryDirectory(prefix=".retouche-", dir=output.parent) as temp:
        partial = Path(temp) / "retouche.mp4"
        partial_receipt = Path(temp) / "recu.json"
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", "-filter_complex_threads", "2",
             "-i", str(original), "-i", str(patch), "-filter_complex", overlay,
             "-map", "[video]", "-map", "0:a:0", "-map_metadata", "0", "-map_chapters", "0",
             "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-threads", "4", "-pix_fmt", "yuv420p",
             "-fps_mode", "passthrough", "-enc_time_base", "demux", "-c:a", "copy", "-movflags", "+faststart",
             str(partial)],
            check=True,
        )
        actual = frames(partial)
        if actual != expected:
            index = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
                         min(len(actual), len(expected)))
            raise ValueError(f"image ou horodatage inattendu à l’index {index}")
        if image_format(streams(partial)[0]) != image_format(source_streams[0]):
            raise ValueError("format d’image altéré dans la sortie")
        pcm = audio_pcm(original)
        if audio_packets(original) != audio_packets(partial) or audio_pcm(partial) != pcm:
            raise ValueError("piste audio altérée dans la sortie")
        if (digest(original), digest(patch)) != (source_sha, patch_sha):
            raise ValueError("une entrée a changé pendant l’assemblage")
        info = {
            "statut": "DRAFT",
            "source_sha256": source_sha,
            "retouche_sha256": patch_sha,
            "sortie_sha256": digest(partial),
            "pcm_sha256": pcm,
            "debut_image": start,
            "fin_image_exclue": end,
            "cadence": str(1 / period),
            "images_total": len(actual),
            "images_modifiees_dans_scene": changed,
            "images_modifiees_hors_scene": 0,
            "ffmpeg": ffmpeg_version(),
        }
        partial_receipt.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n")
        os.link(partial, output)
        try:
            os.link(partial_receipt, receipt)
        except OSError:
            output.unlink()
            raise
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("scene_retouchee", type=Path)
    parser.add_argument("sortie", type=Path)
    parser.add_argument("--debut-image", type=int, required=True, help="index de départ, à partir de zéro")
    parser.add_argument("--fin-image-exclue", type=int, required=True)
    args = parser.parse_args()
    try:
        result = assemble(args.source, args.scene_retouchee, args.sortie, args.debut_image, args.fin_image_exclue)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(json.dumps({"statut": "FAIL", "motif": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
