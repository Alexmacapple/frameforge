"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "6cb455cc70f7511c73804bf60f86163f36d9510e3aa8d85b1e6e2d622bec4732"
PIN_HTML_SHA256 = "380c1ac74f30f85721921686abb927065f2dfbcf3ecdeb9eaa240d5b0beaf9bb"
PIN_OUTPUT_REFERENCE_SHA256 = "4d39b7b9d9742d3f8d987fb27e37f9aa81c80695c71a1254c6a26c7f37cd83cc"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/43-liens-daction-et-de-texte.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
