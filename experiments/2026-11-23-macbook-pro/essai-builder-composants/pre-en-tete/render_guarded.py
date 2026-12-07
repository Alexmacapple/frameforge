"""Paramètres du rendu gardé de cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent.parent / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "bf836f565ca48fae0c15b204e9447d10c4e4509fdf66030082adb8f4ed967ce7"
PIN_HTML_SHA256 = "d5b296382db6536c0f120fa04de7ecf3a4e2500aac7954852933d22f63af8f46"
PIN_OUTPUT_REFERENCE_SHA256 = "9311e5265ed41eff68e460285976409556ca491a3f52a464cf59efb0b6a4a019"

GUARD = FilmGuard(
    root=ROOT,
    prefix="film",
    media=(
        "capture.mp4",
        "voice1.wav",
        "voice2.wav",
        "voice3.wav",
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
    output="media/pre-en-tete.mp4",
    pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256),
)

validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
