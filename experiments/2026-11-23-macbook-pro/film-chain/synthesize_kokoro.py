"""Synthétise les phrases d’un film neuf avec Kokoro, puis dépose les WAV et leur rapport."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from narration_paths import REPORT, clip_record, clips, spoken

REPO = "hexgrad/Kokoro-82M"
VOICE, LANG, SPEED, SEED, RATE = "ff_siwis", "f", 1.2, 20261123, 24000


def load_engine():
    import numpy as np
    import soundfile as sf
    import torch
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code=LANG, repo_id=REPO)

    def write(path, text):
        torch.manual_seed(SEED)
        parts = [
            np.asarray(audio, dtype=np.float32)
            for _, _, audio in pipeline(
                text, voice=VOICE, speed=SPEED, split_pattern=r"\n+"
            )
        ]
        if not parts or not any(len(part) for part in parts):
            raise ValueError(f"aucun_son:{path.name}")
        samples = np.concatenate(parts)
        sf.write(str(path), samples, RATE, subtype="PCM_16")
        return len(samples) / RATE

    return write


def synthesize(film, load=load_engine):
    pending = clips(film)
    if not pending:
        raise ValueError("aucune_phrase")
    if any(target.suffix.lower() != ".wav" for _, _, target in pending):
        raise ValueError("un_clip_doit_etre_un_wav")
    said = {ref: spoken(film, text) for text, ref, _ in pending}
    write = load()
    report = {"voice": VOICE, "lang": LANG, "speed": SPEED, "seed": SEED, "clips": []}
    with TemporaryDirectory(prefix=".kokoro-", dir=film) as directory:
        staged = Path(directory)
        for text, ref, _ in pending:
            clip = staged / ref
            duration = write(clip, said[ref])
            if duration <= 0 or not clip.is_file():
                raise ValueError(f"aucun_son:{ref}")
            with clip.open("rb") as source:
                fingerprint = hashlib.file_digest(source, "sha256").hexdigest()
            report["clips"].append(
                clip_record(
                    film,
                    text,
                    ref,
                    duration_s=round(duration, 3),
                    sha256=fingerprint,
                )
            )
        (staged / REPORT).write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n"
        )

        # Le rapport est visible seulement après le dépôt de tous les clips.
        published = []
        try:
            for target in [item[2] for item in pending] + [film / REPORT]:
                published.append(target)
                os.link(staged / target.name, target)
        except BaseException:
            for target in reversed(published):
                if target.exists() and target.samefile(staged / target.name):
                    target.unlink()
            raise
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", type=Path)
    try:
        report = synthesize(parser.parse_args().film.resolve())
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)}, ensure_ascii=False))
        return 1
    print(
        json.dumps(
            {
                "status": "PASS",
                "clips": [
                    (clip["audio_ref"], clip["duration_s"]) for clip in report["clips"]
                ],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
