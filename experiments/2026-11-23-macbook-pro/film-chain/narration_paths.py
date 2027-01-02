"""Clips, prononciation, dépôt et rapport de synthèse d’un film, communs aux trois voix.

PDG-LARGE-FILE-JUSTIFICATION: une seule responsabilité, les sons d'un film et leur rapport ; le choix
des phrases à dire et leur dépôt se lisent ensemble.
"""

import hashlib
import json
import os
import re
import shutil
import time
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

REPORT = "narration-synthesis.json"
LEXICON = "prononciation.json"
REDO_HELP = "refaire seulement les phrases changées d'un film pas encore rendu"
# Dans le dossier local/ du film, que Git ignore.
REPLACED = Path("local") / "voix-remplacees"


def same_word(word):
    """Écriture commune d'un mot : un accent s'écrit de deux façons en Unicode, une apostrophe aussi."""
    return unicodedata.normalize("NFC", word).casefold().replace("’", "'")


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
    sounds = {same_word(word): said for word, said in lexicon.items()}
    written = unicodedata.normalize("NFC", text)
    if not sounds:
        return text
    # Un seul passage, les mots longs d'abord : une prononciation n'est jamais remplacée à son tour.
    words = "|".join(re.escape(w) for w in sorted(sounds, key=len, reverse=True))
    words = words.replace("'", "['’]")
    said = re.sub(
        rf"(?<!\w)(?:{words})(?!\w)",
        lambda found: sounds.get(same_word(found[0]), found[0]),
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


# Ce que le rapport dit d'un clip sans que ce soit un réglage ; toute autre clé en est un.
MEASURES = {
    "audio_ref", "text", "spoken", "duration_s", "sha256",
    "source_lufs", "gain_db", "peak_limited", "lufs", "true_peak_dbtp",
}  # fmt: skip
# Moteurs à qui nos synthèses ne transmettent aucun débit.
WITHOUT_SPEED = ("libra-tts", "qwen3-tts")


def differs(wanted, read):
    """Écart certain : deux mots différents, ou deux nombres. Le reste est peut-être mal écrit."""
    if isinstance(wanted, str) and isinstance(read, str):
        return same_word(wanted).strip() != same_word(read).strip()
    return {type(wanted), type(read)} <= {int, float}


def compare_settings(film, fiche):
    """Confronte les réglages du rapport de voix à ceux que l'auteur a validés, scène par scène.

    La référence est le champ `voice_settings` de chaque phrase de la fiche, jamais écrit par un outil.
    Un réglage porté par un clip du rapport prime sur celui du film. Rend (défauts, manques, vrai si
    aucun moteur du film ne reçoit de débit).
    """
    if not (film / REPORT).is_file():
        return [], ["rapport de voix absent"], False
    report = json.loads((film / REPORT).read_text("utf-8"))
    clips = [(clip["audio_ref"], clip) for clip in report["clips"]]
    common = {key: value for key, value in report.items() if key != "clips"}
    problems, missing, unset, no_speed = [], [], [], 0
    for scene in fiche["scenes"]:
        name, ref = scene["scene_id"], scene["narration"]["audio_ref"]
        wanted, media = scene["narration"].get("voice_settings"), film / ref
        made = [clip for cited, clip in clips if cited == ref]
        if not wanted:
            unset.append(name)
            continue
        if len(made) != 1:
            count = f"décrit {len(made)} fois dans le" if made else "absent du"
            missing.append(f"{name} : clip {count} rapport de voix")
            continue
        if not media.is_file():
            missing.append(f"{name} : clip absent en local")
            continue
        if made[0].get("sha256") != hashlib.sha256(media.read_bytes()).hexdigest():
            missing.append(f"{name} : le clip présent n'est pas celui du rapport")
            continue
        own = {key: value for key, value in made[0].items() if key not in MEASURES}
        read = {**common, **own}
        unsaid = {"voice", "lang", "speed"} - wanted.keys() - read.keys()
        if "speed" in unsaid and read.get("engine") in WITHOUT_SPEED:
            unsaid.remove("speed")
            no_speed += 1
        for keys, state in (
            (wanted.keys() - read.keys(), "validés mais absents du rapport de voix"),
            (read.keys() - wanted.keys(), "du rapport de voix non validés"),
            (unsaid, "ni validés ni annoncés"),
        ):
            if keys:
                missing.append(f"{name} : réglages {state} : {', '.join(sorted(keys))}")
        for key in sorted(wanted.keys() & read.keys()):
            if wanted[key] == read[key] and not isinstance(read[key], bool):
                continue
            asked, told = (
                json.dumps(s[key], ensure_ascii=False) for s in (wanted, read)
            )
            if differs(wanted[key], read[key]):
                problems.append(f"{name} : {key} attendu {asked}, lu {told}")
            else:
                missing.append(
                    f"{name} : {key} attendu {asked}, écrit autrement : {told}"
                )
    if unset:
        missing.append("aucune voix validée dans la fiche : " + ", ".join(unset))
    return problems, missing, no_speed == len(fiche["scenes"])


def phrases(film):
    """Rend la fiche et (texte, nom du clip) pour chaque phrase ; refuse un nom qui sortirait du film."""
    path = film / "provenance-manifest.json"
    if not path.is_file():
        raise ValueError("fiche_absente")
    fiche = json.loads(path.read_text("utf-8"))
    out, seen = [], set()
    for scene in fiche["scenes"]:
        text, ref = scene["narration"]["text"], scene["narration"]["audio_ref"]
        if not ref or Path(ref).name != ref or ref in (".", ".."):
            raise ValueError(f"nom_de_clip_refuse:{ref}")
        if Path(ref).suffix.lower() != ".wav":
            raise ValueError(f"un_clip_doit_etre_un_wav:{ref}")
        # Sur un Mac, « Clip.wav » et « clip.wav » sont le même fichier.
        if same_word(ref) in seen:
            raise ValueError(f"clip_cite_deux_fois:{ref}")
        seen.add(same_word(ref))
        out.append((text, ref))
    if not out:
        raise ValueError("aucune_phrase")
    return fiche, out


def present(path):
    return path.exists() or path.is_symlink()


def to_say(film, settings, redo=False):
    """Rend (texte, nom du clip) pour chaque phrase à dire, sans rien écrire.

    Sans redo, tout le film est à dire et rien ne doit exister. Avec redo, seules le sont les phrases
    dont le texte ou la prononciation a changé, ou dont le son manque : même voix, mêmes réglages.
    """
    fiche, todo = phrases(film)
    if not redo:
        if present(film / REPORT):
            raise ValueError("rapport_deja_present")
        made = {}
    else:
        state = fiche.get("film", {})
        if state.get("output_sha256"):
            raise ValueError("film_deja_rendu")
        if state.get("approval", {}).get("status", "DRAFT") != "DRAFT":
            raise ValueError("film_deja_approuve")
        if not (film / REPORT).is_file():
            raise ValueError("rapport_absent")
        report = json.loads((film / REPORT).read_text("utf-8"))
        made = {clip["audio_ref"]: clip for clip in report.pop("clips")}
        for key in sorted({*report, *settings}):
            if report.get(key) != settings.get(key):
                raise ValueError(f"autre_voix_ou_reglage:{key}")
        todo = [
            (text, ref)
            for text, ref in todo
            if ref not in made
            or not (film / ref).is_file()
            or made[ref]["text"] != text
            or made[ref].get("spoken", text) != spoken(film, text)
        ]
        if not todo:
            raise ValueError("rien_a_corriger")
    for _, ref in todo:
        if ref not in made and present(film / ref):
            raise ValueError(f"clip_deja_present:{ref}")
    return todo


def deposit(film, settings, todo, say, redo=False):
    """Fait dire les phrases à l'écart, puis dépose tous les sons et le rapport, ou rien.

    say(cible, texte) écrit un son et rend ses mesures, durée comprise.
    """
    with TemporaryDirectory(prefix=".voix-", dir=film) as directory:
        staged = Path(directory)
        records = {}
        if redo:
            old = json.loads((film / REPORT).read_text("utf-8"))["clips"]
            records = {clip["audio_ref"]: clip for clip in old}
        for text, ref in todo:
            measures = say(staged / ref, spoken(film, text))
            if not measures["duration_s"] or not (staged / ref).is_file():
                raise ValueError(f"aucun_son:{ref}")
            digest = hashlib.sha256((staged / ref).read_bytes()).hexdigest()
            records[ref] = clip_record(film, text, ref, **measures, sha256=digest)
        order = [ref for _, ref in phrases(film)[1]]
        report = {**settings, "clips": [records[ref] for ref in order]}
        (staged / REPORT).write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", "utf-8"
        )
        # Le rapport vient en dernier : il n'est visible qu'avec tous ses sons.
        names = [ref for _, ref in todo] + [REPORT]
        (replace_files if redo else add_files)(film, staged, names)
    return report


def add_files(film, staged, names):
    """Pose les fichiers à leur nom sans jamais écraser ; en cas d'échec, retire les siens."""
    published = []
    try:
        for name in names:
            published.append(name)
            os.link(staged / name, film / name)
    except BaseException:
        for name in reversed(published):
            target = film / name
            if target.exists() and target.samefile(staged / name):
                target.unlink()
        raise


def replace_files(film, staged, names):
    """Met de côté les anciens fichiers puis pose les nouveaux ; en cas d'échec, remet les anciens."""
    (film / REPLACED).mkdir(parents=True, exist_ok=True)
    aside = Path(mkdtemp(prefix=time.strftime("%Y-%m-%d-%H%M%S-"), dir=film / REPLACED))
    published = []
    try:
        for name in names:
            if (film / name).exists():
                os.link(film / name, aside / name)
            published.append(name)
            os.replace(staged / name, film / name)
    except BaseException:
        for name in reversed(published):
            if (aside / name).exists():
                os.replace(aside / name, film / name)
            elif not (staged / name).exists():
                (film / name).unlink(missing_ok=True)
        shutil.rmtree(aside)
        raise
