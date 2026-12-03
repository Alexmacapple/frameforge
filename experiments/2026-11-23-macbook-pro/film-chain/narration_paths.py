"""Emplacements des clips et du rapport de synthèse d’un film neuf."""

import json
from pathlib import Path

REPORT = "narration-synthesis.json"


def clips(film):
    """Rend (texte, cible) pour chaque phrase ; refuse tout ce qui écraserait ou sortirait du film."""
    fiche = film / "provenance-manifest.json"
    if not fiche.is_file():
        raise ValueError("fiche_absente")
    if (film / REPORT).exists() or (film / REPORT).is_symlink():
        raise ValueError("rapport_deja_present")
    out, seen = [], set()
    for scene in json.loads(fiche.read_text())["scenes"]:
        text, ref = scene["narration"]["text"], scene["narration"]["audio_ref"]
        if not ref or Path(ref).name != ref or ref in (".", ".."):
            raise ValueError(f"nom_de_clip_refuse:{ref}")
        if ref in seen:
            raise ValueError(f"clip_cite_deux_fois:{ref}")
        seen.add(ref)
        target = film / ref
        if target.exists() or target.is_symlink():
            raise ValueError(f"clip_deja_present:{ref}")
        out.append((text, ref, target))
    return out
