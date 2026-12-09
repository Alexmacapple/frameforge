"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "01e0354f613841385be0806ef49fd33ef1fd3b1759bf93d82ca7d5e2f023777b"
PIN_HTML_SHA256 = "819abd20520a2c76861a3ed9f785b8de1833a5c735b858e13453337940dc40f1"
PIN_OUTPUT_REFERENCE_SHA256 = "df59e77c42df41e6bc93a6c738f0c55c1457c57961b4670ef0a04ae948ff6f4a"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav', 'voice5.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/48-pied-de-page-avec-logo-operateur.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
