"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "12395d36da040034a7c2ef422ef2bd659b6d0567e11eb41f661b6ce0d2203c17"
PIN_HTML_SHA256 = "6ad81b83afd339d58ccbe1a21d55466adad620c6b2d67c3f5800629d6204444c"
PIN_OUTPUT_REFERENCE_SHA256 = "a1792eefc2f017d34ef430b943b951cfdd87beb2f84f274f7d3c90e7791c3208"
GUARD = FilmGuard(root=ROOT, prefix="film", media=('capture.mp4', 'voice1.wav', 'voice2.wav', 'voice3.wav', 'voice4.wav'),
                  config=('index.html', 'hyperframes.json', 'package.json', 'captions.srt', 'captions.vtt', 'transcript.txt', 'capture-events.json', 'provenance-manifest.json', 'input-pins.json', 'output-reference.json'),
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/37-partie-illustree-avec-sous-sections.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
