"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "d002ce1080dbba30b587474cefa0ebbbca023c992cf58cffc3d61f517681de6f"
PIN_HTML_SHA256 = "23e3fbe95ad30fc0e64b93f3422e783ed1da380730d3a3ed597de5024d239492"
PIN_OUTPUT_REFERENCE_SHA256 = "11c3dd984d8b42c78b8fc919fcd8994edbbe3c87b298c17d18768b9cc0ee0b9e"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/30-article-avec-vignette.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
