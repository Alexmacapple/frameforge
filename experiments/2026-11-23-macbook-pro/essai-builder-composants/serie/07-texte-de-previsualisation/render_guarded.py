"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "f87a0e423e0bcb6904c2ee258be0a811aba5076aed5556028897280b5f54603d"
PIN_HTML_SHA256 = "8a6236e401f8b1572b1e20920852ee89959050ca4761964260e21072f8af960b"
PIN_OUTPUT_REFERENCE_SHA256 = "95ddfaf1008434578b36dd93b8c0faf0d9ca820432c37bc1777233f8005dc2da"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/07-texte-de-previsualisation.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
