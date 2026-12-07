"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "160d9fb269df39f5e31a8ea849d185ee01e36101d032beb4c7a7d34204aba9a8"
PIN_HTML_SHA256 = "4d8f93e42058e1ddd8b91a9fa9f3a3ba428ce15d4d7ac7b5d73325d5bdef9f5b"
PIN_OUTPUT_REFERENCE_SHA256 = "13bec2ad41d60d4b6861b6b55517200e97297aacb50793924a189c27958f08e6"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/22-liste-de-deux-elements.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
