"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "345335220f06145fd0af6f36f21059867dbfb97b8ccddf9ceb316a86f629da33"
PIN_HTML_SHA256 = "70901ed2e6c1c8326bd90859eef68757ea879cee980e75a62c0b60ef4d4e240d"
PIN_OUTPUT_REFERENCE_SHA256 = "411ba40dd4e410b054b11fc4dbea0a2f15144246b63dccd6c9e2bc1242bf5909"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/01-lien-vers-la-version-en-ligne.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
