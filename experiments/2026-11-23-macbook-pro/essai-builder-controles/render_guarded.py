"""Rendu gardé du film d'essai de l'atelier de courriels : paramètres du film, logique dans film-chain."""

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
    "lettre-preparee.json",
)
PIN_MANIFEST_SHA256 = "203ae7571d9a59b8c7cc7bbdedab2adbb4593d4557352328df460577084551c2"
PIN_HTML_SHA256 = "7336e01d25189ea0c4dc172e7db23ecc6c3ea70a891ea99e4801739465aac052"
PIN_OUTPUT_REFERENCE_SHA256 = (
    "4df54e2b07d6dda608c94380dc55dc0cfaca915c8046a29975aa95baddc65ccc"
)

GUARD = film_guard.FilmGuard(
    root=ROOT,
    prefix="film",
    media=MEDIA,
    config=CONFIG,
    pins_ref="input-pins.json",
    reference_ref="output-reference.json",
    output="media/builder-controles.mp4",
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
