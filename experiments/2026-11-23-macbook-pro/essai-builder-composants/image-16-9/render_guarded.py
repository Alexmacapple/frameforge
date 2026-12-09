"""Paramètres du rendu gardé de cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent.parent / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "b14c1c44dda54fc794fe26dadf89d2312a71c88f82a98eaf7ea83a31300e71ed"
PIN_HTML_SHA256 = "542efa9ff7d3efaee294fc8bd0f01e2510499f1dff42a40fed43533445362d78"
PIN_OUTPUT_REFERENCE_SHA256 = "b8a0146835974efd5bade2a7a435351623554e2c3c4b947f2701cc781a31d34c"

GUARD = FilmGuard(
    root=ROOT,
    prefix="film",
    media=(
        "capture.mp4",
        "voice1.wav",
        "voice2.wav",
        "voice3.wav",
        "voice4.wav",
        "voice5.wav",
        "voice6.wav",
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
    output="media/image-16-9.mp4",
    pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256),
)

validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
