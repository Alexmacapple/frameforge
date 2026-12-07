"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "eac37e9d06a2535786d8eb6cebc609079fccefd3c7c1c51fc91ef03c3e6527b1"
PIN_HTML_SHA256 = "f35cfdc6e8a27afd8fd61b1a76ee390f888879f74ffa9063a8569dc0fbb408f0"
PIN_OUTPUT_REFERENCE_SHA256 = "cd6f1daaedf1e497bbda06a35ef7fec007d64b505252182f5994e24f5976407b"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/42-bouton-tertiaire.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
