"""Rendu gardé de la partie 3 du film unique (chapitre 6) : paramètres du film, logique dans film-chain."""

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
PIN_MANIFEST_SHA256 = "a1b8600c96b350d60eec217aadbf9778999438d8a0b6372a49db838b77b6d0d8"
PIN_HTML_SHA256 = "c138ec98736a29b804c382ab6df909462723579eb3a1fdbe24df8879087e9c1b"
PIN_OUTPUT_REFERENCE_SHA256 = (
    "308ab635df91db86ff25b18dd9389acbb3261f35494bbf43057aed28f45e6e48"
)

GUARD = film_guard.FilmGuard(
    root=ROOT,
    prefix="film",
    media=MEDIA,
    config=CONFIG,
    pins_ref="input-pins.json",
    reference_ref="output-reference.json",
    output="media/film-unique-partie3.mp4",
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
