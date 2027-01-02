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
import hashlib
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
    named,
    phrases,
    present,
    replace_files,
    reported,
    shown,
    still_says,
)
from place_cues import measured
from retouche_locale import audio_pcm

FICHE, TRIAL, ORIGINAL = "provenance-manifest.json", "essai.json", "original"
TAKES, CLOSED = Path("local") / "prises", Path("local") / "prises-closes"
MAX_TAKES = 3
UNFINISHED = (
    "le clip et le rapport de voix ne s'accordent pas, relancer garder avec une prise ou original ; "
    "si garder refuse, recopier sur le clip le son que décrit le rapport, pris dans local/voix-remplacees "
    "ou dans le dossier de l'essai"
)
SAID = ("audio_ref", "text", "spoken")
# Une graine courte se lit et se recopie ; elle est tirée au sort, pour qu'un nouvel essai en donne d'autres.
SEEDS = range(1, 1_000_000)


def add_options(parser):
    """Les deux façons de reprendre une phrase d'un brouillon, communes aux trois voix."""
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--corriger", action="store_true", help=REDO_HELP)
    group.add_argument(
        "--prises",
        metavar="CIBLE",
        action="append",
        help="dire autrement une phrase inchangée",
    )
    parser.add_argument("--nombre", type=int, choices=range(1, MAX_TAKES + 1))


def asked(parser, args):
    """Rend (cible, nombre de prises), ou None si aucune prise n'est demandée."""
    if args.nombre and args.prises is None:
        parser.error("--nombre demande --prises")
    if args.prises and len(args.prises) > 1:
        parser.error("une seule cible --prises à la fois")
    return None if args.prises is None else (args.prises[0], args.nombre or MAX_TAKES)


def tell(lines):
    """Affiche ces lignes ; un terminal sans accents ne fait pas échouer ce qui est déjà fait."""
    encoding = sys.stdout.encoding or "utf-8"
    print("\n".join(lines).encode(encoding, "backslashreplace").decode(encoding))


def plausible(value):
    """Nombre qui peut être une durée en secondes ou un niveau : ni NaN, ni infini, ni démesuré."""
    return is_number(value) and abs(value) < 86_400


def label(rank):
    return f"prise {rank}" if rank else ORIGINAL


def sound(rank):
    return f"prise-{rank}.wav" if rank else "original.wav"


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
        approval = fiche.get("film", {}).get("approval", {})
        if approval.get("ref") and "status" not in approval:
            raise ValueError("fiche avec une référence d'approbation, mais sans statut")
        made, lost, _ = entries(report, fiche)
        if lost or len(made[ref]) != 1:
            raise ValueError(
                f"rapport de voix abîmé, ou qui ne décrit pas {ref} une seule fois"
            )
        files = {}
        for name in made:
            path = film / name
            file = path.stat().st_ino if path.exists() else name
            # Changer un clip changerait aussi l'autre.
            if path.is_symlink() or files.setdefault(file, name) != name:
                raise ValueError(
                    f"{name} est un lien, ou le fichier d'une autre phrase"
                )
        (clip,) = made[ref]
        (scene,) = (s for s in fiche["scenes"] if s["narration"]["audio_ref"] == ref)
        said = scene["narration"]
        if not still_says(film, clip, said["text"]):
            raise ValueError(
                f"{ref} : texte ou prononciation changés depuis la voix, utiliser --corriger"
            )
        # La graine est ce qu'une prise change ; tout autre réglage validé est celui du film, clip présent ou non.
        for key, wanted in said.get("voice_settings", {}).items():
            if key != "seed" and settings.get(key) != wanted:
                raise ValueError(
                    f"la fiche valide une autre voix pour {ref} : {named([key])} attendu "
                    f"{shown(key, wanted)}, lu {shown(key, settings.get(key))}"
                )
    return report, clip, scene


def sentence(made):
    """Ce que dit un son : son clip, son texte et, s'il diffère, sa prononciation."""
    return {key: made[key] for key in SAID if key in made}


def possible(made):
    """Vrai si une synthèse a pu écrire cette description ; un réglage propre, hors graine, est refusé."""
    figures = made.keys() - {*SAID, "sha256", "seed", "peak_limited"}
    return (
        {"text", "duration_s"} <= made.keys() <= MEASURES | {"seed"}
        and reported(made) != ""
        and all(isinstance(value, str) for value in sentence(made).values())
        and type(made.get("seed", 1)) is int
        and made.get("seed", 1) in SEEDS
        and type(made.get("peak_limited", False)) is bool
        and all(plausible(made[key]) for key in figures)
        and made["duration_s"] > 0
    )


def valid(folder, ref):
    """Rend (réglages du film, sons) d'un essai, l'original d'abord.

    Seule définition d'un essai : contrôlée avant son dépôt et à chaque ouverture, et refusée en bloc.
    """
    with well_formed(f"{TRIAL} de {ref}"):
        trial = read(folder / TRIAL)
        sounds = trial["sounds"]
        # Deux graines égales rendraient deux descriptions impossibles à distinguer.
        seeds = [sounds[0].get("seed"), *(made["seed"] for made in sounds[1:])]
        if (
            trial.keys() != {"settings", "sounds"}
            or not isinstance(trial["settings"], dict)
            or not 2 <= len(sounds) <= 1 + MAX_TAKES
            or not all(possible(made) for made in sounds)
            or any(
                sentence(made) != {**sentence(sounds[0]), "audio_ref": ref}
                for made in sounds
            )
            or len(set(seeds)) < len(seeds)
        ):
            raise ValueError(f"{TRIAL} de {ref} se contredit")
    return trial["settings"], sounds


def heard(path, made, name=None):
    """Rend (durée, empreinte des échantillons) d'un son conforme à sa description ; refuse tout autre fichier."""
    name = name or path.name
    if not possible(made) or fingerprint(path.parent, path.name)[0] != reported(made):
        raise ValueError(
            f"{name} n'est pas le son que décrit le rapport ou l'essai : absent, modifié, prise humaine, "
            "ou description impossible"
        )
    try:
        length, samples = measured(path), audio_pcm(path)
        # Une piste peut exister sans donner un seul échantillon : c'est l'empreinte du vide.
        if samples == hashlib.sha256().hexdigest():
            raise ValueError("aucun échantillon")
    except (subprocess.SubprocessError, ValueError) as error:
        raise ValueError(f"{name} : aucun son lisible") from error
    # Tolérance du contrôle measured_audio, en millisecondes entières : la même dans les deux sens.
    if abs(round(1000 * length) - round(1000 * made["duration_s"])) > 20:
        raise ValueError(
            f"{name} : durée annoncée {in_words(made['duration_s'])}, mesurée {in_words(length)}"
        )
    return length, samples


def folder_of(film, ref):
    folder = inside(film, TAKES / ref)
    if not present(folder):
        raise ValueError(f"aucun essai en cours pour {ref}")
    return folder


def agree(film, clip):
    """Vrai si le clip du film est celui que décrit cette entrée du rapport."""
    digest = reported(clip)
    return digest != "" and fingerprint(film, clip["audio_ref"])[0] == digest


def standing(film, folder, sounds, clip):
    """Rang du son en place ; None si le clip manque ou si le rapport décrit un autre son de l'essai."""
    ref = clip["audio_ref"]
    if clip not in sounds:
        raise ValueError(
            f"la description de {ref} a changé depuis la demande : clore cet essai"
        )
    # Un son n'est reconnu que par un fichier intact de l'essai ; tout autre est protégé.
    known = {
        reported(made)
        for rank, made in enumerate(sounds)
        if fingerprint(folder, sound(rank))[0] == reported(made)
    }
    if present(film / ref) and fingerprint(film, ref)[0] not in known:
        raise ValueError(
            f"{ref} n'est aucun des sons intacts de l'essai, peut-être une prise humaine : le sortir du film"
        )
    return sounds.index(clip) if agree(film, clip) else None


def in_words(duration):
    return f"{duration:.3f} s".replace(".", ",")


def prepare(film, settings, target, count):
    """Contrôle une demande de prises avant tout chargement de voix ; rend l'entrée du clip, rien d'écrit."""
    if count not in range(1, MAX_TAKES + 1):
        raise ValueError(f"de 1 à {MAX_TAKES} prises, pas {count}")
    ref = clip_of(film, target)
    _, clip, _ = current(film, ref, settings)
    heard(film / ref, clip)
    if present(inside(film, TAKES / ref)):
        raise ValueError(f"essai déjà en cours pour {ref} : le clore d'abord")
    return clip


def record(film, settings, clip, count, say):
    """Fait dire la phrase avec d'autres graines, à l'écart ; dépose l'essai entier, ou rien.

    say(cible, texte, seed=graine) écrit un son et rend ses mesures, comme pour `deposit`.
    """
    ref = clip["audio_ref"]
    folder = film / TAKES / ref
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(
        prefix=".prises-", dir=film / "local", ignore_cleanup_errors=True
    ) as directory:
        staged = Path(directory) / "essai"
        staged.mkdir()
        shutil.copyfile(film / ref, staged / sound(0))
        heard(staged / sound(0), clip)
        sounds = [clip]
        for rank, seed in enumerate(SystemRandom().sample(SEEDS, count), 1):
            target = staged / sound(rank)
            measures = say(target, clip.get("spoken", clip["text"]), seed=seed)
            digest = fingerprint(staged, target.name)[0]
            made = {**sentence(clip), **measures, "sha256": digest, "seed": seed}
            heard(target, made)
            sounds.append(made)
        trial = {"settings": settings, "sounds": sounds}
        text = json.dumps(trial, indent=2, ensure_ascii=False) + "\n"
        (staged / TRIAL).write_text(text, "utf-8")
        valid(staged, ref)
        # Un seul renommage : l'essai apparaît entier, et jamais par-dessus un autre.
        os.rename(staged, folder)
    return describe(film, ref)


def describe(film, ref):
    """Décrit un essai, une ligne par son ; tout est relu dans les fichiers, sauf la graine."""
    folder = folder_of(film, ref)
    settings, sounds = valid(folder, ref)
    lines = [f"Essai en cours sur {ref} : {sounds[0]['text']}"]
    first = {}
    for rank, made in enumerate(sounds):
        name = label(rank).capitalize()
        try:
            length, samples = heard(folder / sound(rank), made)
        except ValueError as refusal:
            lines.append(f"{name} : ne peut pas être gardé. {refusal}.")
            first[None] = None
            continue
        line = (
            f"{name} : {in_words(length)}, graine {made.get('seed', settings.get('seed'))}, "
            f"empreinte {reported(made)[:8]}."
        )
        # Les échantillons, pas le fichier : un même son peut être rangé dans deux fichiers différents.
        twin = first.setdefault((length, samples), rank)
        lines.append(line if twin == rank else f"{line} Même son que : {label(twin)}.")
    if [*first.values()] == [0]:
        lines.append(
            "Toutes les prises sont identiques à l'original : ces graines n'ont rien changé à cette phrase."
        )
    try:
        rank = standing(film, folder, sounds, current(film, ref, settings)[1])
    except ValueError as refusal:
        return [*lines, f"Aucun choix possible : {refusal}."]
    if rank is None:
        return [*lines, f"Aucun son sûr dans le film : {UNFINISHED}."]
    return [*lines, f"Dans le film : {label(rank)}."]


def pick(sounds, ref, rank):
    if rank >= len(sounds):
        raise ValueError(
            f"{label(rank)} inconnue : l'essai de {ref} en a {len(sounds) - 1}"
        )
    return sounds[rank]


def keep(film, ref, rank):
    """Met ce son et sa description dans le film, par le dépôt qui garde les anciens ; rend la suite à faire."""
    folder = folder_of(film, ref)
    settings, sounds = valid(folder, ref)
    chosen = pick(sounds, ref, rank)
    inside(film, REPLACED)
    report, clip, scene = current(film, ref, settings)
    there = standing(film, folder, sounds, clip)
    with TemporaryDirectory(
        prefix=".prises-", dir=film / "local", ignore_cleanup_errors=True
    ) as directory:
        staged = Path(directory)
        shutil.copyfile(folder / sound(rank), staged / ref)
        # La copie contrôlée est celle qui est posée.
        length, _ = heard(staged / ref, chosen, sound(rank))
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
    if plausible(slot) and slot > 0 and (shift := round(length - slot, 3)):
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
    folder = folder_of(film, ref)
    with well_formed("fiche ou rapport de voix"):
        clips = entries(read(film / REPORT), read(film / FICHE))[0][ref]
        sure = len(clips) == 1 and agree(film, clips[0])
    try:
        settings, sounds = valid(folder, ref)
        # Un son étranger à l'essai, prise humaine par exemple, n'est pas un choix interrompu.
        known = ["", *map(reported, sounds)]
        sure = sure or fingerprint(film, ref)[0] not in known
        clip = current(film, ref, settings)[1]
        left = label(standing(film, folder, sounds, clip))
    except ValueError as reason:
        left = f"ce qui s'y trouvait ({reason})"
    if not sure:
        raise ValueError(f"{ref} : {UNFINISHED}")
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
    folder = folder_of(film, ref)
    made = pick(valid(folder, ref)[1], ref, rank)
    heard(folder / sound(rank), made)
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
    for folder in sorted((film / TAKES).glob("*/")):
        if folder.name not in refs:
            lines.append(
                f"Essai orphelin : la fiche ne cite plus {folder.name}. Y remettre la phrase, ou ranger "
                f"à la main {TAKES / folder.name}."
            )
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
