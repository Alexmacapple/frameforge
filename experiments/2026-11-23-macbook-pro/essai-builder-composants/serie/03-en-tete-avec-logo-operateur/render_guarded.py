"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "55166e65b75cc4bf77aa96ee3db78fc1b1e7e20d2ecea568be9276844a970252"
PIN_HTML_SHA256 = "4b3af51509c47a5fc8b22292be1868e0fa6fbb07cf8c0c4c4573e9fb78555049"
PIN_OUTPUT_REFERENCE_SHA256 = "272673139d9187b2c5fc04333b860fc784bcb71fc99f442f621be9c29dbac0fa"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav', 'voice5.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/03-en-tete-avec-logo-operateur.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
