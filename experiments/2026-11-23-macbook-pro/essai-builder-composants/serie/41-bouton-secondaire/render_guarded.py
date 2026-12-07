"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "380bad76873f5bf3baf4fecff2d587d8f5c8b6719d7fdf8304b024ade88aff16"
PIN_HTML_SHA256 = "d4414c6a259115a2992f35492169ef8cfc9dff8468f638d0cc2725a3b95ebd3b"
PIN_OUTPUT_REFERENCE_SHA256 = "7d5d06c3e8bc0bebe3bf1afc519d723cf3edbf4148e6973c4f9dc3712bf95029"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/41-bouton-secondaire.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
