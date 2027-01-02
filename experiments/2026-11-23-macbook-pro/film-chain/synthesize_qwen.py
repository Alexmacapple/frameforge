"""Synthèse des phrases d'un film neuf avec une voix enregistrée, par Qwen3-TTS (troisième voix).

Usage, avec le Python de `.venv-qwen` (voir le README) :
  .venv-qwen/bin/python synthesize_qwen.py DOSSIER_DU_FILM --voice NOM [--model DOSSIER]

Une voix est un dossier de ce Mac, `~/.local/share/frameforge/voix/NOM/` :
- `reference.wav`, l'enregistrement de la personne ;
- `reference.txt`, exactement les mots qu'elle y dit.
Il n'entre jamais dans le dépôt. N'imiter une voix qu'avec l'accord de la personne.

Les règles sont celles de `synthesize_libra.py`, dont ce script reprend les contrôles : modèle figé
par empreintes, aucun clip ni rapport écrasé, même niveau pour tous les clips, aucun réseau.
"""

import argparse
import contextlib
import json
import os
import sys
from pathlib import Path

from narration_paths import deposit, spoken, to_say
from prises import add_options, asked, prepare, record, tell
from synthesize_libra import TARGET_LUFS, check_model, level, sha

ENGINE = "qwen3-tts"
MODEL_REPO = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
MODEL_REVISION = "fd4b254389122332181a7c3db7f27e918eec64e3"
MODEL_SHA256 = {
    "config.json": "b4f01752d15a488abde3e1ab44723ae4f4b9e68a4037257b098b3737893cc1f9",
    "generation_config.json": "f1b90b4513f3b34c62851049e2492d7b4c5940daf1276f89c82b8ef04127f3aa",
    "merges.txt": "599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3",
    "model.safetensors": "38fc7fc51c5e776e840414b6fd443962e9411b9654888fd7913e4da643cb857c",
    "preprocessor_config.json": "efdde1022ea9d76928bf7a9cd53139138f5ba2e466e837f08f6105ab1af1c119",
    "tokenizer_config.json": "dc3c31c3bdaedd5016382bb3cbe07323026775ad51f5a4fb564505992ae4a670",
    "vocab.json": "ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910",
    "speech_tokenizer/config.json": "ee65bb901c876664ab8707c487157aa1a6ee57c65969b28fb5ec9dc211e68167",
    "speech_tokenizer/configuration.json": "6bc26d64eb5024b4d1dab5a52371958b429256d6c9d59787f1f5294a54e0cebd",
    "speech_tokenizer/model.safetensors": "836b7b357f5ea43e889936a3709af68dfe3751881acefe4ecf0dbd30ba571258",
    "speech_tokenizer/preprocessor_config.json": "fcb3805e597e786d4067706e602f6688524640f8d3396790e2e09b5942fcbdfb",
}
DEFAULT_MODEL = Path.home() / ".cache" / "frameforge" / "qwen3-tts" / MODEL_REVISION
# Hors d'un cache : un enregistrement ne se retélécharge pas.
VOICES = Path.home() / ".local" / "share" / "frameforge" / "voix"
AUDIO, TEXT = "reference.wav", "reference.txt"
LANG, SEED = "french", 0
# Le moteur s'arrête souvent sur la dernière syllabe : sans ce silence, la recette croit la phrase coupée.
FINAL_SILENCE_S = 0.2


def recorded_voice(voices, name):
    """Rend (enregistrement, mots dits) d'une voix de ce Mac."""
    if not name or Path(name).name != name or name in (".", ".."):
        raise ValueError(f"nom_de_voix_refuse:{name}")
    audio, text = voices / name / AUDIO, voices / name / TEXT
    if not audio.is_file() or not text.is_file():
        raise ValueError(f"voix_absente:{name}")
    said = text.read_text("utf-8").strip()
    if not said:
        raise ValueError(f"texte_de_voix_vide:{name}")
    return audio, said


class QwenEngine:
    """Le vrai moteur, chargé seulement une fois tous les contrôles passés."""

    def __init__(self, model):
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
        from mlx_audio.tts.utils import load_model

        # Le moteur écrit ses messages sur la sortie, réservée ici au verdict.
        with contextlib.redirect_stdout(sys.stderr):
            self.tts = load_model(model)

    def write(self, target, text, voice, seed=SEED):
        import mlx.core as mx
        import numpy as np
        import soundfile

        audio, said = voice
        # Graine remise avant chaque phrase : un clip ne dépend pas de ceux d'avant.
        mx.random.seed(seed)
        parts = [
            np.array(part.audio)
            for part in self.tts.generate(
                text=text, ref_audio=str(audio), ref_text=said, lang_code=LANG
            )
        ]
        if not parts:
            return 0.0
        rate = self.tts.sample_rate
        silence = np.zeros(int(FINAL_SILENCE_S * rate), parts[0].dtype)
        sound = np.concatenate([*parts, silence])
        soundfile.write(str(target), sound, rate)
        return len(sound) / rate


def synthesize(
    film,
    model,
    voice,
    voices=VOICES,
    load=QwenEngine,
    expected=None,
    redo=False,
    takes=None,
):
    recorded = recorded_voice(voices, voice)
    settings = {
        "engine": ENGINE,
        "model": MODEL_REPO,
        "model_revision": MODEL_REVISION,
        "voice": voice,
        "voice_sha256": sha(recorded[0]),
        "lang": LANG,
        "seed": SEED,
        "target_lufs": TARGET_LUFS,
        "final_silence_s": FINAL_SILENCE_S,
    }
    if takes:
        clip = prepare(film, settings, *takes)
    else:
        todo = to_say(film, settings, redo)
    # Un lexique illisible se refuse avant le chargement de la voix.
    spoken(film, "")
    check_model(model, MODEL_SHA256 if expected is None else expected)
    engine = load(model)

    def say(target, text, **seed):
        duration = engine.write(target, text, recorded, **seed)
        if not duration or not target.is_file():
            raise ValueError(f"aucun_son:{target.name}")
        return {"duration_s": round(duration, 3), **level(target, target.name)}

    if takes:
        return record(film, settings, clip, takes[1], say)
    return deposit(film, settings, todo, say, redo)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("film", type=Path)
    parser.add_argument("--voice", required=True)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    add_options(parser)
    args = parser.parse_args()
    takes = asked(parser, args)
    try:
        report = synthesize(
            args.film.resolve(), args.model, args.voice, redo=args.corriger, takes=takes
        )
    except ValueError as exc:
        tell([json.dumps({"status": "FAIL", "reason": str(exc)}, ensure_ascii=False)])
        return 1
    if takes:
        tell(report)
        return 0
    made = [(c["audio_ref"], c["duration_s"]) for c in report["clips"]]
    print(json.dumps({"status": "PASS", "voice": report["voice"], "clips": made}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
