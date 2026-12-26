"""Synthétise les phrases d’un film neuf avec Kokoro, puis dépose les WAV et leur rapport."""

import argparse
import json
import sys
from pathlib import Path

from narration_paths import REDO_HELP, deposit, spoken, to_say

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


def synthesize(film, load=load_engine, redo=False):
    settings = {"voice": VOICE, "lang": LANG, "speed": SPEED, "seed": SEED}
    todo = to_say(film, settings, redo)
    # Un lexique illisible se refuse avant le chargement de la voix.
    spoken(film, "")
    write = load()

    def say(target, text):
        return {"duration_s": round(write(target, text), 3)}

    return deposit(film, settings, todo, say, redo)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", type=Path)
    parser.add_argument("--corriger", action="store_true", help=REDO_HELP)
    args = parser.parse_args()
    try:
        report = synthesize(args.film.resolve(), redo=args.corriger)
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
