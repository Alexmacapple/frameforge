"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "e83cba5a5a5a98e5506e36c28161e33e3d8d137af6ee0765a27ae10d6b37c470"
PIN_HTML_SHA256 = "afed47b012492b6343a539e9a4d6eff8c2750d69c52ca2ed0ab6ff28c64ed5fa"
PIN_OUTPUT_REFERENCE_SHA256 = "8c1e1d3b802b5b18691c883a6331855f9a05956b79f5b4234cdef235642574c3"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/33-appel-a-contribution-et-bouton.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
