"""Paramètres du rendu gardé de cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent.parent / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "b4e7b9c97e72554ffc3ea6ea28bcdf23450febe82f2ec14b990ceefab54f07c6"
PIN_HTML_SHA256 = "76a79730ab44ddd6fe72ed163ee93c4f0f21f2a0136a40e2fd7d869fef58e9f9"
PIN_OUTPUT_REFERENCE_SHA256 = "b4be19711c8e6ac2418633a63d2e1a4ef0422d9fd1b48b9a9eee7cac366c7381"

GUARD = FilmGuard(
    root=ROOT,
    prefix="film",
    media=(
        "capture.mp4",
        "voice1.wav",
        "voice2.wav",
        "voice3.wav",
        "voice4.wav",
    ),
    config=(
        "index.html",
        "hyperframes.json",
        "package.json",
        "captions.srt",
        "captions.vtt",
        "transcript.txt",
        "input-pins.json",
        "output-reference.json",
        "provenance-manifest.json",
        "capture-events.json",
    ),
    pins_ref="input-pins.json",
    reference_ref="output-reference.json",
    output="media/bouton-primaire.mp4",
    pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256),
)

validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
