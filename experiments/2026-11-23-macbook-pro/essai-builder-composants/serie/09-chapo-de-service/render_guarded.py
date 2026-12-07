"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "4f55d44b33aafe2a4fc4ee0eab9f4b4b07b85152c2e3b5b6db30644e5be032d0"
PIN_HTML_SHA256 = "39b8b37ee8cee205195c3d55b2c1da6a46197194c17ec7e4c3597499a5f03e65"
PIN_OUTPUT_REFERENCE_SHA256 = "b362b566c0855e541bf4ec4e65d4ac3b5e0f2dfb49e8e0520075f72e358afc90"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/09-chapo-de-service.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
