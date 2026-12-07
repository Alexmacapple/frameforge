"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "112e7ab85281439d3b431d06237bcd8bfaaa23317240c95a29d3ca9969a13b19"
PIN_HTML_SHA256 = "c3d15c0accfe89a9a4ddb8ba395130a56ac7a85f9a326c8e9aa587597287723a"
PIN_OUTPUT_REFERENCE_SHA256 = "1f853bcccdaf545b78e80e676ad44769c67c5a23e95121d7266a3c46ee4904d8"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/24-titre-et-description.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
