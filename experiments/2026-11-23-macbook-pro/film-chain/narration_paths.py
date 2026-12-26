"""Clips, prononciation et rapport de synthèse d’un film."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

REPORT = "narration-synthesis.json"
LEXICON = "prononciation.json"


def spoken(film, text):
    """Texte donné à la voix : chaque mot du lexique y est remplacé par sa prononciation.

    La fiche, les sous-titres et la transcription gardent le mot écrit.
    """
    path = film / LEXICON
    if not path.is_file():
        return text
    try:
        lexicon = json.loads(path.read_text("utf-8"))
    except ValueError as error:
        raise ValueError("lexique_illisible") from error
    if not isinstance(lexicon, dict) or not all(
        isinstance(said, str) and said.strip() and word and word == word.strip()
        for word, said in lexicon.items()
    ):
        raise ValueError("lexique_illisible")
    # Un même accent s'écrit de deux façons en Unicode : la recherche n'en garde qu'une.
    sounds = {
        unicodedata.normalize("NFC", word).casefold(): said
        for word, said in lexicon.items()
    }
    written = unicodedata.normalize("NFC", text)
    if not sounds:
        return text
    # Un seul passage, les mots longs d'abord : une prononciation n'est jamais remplacée à son tour.
    words = "|".join(re.escape(w) for w in sorted(sounds, key=len, reverse=True))
    said = re.sub(
        rf"(?<!\w)(?:{words})(?!\w)",
        lambda found: sounds.get(found[0].casefold(), found[0]),
        written,
        flags=re.IGNORECASE,
    )
    return text if said == written else said


def clip_record(film, text, ref, **measures):
    """Entrée du rapport : le texte écrit et, s'il diffère, le texte donné à la voix."""
    said = spoken(film, text)
    extra = {} if said == text else {"spoken": said}
    return {"audio_ref": ref, "text": text, **extra, **measures}


def compare(film, fiche):
    """Confronte le rapport de voix à la fiche, au lexique et aux clips : (défauts, manques)."""
    if not (film / REPORT).is_file():
        return [], ["rapport de voix absent"]
    made = {
        clip["audio_ref"]: clip
        for clip in json.loads((film / REPORT).read_text("utf-8"))["clips"]
    }
    problems, missing = [], []
    for scene in fiche["scenes"]:
        text, ref = scene["narration"]["text"], scene["narration"]["audio_ref"]
        clip, media = made.get(ref), film / ref
        if clip is None:
            missing.append(f"{ref} : absent du rapport de voix")
        elif not media.is_file():
            missing.append(f"{ref} : clip absent en local")
        elif clip["text"] != text:
            problems.append(f"{ref} : texte changé depuis la voix")
        elif clip.get("spoken", text) != spoken(film, text):
            problems.append(f"{ref} : prononciation changée depuis la voix")
        elif clip["sha256"] != hashlib.sha256(media.read_bytes()).hexdigest():
            problems.append(f"{ref} : clip remplacé depuis la voix")
    return problems, missing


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
