"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "b2cb5b2af6d0f8893d126a5b6d571edbdcf27b1df7fce71dd469ba0538b3b987"
PIN_HTML_SHA256 = "9b848b03ae3f068011aa51ed2ef385ff780ee5200f54ecb832d68e92f2e31716"
PIN_OUTPUT_REFERENCE_SHA256 = "ad47a8e0cceadc023801cd75967a1339fa09b7e600e33ffe57352fc4426dabbe"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/50-gestion-des-abonnements.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
