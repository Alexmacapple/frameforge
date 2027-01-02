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
ABSENT = "clip absent en local"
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
    report = json.loads((film / REPORT).read_text("utf-8"))
    (made, missing, _), problems = entries(report, fiche), []
    for scene in fiche["scenes"]:
        text, ref = scene["narration"]["text"], scene["narration"]["audio_ref"]
        if not made[ref]:
            missing.append(f"{ref} : absent du rapport de voix")
            continue
        clip, (digest, gap) = made[ref][-1], fingerprint(film, ref)
        if gap:
            missing.append(f"{ref} : {gap}")
        if gap == ABSENT:
            continue
        unsaid = ", ".join(sorted({"text", "sha256"} - clip.keys()))
        if unsaid:
            missing.append(
                f"{ref} : entrée incomplète dans le rapport de voix, sans {unsaid}"
            )
        given = reported(clip)
        if "sha256" in clip and not given:
            missing.append(f"{ref} : empreinte illisible dans le rapport de voix")
        # Seul un champ présent peut prouver un écart.
        said = clip.get("spoken", clip.get("text"))
        if clip.get("text", text) != text:
            problems.append(f"{ref} : texte changé depuis la voix")
        elif {"text", "spoken"} & clip.keys() and said != spoken(film, text):
            problems.append(f"{ref} : prononciation changée depuis la voix")
        elif digest and given and given != digest:
            problems.append(f"{ref} : clip remplacé depuis la voix")
    return problems, missing


# Ce que le rapport dit d'un clip sans que ce soit un réglage ; toute autre clé en est un.
MEASURES = {
    "audio_ref", "text", "spoken", "duration_s", "sha256",
    "source_lufs", "gain_db", "peak_limited", "lufs", "true_peak_dbtp",
}  # fmt: skip
# Réglages que chaque synthèse écrit toujours dans son rapport ; celui de Kokoro ne nomme pas le moteur.
# Un réglage hors de cette liste n'est jamais validé : rien ne dit que le moteur le reçoit.
SETTINGS = {
    "kokoro": {"voice", "lang", "speed", "seed"},
    "libra-tts": {
        "engine", "code_commit", "model", "model_revision", "voice", "lang", "seed",
        "target_lufs",
    },
    "qwen3-tts": {
        "engine", "model", "model_revision", "voice", "voice_sha256", "lang", "seed",
        "target_lufs", "final_silence_s",
    },
}  # fmt: skip
NUMBERS = {"speed", "seed", "target_lufs", "final_silence_s"}
WORDS = set().union(*SETTINGS.values()) - NUMBERS


def entries(report, fiche):
    """Descriptions de chaque clip cité, sous le nom exact de la fiche ; aucun nom n'est rapproché.

    Chaque entrée est lue seule : aucune ne cache un écart établi ailleurs. Rend ({nom : entrées},
    entrées illisibles, entrées que la fiche ne cite pas), les deux dernières nommées par leur rang.
    """
    made = {scene["narration"]["audio_ref"]: [] for scene in fiche["scenes"]}
    if not isinstance(report["clips"], list):
        return made, ["liste des clips du rapport de voix illisible"], []
    lost, extra = [], []
    for rank, clip in enumerate(report["clips"], 1):
        ref = clip.get("audio_ref") if isinstance(clip, dict) else None
        if not isinstance(ref, str):
            lost.append(str(rank))
        elif ref in made:
            made[ref].append(clip)
        else:
            extra.append(str(rank))
    told = "entrées illisibles du rapport de voix : " + ", ".join(lost)
    spare = "entrées du rapport de voix que la fiche ne cite pas : " + ", ".join(extra)
    return made, [told] if lost else [], [spare] if extra else []


def reported(clip):
    """Empreinte qu'une entrée annonce, en minuscules ; vide si ce ne sont pas 64 chiffres hexadécimaux."""
    said = clip.get("sha256")
    whole = isinstance(said, str) and re.fullmatch("[0-9a-fA-F]{64}", said)
    return said.lower() if whole else ""


def fingerprint(film, ref):
    """Empreinte d'un clip, ou ce qui empêche de la lire : (empreinte, manque)."""
    # Path retire cette fin de nom : il lirait un fichier que ce nom ne désigne pas.
    if ref.endswith(("/", "/.")):
        return "", "nom qui ne désigne pas un fichier"
    media = film / ref
    try:
        if media.is_file():
            return hashlib.sha256(media.read_bytes()).hexdigest(), ""
    except OSError:
        return "", "clip illisible en local"
    return "", ABSENT


def legible(key, value):
    """Valeur qui peut prouver un accord ou un écart : nombre fini ou mot imprimable, selon le réglage."""
    if type(value) in (int, float):
        return key not in WORDS and abs(value) < float("inf")
    word = value.strip() if isinstance(value, str) else ""
    return key not in NUMBERS and word.isprintable() and any(map(str.isalnum, word))


def shown(key, value):
    """Valeur citée dans un détail : nombre ou mot simple d'un réglage connu. Le reste peut être privé."""
    word = r"\w[\w.'’-]*"
    form = f"{word}(/{word})?" if key == "model" else f"{word}|enregistrement humain"
    if (
        legible(key, value)
        and len(str(value)) <= 64
        and (key in NUMBERS or (key in WORDS and re.fullmatch(form, value)))
    ):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, str):
        return f"une valeur non recopiée (texte, longueur {len(value)})"
    kinds = {list: "liste", dict: "objet", bool: "vrai ou faux", type(None): "null"}
    return f"une valeur non recopiée ({kinds.get(type(value), 'nombre')})"


def named(keys):
    """Noms de réglages cités dans un détail ; un nom inhabituel, peut-être privé, n'est pas recopié."""
    usual = re.compile(r"[A-Za-z0-9_]{1,40}")
    return ", ".join(
        sorted(key if usual.fullmatch(key) else "un nom non recopié" for key in keys)
    )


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
    made, lost, extra = entries(report, fiche)
    common = {key: value for key, value in report.items() if key != "clips"}
    problems, missing, unset, heard, no_speed = [], lost + extra, [], {}, 0
    names = [scene["scene_id"] for scene in fiche["scenes"]]
    for scene in fiche["scenes"]:
        name, ref = scene["scene_id"], scene["narration"]["audio_ref"]
        if names.count(name) > 1:
            name = f"{name} ({ref})"
        wanted, clips = scene["narration"].get("voice_settings"), made[ref]
        if not wanted:
            unset.append(name)
            continue
        if len(clips) != 1:
            count = f"décrit {len(clips)} fois dans le" if clips else "absent du"
            missing.append(f"{name} : clip {count} rapport de voix")
            continue
        digest, gap = fingerprint(film, ref)
        if gap:
            missing.append(f"{name} : {gap}")
            continue
        given = reported(clips[0])
        if given != digest:
            gap = "le clip présent n'est pas celui du rapport"
            if not given:
                gap = "empreinte du clip absente ou illisible dans le rapport"
            missing.append(f"{name} : {gap}")
            continue
        own = {key: value for key, value in clips[0].items() if key not in MEASURES}
        read = {**common, **own}
        # Un même son n'a qu'une voix, même si chaque phrase concorde avec sa propre description.
        first, same = heard.setdefault(digest, (name, read))
        if same != read:
            missing.append(f"{name} : même empreinte, autres réglages que {first}")
        engine, both = read.get("engine", "kokoro"), wanted.keys() & read.keys()
        known = SETTINGS.get(engine, set()) if isinstance(engine, str) else set()
        unsaid = known - wanted.keys() - read.keys()
        if known and "speed" not in known | wanted.keys() | read.keys():
            no_speed += 1
        for keys, state in (
            (wanted.keys() - read.keys(), "validés mais absents du rapport de voix"),
            (read.keys() - wanted.keys(), "du rapport de voix non validés"),
            (unsaid, "ni validés ni annoncés"),
            (both - known, "inconnus de cette synthèse"),
        ):
            if keys:
                missing.append(f"{name} : réglages {state} : {named(keys)}")
        for key in sorted(both):
            sure = legible(key, wanted[key]) and legible(key, read[key])
            if sure and wanted[key] == read[key]:
                if key == "voice" and "humain" in same_word(read[key]):
                    missing.append(f"{name} : prise humaine non prouvée par ce rapport")
                continue
            asked, told = (shown(key, s[key]) for s in (wanted, read))
            gap = f"{name} : {named([key])} attendu {asked}"
            if sure and differs(wanted[key], read[key]):
                problems.append(f"{gap}, lu {told}")
            else:
                missing.append(f"{gap}, écrit autrement : {told}")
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


def draft_clips(film, fiche, settings):
    """Entrées du rapport par clip, pour un brouillon dit avec ces réglages ; refuse tout autre film."""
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
    return made


def still_says(film, clip, text):
    """Vrai si ce clip dit la phrase de la fiche, avec la prononciation du lexique."""
    return clip["text"] == text and clip.get("spoken", text) == spoken(film, text)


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
        made = draft_clips(film, fiche, settings)
        todo = [
            (text, ref)
            for text, ref in todo
            if ref not in made
            or not (film / ref).is_file()
            or not still_says(film, made[ref], text)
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
