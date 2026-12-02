"""Mesure le niveau intégré, la dynamique et la crête vraie du MP4 de recette."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SUMMARY = re.compile(
    r"^\[Parsed_ebur128_\d+ @ [^\]]+\] Summary:\s*\n"
    r"\s*Integrated loudness:\s*\n\s*I:\s*(-?\d+(?:\.\d+)?) LUFS\s*\n"
    r"[^\[]*?Loudness range:\s*\n\s*LRA:\s*(\d+(?:\.\d+)?) LU\s*\n"
    r"[^\[]*?True peak:\s*\n\s*Peak:\s*(-inf|-?\d+(?:\.\d+)?) dBFS",
    re.MULTILINE,
)
AUDIO_FILTER = "ebur128=peak=true:framelog=verbose"


def measure(video):
    """Lit le premier flux audio et associe la mesure à l’empreinte du fichier."""
    if not video.is_file():
        raise ValueError("MP4 absent ou fichier illisible")
    with video.open("rb") as source:
        fingerprint = hashlib.file_digest(source, "sha256").hexdigest()
    result = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-nostats",
            "-loglevel",
            "info",
            "-xerror",
            "-abort_on",
            "empty_output",
            "-protocol_whitelist",
            "file",
            "-f",
            "mov",
            "-i",
            str(video),
            "-map",
            "0:a:0",
            "-af",
            AUDIO_FILTER,
            "-f",
            "null",
            "-",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=600,
    )
    if result.returncode:
        raise ValueError(
            f"lecture audio par FFmpeg en échec (code {result.returncode})"
        )
    readings = SUMMARY.findall(result.stderr)
    version = re.search(r"^ffmpeg version (\S+)", result.stderr, re.MULTILINE)
    if len(readings) != 1 or version is None:
        raise ValueError("résumé de mesure FFmpeg absent ou illisible")
    with video.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != fingerprint:
            raise ValueError("MP4 modifié pendant la mesure")
    level, loudness_range, peak = readings[0]
    silent = peak == "-inf"
    return {
        "output_sha256": fingerprint,
        "ffmpeg_version": version[1],
        "audio_stream": "0:a:0",
        "integrated_lufs": None if silent else float(level),
        "loudness_range_lu": None if silent else float(loudness_range),
        "true_peak_dbtp": None if silent else float(peak),
        "digital_silence": silent,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="fichier MP4 effectivement livré")
    args = parser.parse_args()
    report = {"video": args.video.name}
    try:
        readings = measure(args.video.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(
            json.dumps(
                {"status": "UNVERIFIED", **report, "reason": str(exc)},
                ensure_ascii=False,
            )
        )
        return 2
    print(
        json.dumps(
            {"status": "PASS", **report, **readings}, ensure_ascii=False, indent=2
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
