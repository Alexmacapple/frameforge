"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "b203f4fe8eac9d6b1efb14f8a9e3030e55f0252258b98edd2ddde406148046a3"
PIN_HTML_SHA256 = "27af9caa6f647d8cc97f2029596776403dcae55615f7d90225da88302f3cc71e"
PIN_OUTPUT_REFERENCE_SHA256 = "ea0fe98bd702f0c6ebaa7de4d89edc2f0a6599d8f5712e6dac5e03e8a61e7bb9"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/38-partie-illustree.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
