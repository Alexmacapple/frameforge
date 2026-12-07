"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "d4d7a4207e2a669ca0a11fb86d68fd012b821101cc3e75e08a622e1446bd0168"
PIN_HTML_SHA256 = "0490de6bfe877746636e292f5ed23abec1aee77cbd0c1b2b3272a5c99377e500"
PIN_OUTPUT_REFERENCE_SHA256 = "18e5f0a02dbf7227acbd5ebffc44c2a914def1e6f1c25d1b4a1e793bb20e64b4"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/44-chiffre-cle-et-separateur.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
