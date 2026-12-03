"""Rendu gardé de la partie 1 du film unique (chapitres 1 à 4) : paramètres du film, logique dans film-chain."""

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
PIN_MANIFEST_SHA256 = "0156834e64fb0714cac28b52d4e847281d687c12b838bf74338cb453496dd480"
PIN_HTML_SHA256 = "b6e0af4159694145b7283461c4462f0b859cc799009f0848d0bd36539e3f6cc8"
PIN_OUTPUT_REFERENCE_SHA256 = (
    "34f575574e5982d5c93b674231e06aa34ce91dde21b72fec61c079a63fa57500"
)

GUARD = film_guard.FilmGuard(
    root=ROOT,
    prefix="film",
    media=MEDIA,
    config=CONFIG,
    pins_ref="input-pins.json",
    reference_ref="output-reference.json",
    output="media/film-unique-partie1.mp4",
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
