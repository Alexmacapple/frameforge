"""Rendu gardé de la partie 4 du film unique (chapitres 7 à 9) : paramètres du film, logique dans film-chain."""

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "film-chain"))
film_guard = importlib.import_module("film_guard")

MEDIA = (
    "capture.mp4",
    "voice1.wav",
    "voice2.wav",
    "voice3.wav",
    "voice4.wav",
    "voice5.wav",
    "voice6.wav",
    "voice7.wav",
    "voice8.wav",
    "voice9.wav",
    "voice10.wav",
    "voice11.wav",
    "voice12.wav",
    "voice13.wav",
    "voice14.wav",
    "voice15.wav",
    "voice16.wav",
    "voice17.wav",
    "voice18.wav",
    "voice19.wav",
    "voice20.wav",
    "voice21.wav",
    "voice22.wav",
    "voice23.wav",
    "voice24.wav",
    "voice25.wav",
    "voice26.wav",
    "voice27.wav",
    "voice28.wav",
    "voice29.wav",
    "voice30.wav",
    "voice31.wav",
    "voice32.wav",
    "voice33.wav",
    "voice34.wav",
    "voice35.wav",
    "voice36.wav",
)
CONFIG = (
    "index.html",
    "hyperframes.json",
    "package.json",
    "captions.srt",
    "captions.vtt",
    "transcript.txt",
    "input-pins.json",
    "output-reference.json",
    "provenance-manifest.json",
    "capture-events.json",
)
PIN_MANIFEST_SHA256 = "1a63067a5f9bb3da882ee07c9e16df0fb79683074c69b7a8ec6dc1d4b13f196b"
PIN_HTML_SHA256 = "8c4d69085d7bf2e0e0c460aea9df2a45af90ba09628fdca122fc552708fb5c84"
PIN_OUTPUT_REFERENCE_SHA256 = (
    "07b8127c3e0c8645cba4dffdb610474e2d988c603b9c1664bbeb7d02eb9c83d8"
)

GUARD = film_guard.FilmGuard(
    root=ROOT,
    prefix="film",
    media=MEDIA,
    config=CONFIG,
    pins_ref="input-pins.json",
    reference_ref="output-reference.json",
    output="media/film-unique-partie4.mp4",
    pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256),
)
sha = film_guard.sha
fiche_build = film_guard.fiche_build


def load_fiche():
    return GUARD.load_fiche()


def fiche_failures():
    return GUARD.fiche_failures(load_fiche())


def preflight(reference, candidate):
    return GUARD.preflight(
        reference, candidate, load_fiche=load_fiche, fiche_failures=fiche_failures
    )


def validate_output(path):
    return GUARD.validate_output(path, load_fiche=load_fiche)


if __name__ == "__main__":
    sys.exit(GUARD.main(preflight, validate_output))
