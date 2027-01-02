"""Synthétise les phrases d’un film neuf avec Kokoro, puis dépose les WAV et leur rapport."""

import argparse
import json
import sys
from pathlib import Path

from narration_paths import deposit, spoken, to_say
from prises import add_options, asked, prepare, record, tell

REPO = "hexgrad/Kokoro-82M"
VOICE, LANG, SPEED, SEED, RATE = "ff_siwis", "f", 1.2, 20261123, 24000


def load_engine():
    import numpy as np
    import soundfile as sf
    import torch
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code=LANG, repo_id=REPO)

    def write(path, text, seed=SEED):
        torch.manual_seed(seed)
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


def synthesize(film, load=load_engine, redo=False, takes=None):
    settings = {"voice": VOICE, "lang": LANG, "speed": SPEED, "seed": SEED}
    if takes:
        clip = prepare(film, settings, *takes)
    else:
        todo = to_say(film, settings, redo)
    # Un lexique illisible se refuse avant le chargement de la voix.
    spoken(film, "")
    write = load()

    def say(target, text, **seed):
        return {"duration_s": round(write(target, text, **seed), 3)}

    if takes:
        return record(film, settings, clip, takes[1], say)
    return deposit(film, settings, todo, say, redo)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", type=Path)
    add_options(parser)
    args = parser.parse_args()
    takes = asked(parser, args)
    try:
        report = synthesize(args.film.resolve(), redo=args.corriger, takes=takes)
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        tell([json.dumps({"status": "FAIL", "reason": str(exc)}, ensure_ascii=False)])
        return 1
    if takes:
        tell(report)
        return 0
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
