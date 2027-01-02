"""Autres prises d'une phrase inchangée d'un brouillon : les écouter, en garder une, revenir à l'original.

Les demander se fait avec la commande de la voix du film, par exemple :
  synthesize_qwen.py DOSSIER_DU_FILM --voice NOM --prises CIBLE [--nombre 2]

Ensuite :
  python3 prises.py DOSSIER_DU_FILM                                décrit les essais en cours
  python3 prises.py DOSSIER_DU_FILM ecouter CIBLE 2 [--voisines]   joue la prise 2
  python3 prises.py DOSSIER_DU_FILM garder CIBLE 2                 met la prise 2 dans le film
  python3 prises.py DOSSIER_DU_FILM garder CIBLE original          remet l'original
  python3 prises.py DOSSIER_DU_FILM clore CIBLE                    range l'essai, sans changer le film

CIBLE est l'identifiant de la scène ou le nom du clip. Une prise ne change que la graine donnée au
moteur : ni le texte, ni la voix, ni un autre réglage. L'essai reste dans local/prises/, hors du
rapport de voix. Seul « garder » change le film. Sortie : 0 fait, 1 refusé, illisible ou interrompu.
"""

import argparse
import contextlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from random import SystemRandom
from tempfile import TemporaryDirectory, mkdtemp

from check_manifest import is_number
from narration_paths import (
    MEASURES,
    REDO_HELP,
    REPLACED,
    REPORT,
    compare_settings,
    draft_clips,
    entries,
    fingerprint,
    phrases,
    present,
    replace_files,
    reported,
    still_says,
)
from place_cues import measured

FICHE, TRIAL, ORIGINAL = "provenance-manifest.json", "essai.json", "original"
TAKES, CLOSED = Path("local") / "prises", Path("local") / "prises-closes"
MAX_TAKES = 3
UNFINISHED = "le clip manque ou n'est pas celui du rapport, relancer garder avec une prise ou original"
# Une graine courte se lit et se recopie ; elle est tirée au sort, pour qu'un nouvel essai en donne d'autres.
SEEDS = range(1, 1_000_000)


def add_options(parser):
    """Les deux façons de reprendre une phrase d'un brouillon, communes aux trois voix."""
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--corriger", action="store_true", help=REDO_HELP)
    group.add_argument(
        "--prises", metavar="CIBLE", help="dire autrement une phrase inchangée"
    )
    parser.add_argument("--nombre", type=int, choices=range(1, MAX_TAKES + 1))


def asked(parser, args):
    """Rend (cible, nombre de prises), ou None si aucune prise n'est demandée."""
    if args.nombre and args.prises is None:
        parser.error("--nombre demande --prises")
    return None if args.prises is None else (args.prises, args.nombre or MAX_TAKES)


def tell(lines):
    """Affiche ces lignes ; un terminal sans accents ne fait pas échouer ce qui est déjà fait."""
    encoding = sys.stdout.encoding or "utf-8"
    print("\n".join(lines).encode(encoding, "backslashreplace").decode(encoding))


def is_length(value):
    """Durée plausible en secondes : ni NaN, ni infini, ni nombre démesuré."""
    return is_number(value) and 0 < value < 86_400


def label(rank):
    return f"prise {rank}" if rank else ORIGINAL


def sound(rank):
    return f"prise-{rank}.wav" if rank else "original.wav"


def intact(folder, sounds, rank):
    """Vrai si ce fichier de l'essai est encore le son que décrit essai.json à ce rang."""
    return fingerprint(folder, sound(rank))[0] == reported(sounds[rank])


def once(pairs):
    """Refuse une clé répétée : Python n'en garderait que la dernière valeur."""
    if len(dict(pairs)) < len(pairs):
        raise ValueError("clé répétée")
    return dict(pairs)


def read(path):
    try:
        return json.loads(path.read_text("utf-8"), object_pairs_hook=once)
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(
            f"{path.name} absent, illisible ou avec une clé répétée"
        ) from error


@contextlib.contextmanager
def well_formed(what):
    try:
        yield
    except (LookupError, TypeError, AttributeError) as error:
        raise ValueError(f"{what} de forme inattendue") from error


def inside(film, place):
    """Dossier de travail du film ; refuse un lien, qui ferait écrire ailleurs."""
    if (film / place).resolve() != film.resolve() / place:
        raise ValueError(f"{place} passe par un lien")
    return film / place


def clip_of(film, target):
    """Nom du clip que désigne une scène, ou son propre nom, écrit exactement comme dans la fiche."""
    with well_formed(FICHE):
        scenes = [
            (scene["scene_id"], scene["narration"]["audio_ref"])
            for scene in read(film / FICHE)["scenes"]
        ]
        phrases(film)
    found = [(name, ref) for name, ref in scenes if target in (name, ref)]
    if len(found) != 1:
        choices = ", ".join(f"{ref} ({name})" for name, ref in found or scenes)
        kind = "ambiguë" if found else "inconnue"
        raise ValueError(f"cible {kind} : {target}. Choisir parmi {choices}")
    return found[0][1]


def current(film, ref, settings):
    """Rend (rapport, clip, scène) si la phrase d'un brouillon est inchangée et dite par cette voix."""
    fiche, report = read(film / FICHE), read(film / REPORT)
    with well_formed("fiche ou rapport de voix"):
        draft_clips(film, fiche, settings)
        made, lost, _ = entries(report, fiche)
        if lost or len(made[ref]) != 1:
            raise ValueError(
                f"rapport de voix abîmé, ou qui ne décrit pas {ref} une seule fois"
            )
        (clip,) = made[ref]
        (scene,) = (s for s in fiche["scenes"] if s["narration"]["audio_ref"] == ref)
        said = scene["narration"]
        if not still_says(film, clip, said["text"]):
            raise ValueError(
                f"{ref} : texte ou prononciation changés depuis la voix, utiliser --corriger"
            )
        if clip.keys() - MEASURES - {"seed"}:
            raise ValueError(f"{ref} : clip avec ses propres réglages de voix")
        # La graine est ce qu'une prise change ; tout autre réglage validé doit être celui du film.
        wanted = {
            k: v for k, v in said.get("voice_settings", {}).items() if k != "seed"
        }
        asked_for = {**scene, "narration": {**said, "voice_settings": wanted}}
        gaps, _, _ = compare_settings(film, {"scenes": [asked_for]})
        if gaps:
            raise ValueError(
                f"voix différente de celle que la fiche valide : {gaps[0]}"
            )
    if (film / ref).is_symlink():
        raise ValueError(f"{ref} est un lien")
    return report, clip, scene


def opened(film, ref):
    """Rend (dossier, réglages du film, sons) d'un essai, l'original d'abord ; refuse ce qui se contredit."""
    folder = inside(film, TAKES / ref)
    if not present(folder):
        raise ValueError(f"aucun essai en cours pour {ref}")
    with well_formed(f"{TRIAL} de {ref}"):
        trial = read(folder / TRIAL)
        sounds = trial["sounds"]
        said = [(s["audio_ref"], s["text"], s.get("spoken")) for s in sounds]
        if (
            trial.keys() != {"settings", "sounds"}
            or not isinstance(trial["settings"], dict)
            or not 2 <= len(sounds) <= 1 + MAX_TAKES
            or {(ref, *said[0][1:])} != set(said)
            or any(s.keys() - MEASURES - {"seed"} or not reported(s) for s in sounds)
            or any(type(s["seed"]) is not int for s in sounds[1:])
            or not all(is_length(s["duration_s"]) for s in sounds[1:])
        ):
            raise ValueError(f"{TRIAL} de {ref} se contredit")
    return folder, trial["settings"], sounds


def standing(film, ref, clip, sounds):
    """Rang du son en place ; None si le clip manque ou si le rapport décrit un autre son de l'essai."""
    if clip not in sounds:
        raise ValueError(
            f"la description de {ref} a changé depuis la demande : clore cet essai"
        )
    digest, known = fingerprint(film, ref)[0], [reported(s) for s in sounds]
    if present(film / ref) and digest not in known:
        raise ValueError(
            f"{ref} n'est aucun des sons de l'essai, peut-être une prise humaine : le sortir du film"
        )
    rank = sounds.index(clip)
    return rank if known[rank] == digest else None


def seconds(path):
    try:
        return measured(path)
    except (subprocess.SubprocessError, ValueError) as error:
        raise ValueError(f"{path.name} : durée illisible par ffprobe") from error


def in_words(duration):
    return f"{duration:.3f} s".replace(".", ",")


def prepare(film, settings, target, count):
    """Contrôle une demande de prises avant tout chargement de voix ; rend l'entrée du clip, rien d'écrit."""
    if count not in range(1, MAX_TAKES + 1):
        raise ValueError(f"de 1 à {MAX_TAKES} prises, pas {count}")
    ref = clip_of(film, target)
    _, clip, _ = current(film, ref, settings)
    if fingerprint(film, ref) != (reported(clip) or None, ""):
        raise ValueError(
            f"{ref} n'est pas le son que décrit le rapport de voix : prise humaine, absente ou remplacée"
        )
    if present(inside(film, TAKES / ref)):
        raise ValueError(f"essai déjà en cours pour {ref} : le clore d'abord")
    return clip


def record(film, settings, clip, count, say):
    """Fait dire la phrase avec d'autres graines, à l'écart ; dépose l'essai entier, ou rien.

    say(cible, texte, seed=graine) écrit un son et rend ses mesures, comme pour `deposit`.
    """
    ref = clip["audio_ref"]
    same = {key: clip[key] for key in ("audio_ref", "text", "spoken") if key in clip}
    folder = film / TAKES / ref
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(
        prefix=".prises-", dir=film / "local", ignore_cleanup_errors=True
    ) as directory:
        staged = Path(directory) / "essai"
        staged.mkdir()
        shutil.copyfile(film / ref, staged / sound(0))
        if fingerprint(staged, sound(0))[0] != reported(clip):
            raise ValueError(f"{ref} a changé pendant la demande")
        seconds(staged / sound(0))
        sounds = [clip]
        for rank, seed in enumerate(SystemRandom().sample(SEEDS, count), 1):
            target = staged / sound(rank)
            measures = say(target, clip.get("spoken", clip["text"]), seed=seed)
            digest, gap = fingerprint(staged, target.name)
            if gap or not measures["duration_s"]:
                raise ValueError(f"aucun_son:{target.name}")
            seconds(target)
            sounds.append({**same, **measures, "sha256": digest, "seed": seed})
        trial = {"settings": settings, "sounds": sounds}
        text = json.dumps(trial, indent=2, ensure_ascii=False) + "\n"
        (staged / TRIAL).write_text(text, "utf-8")
        # Un seul renommage : l'essai apparaît entier, et jamais par-dessus un autre.
        os.rename(staged, folder)
    return describe(film, ref)


def describe(film, ref):
    """Décrit un essai, une ligne par son ; tout est relu dans les fichiers, sauf la graine."""
    folder, settings, sounds = opened(film, ref)
    lines = [f"Essai en cours sur {ref} : {sounds[0]['text']}"]
    first = {}
    for rank, made in enumerate(sounds):
        digest, name = reported(made), label(rank).capitalize()
        if not intact(folder, sounds, rank):
            lines.append(f"{name} : fichier absent ou modifié, ne peut pas être gardé.")
            first[None] = rank
            continue
        line = (
            f"{name} : {in_words(seconds(folder / sound(rank)))}, "
            f"graine {made.get('seed', settings.get('seed'))}, empreinte {digest[:8]}."
        )
        twin = first.setdefault(digest, rank)
        lines.append(line if twin == rank else f"{line} Même son que : {label(twin)}.")
    if first.keys() == {reported(sounds[0])}:
        lines.append(
            "Toutes les prises sont identiques à l'original : ces graines n'ont rien changé à cette phrase."
        )
    try:
        rank = standing(film, ref, current(film, ref, settings)[1], sounds)
    except ValueError as refusal:
        return [*lines, f"Aucun choix possible : {refusal}."]
    if rank is None:
        return [*lines, f"Aucun son sûr dans le film : {UNFINISHED}."]
    return [*lines, f"Dans le film : {in_film(folder, sounds, rank)}."]


def in_film(folder, sounds, rank):
    """Nom du son en place ; il n'est sûr que si sa copie dans l'essai est intacte."""
    if intact(folder, sounds, rank):
        return label(rank)
    return f"un son de l'essai impossible à nommer, {sound(rank)} est absent ou modifié"


def pick(sounds, ref, rank):
    if rank >= len(sounds):
        raise ValueError(
            f"{label(rank)} inconnue : l'essai de {ref} en a {len(sounds) - 1}"
        )
    return sounds[rank]


def keep(film, ref, rank):
    """Met ce son et sa description dans le film, par le dépôt qui garde les anciens ; rend la suite à faire."""
    folder, settings, sounds = opened(film, ref)
    chosen = pick(sounds, ref, rank)
    inside(film, REPLACED)
    report, clip, scene = current(film, ref, settings)
    there = standing(film, ref, clip, sounds)
    with TemporaryDirectory(
        prefix=".prises-", dir=film / "local", ignore_cleanup_errors=True
    ) as directory:
        staged = Path(directory)
        shutil.copyfile(folder / sound(rank), staged / ref)
        # La copie contrôlée est celle qui est posée.
        if fingerprint(staged, ref)[0] != reported(chosen):
            raise ValueError(f"{sound(rank)} n'est plus le son que décrit {TRIAL}")
        length = seconds(staged / ref)
        # Même tolérance que le contrôle measured_audio de la fiche.
        if rank and abs(length - chosen["duration_s"]) > 0.02:
            raise ValueError(f"{TRIAL} de {ref} se contredit sur la durée")
        if there == rank:
            return [f"Déjà dans le film : {label(rank)}. Rien n'est changé."]
        report["clips"] = [chosen if c is clip else c for c in report["clips"]]
        text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
        (staged / REPORT).write_text(text, "utf-8")
        replace_files(film, staged, [ref, REPORT])
    return [
        f"Dans le film : {label(rank)}, {in_words(length)}.",
        *consequences(film, scene, length),
    ]


def consequences(film, scene, length):
    """Ce que le son gardé laisse à refaire ou à décider ; rien n'est corrigé ici."""
    slot = scene["narration"].get("duration_s")
    if is_length(slot) and (shift := round(length - slot, 3)):
        side = "plus" if shift > 0 else "moins"
        yield f"C'est {in_words(abs(shift))} de {side} que le créneau de la fiche."
    for gap in compare_settings(film, {"scenes": [scene]})[0]:
        yield f"Réglage validé à changer dans la fiche si ce son est retenu : {gap}."
    yield (
        "Repères, sous-titres et composition ne sont pas refaits : relancer place_cues.py et "
        "build_from_fiche.py, puis check_manifest.py, qui signale un geste sorti de son sous-titre. "
        "Les mots entendus se contrôlent avec controler_narration.py."
    )


def close(film, ref):
    """Range l'essai hors des essais en cours ; ne change pas le film et n'efface rien."""
    folder = inside(film, TAKES / ref)
    if not present(folder):
        raise ValueError(f"aucun essai en cours pour {ref}")
    try:
        _, settings, sounds = opened(film, ref)
        rank = standing(film, ref, current(film, ref, settings)[1], sounds)
        left = "" if rank is None else in_film(folder, sounds, rank)
    except ValueError as reason:
        left = f"ce qui s'y trouvait ({reason})"
    if not left:
        raise ValueError(UNFINISHED)
    shelf = inside(film, CLOSED)
    shelf.mkdir(parents=True, exist_ok=True)
    aside = Path(mkdtemp(prefix=time.strftime("%Y-%m-%d-%H%M%S-"), dir=shelf)) / ref
    os.rename(folder, aside)
    return [
        f"Essai clos sur {ref}. Dans le film : {left}.",
        f"Rangé dans {aside.relative_to(film)}.",
    ]


def play(film, ref, rank, around):
    """Joue un son de l'essai, seul ou entre les clips voisins tels qu'ils sont dans le film."""
    folder, _, sounds = opened(film, ref)
    pick(sounds, ref, rank)
    if not intact(folder, sounds, rank):
        raise ValueError(f"{sound(rank)} n'est plus le son que décrit {TRIAL}")
    before, after = [], []
    if around:
        refs = [name for _, name in phrases(film)[1]]
        at = refs.index(ref)
        before, after = refs[:at][-1:], refs[at + 1 :][:1]
    queue = [
        *(film / n for n in before),
        folder / sound(rank),
        *(film / n for n in after),
    ]
    for path in queue:
        if not path.is_file():
            raise ValueError(f"{path.name} absent, rien n'est joué")
    for path in queue:
        if subprocess.run(["afplay", str(path)], check=False).returncode:
            raise ValueError(f"lecture de {path.name} non terminée")
    return [f"Joué : {', '.join([*before, label(rank), *after])}."]


def overview(film):
    """Rend (code, lignes) pour tous les essais en cours ; un essai illisible n'en cache pas un autre."""
    with well_formed(FICHE):
        refs = [ref for _, ref in phrases(film)[1]]
    code, lines = 0, []
    for ref in refs:
        try:
            if present(inside(film, TAKES / ref)):
                lines += describe(film, ref)
        except ValueError as refusal:
            code = 1
            lines.append(f"Essai illisible sur {ref} : {refusal}.")
    return code, lines or ["Aucun essai en cours sur les phrases de la fiche."]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("film", type=Path)
    commands = parser.add_subparsers(dest="commande")
    for name in ("ecouter", "garder", "clore"):
        command = commands.add_parser(name)
        command.add_argument("cible")
        if name != "clore":
            ranks = [ORIGINAL, *map(str, range(1, MAX_TAKES + 1))]
            command.add_argument("prise", choices=ranks)
        if name == "ecouter":
            command.add_argument("--voisines", action="store_true")
    args = parser.parse_args()
    film, code = args.film.resolve(), 0
    try:
        if args.commande is None:
            code, lines = overview(film)
        else:
            ref = clip_of(film, args.cible)
            if args.commande == "clore":
                lines = close(film, ref)
            else:
                rank = 0 if args.prise == ORIGINAL else int(args.prise)
                if args.commande == "garder":
                    lines = keep(film, ref, rank)
                else:
                    lines = play(film, ref, rank, args.voisines)
    except KeyboardInterrupt:
        code, lines = 1, ["Interrompu. Relancer sans commande dit ce qui est en place."]
    except OSError as error:
        name = Path(error.filename or "fichier").name
        code, lines = 1, [f"Refus : {name} inaccessible, ou disque plein."]
    except ValueError as refusal:
        code, lines = 1, [f"Refus : {refusal}."]
    tell(lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
