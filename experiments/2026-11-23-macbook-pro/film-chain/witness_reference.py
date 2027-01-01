"""Rend le brouillon témoin d'un film et écrit sa référence de sortie (output-reference.json).

Usage :
  python3 witness_reference.py DOSSIER_DU_FILM                 rend le témoin, puis écrit la référence
  python3 witness_reference.py DOSSIER_DU_FILM --from TEMOIN [--journal JOURNAL]
                                                               écrit la référence d'un témoin déjà rendu

Le témoin est rendu par la commande même du garde (HyperFrames 0.8.33, sans réseau), sur une copie des
entrées que déclare render_guarded.py, sous media/<film>-draft.mp4 ; un témoin existant n'est pas
écrasé. La télémétrie de HyperFrames est coupée pour ce rendu. La référence est mesurée avec les
fonctions mêmes du garde : empreintes du flux vidéo, du son et des paquets, étiquettes du conteneur.

Refusé, sans rien écrire : une fiche qui porte déjà l'empreinte d'un film rendu (sa référence fige
ce film), un témoin dont la durée ou la cadence diffère de la fiche, ou dont les images n'arrivent
pas à intervalles réguliers, ou qui n'a pas exactement une piste vidéo et une piste son. Refusé aussi,
par content_check.py : un témoin muet, noir, figé, ou dont une phrase de la fiche n'a pas de voix.
Si l'écriture échoue, la référence précédente reste intacte. Refusé enfin (#126) : un journal où figurent
les mots du moteur pour une couche abandonnée, même dans un nom de fichier, et un témoin où un élément
prévu manque à une image (content_check.py, presence-reference.json).

Statut rendu : BLOCKED (code 2), rien n'est écrit ; UNVERIFIED (code 0), la référence est écrite mais
les éléments listés dans « unverified » n'ont pas de preuve ; PASS (code 0), tous sont mesurés. Le code
0 dit que la référence est écrite, pas que le témoin est bon. Le journal est tout ce que le moteur a
écrit, sur ses deux sorties, jusqu'à ce qu'il se termine. Rendu lancé ici ou journal importé, la règle est
la même : il doit se lire en entier, ne décrire qu'un rendu et finir par sa validation, sinon UNVERIFIED.
Rien ne prouve qu'un journal importé est celui du témoin. L'affichage en direct n'est qu'un confort : un
écran lent ou fermé ne change pas ce qui est jugé. Le délai du rendu est celui du garde. La référence
décrit le témoin, elle ne l'approuve pas : le regarder avant de refiger. Créé le 25 novembre 2026 depuis
le script écrit à la main pour le film 47.
"""

import argparse
import codecs
import contextlib
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
atomic_text = importlib.import_module("atomic_text")
film_guard = importlib.import_module("film_guard")
composition_check = importlib.import_module("composition_check")
content_check = importlib.import_module("content_check")
retouche_locale = importlib.import_module("retouche_locale")
FPS = 30
# Même commande que le garde : HyperFrames 0.8.33, mêmes options, sans réseau sortant.
render_command = film_guard.wrapper.render_command
# Secondes laissées à l'écran pour finir d'afficher un journal déjà jugé.
SCREEN_GRACE = 2
NO_TELEMETRY = {"HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"}


def load_guard(film):
    spec = importlib.util.spec_from_file_location(
        f"render_guarded_{abs(hash(str(film)))}", film / "render_guarded.py"
    )
    if (
        spec is None
        or spec.loader is None
        or not (film / "render_guarded.py").is_file()
    ):
        raise ValueError("garde du film introuvable : render_guarded.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.GUARD


def snapshot(film, guard, work):
    """Copie dans `work` les seules entrées que déclare le garde du film."""
    work.mkdir()
    for name in (*guard.config, *guard.media):
        if (film / name).is_file():
            # Une entrée peut être rangée dans un sous-dossier (insert dans compositions/).
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(film / name, work / name)


@contextlib.contextmanager
def shown_live(journal):
    """Affiche le journal à mesure qu'il s'écrit, sans que rien n'attende l'écran avant la fin."""
    over = threading.Event()

    def follow():
        decoder = codecs.getincrementaldecoder("utf-8")("replace")
        # Un terminal fermé arrête l'affichage, et lui seul.
        with contextlib.suppress(OSError, ValueError), open(journal, "rb") as log:
            while True:
                last = over.is_set()
                sys.stderr.write(decoder.decode(log.read()))
                if last:
                    return
                over.wait(0.2)

    journal.touch()
    screen = threading.Thread(target=follow, daemon=True)
    screen.start()
    try:
        yield
    finally:
        over.set()
        screen.join(timeout=SCREEN_GRACE)


def run_engine(command, journal):
    """Lance le moteur, qui écrit lui-même ses deux sorties dans un fichier : rien ne peut s'y perdre."""
    with open(journal, "wb") as log:
        subprocess.run(
            command,
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
            env=dict(os.environ, **NO_TELEMETRY),
            timeout=film_guard.wrapper.RENDER_TIMEOUT,
        )


def render_witness(film):
    """Rend le témoin et le dépose ; rend aussi ce que le journal du moteur ne permet pas d'affirmer."""
    guard = load_guard(film)
    target = film / "media" / (guard.output.stem + "-draft.mp4")
    if target.exists() or target.is_symlink():
        raise ValueError(f"témoin existant, non écrasé : {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".temoin-", dir=target.parent) as temp:
        work = Path(temp) / "project"
        snapshot(film, guard, work)
        # Refus avant tout rendu : un texte illisible ou qui déborde se voit sans rendre (issue 70).
        reasons = composition_check.run(work)
        if reasons:
            raise ValueError("composition refusée : " + ", ".join(reasons))
        rendered = Path(temp) / "rendered.mp4"
        journal = Path(temp) / "moteur.log"
        with shown_live(journal):
            run_engine(render_command(work, rendered), journal)
            gaps = journal_gaps(journal)
            os.link(rendered, target)
    return target, gaps


def journal_gaps(journal):
    """Refuse un journal qui signale une couche perdue ; rend ce qu'il ne permet pas d'affirmer."""
    if journal is None:
        return ["abandon de couche : aucun journal du moteur"]
    log = journal.read_text(errors="replace")
    film_guard.wrapper.refuse_layer_loss(log)
    if not film_guard.wrapper.render_ended(log):
        return ["abandon de couche : journal sans fin de rendu"]
    return []


def reference(film, draft):
    """Référence mesurée sur le témoin, et durée d'une image, que la présence n'a plus à remesurer."""
    fiche = json.loads((film / "provenance-manifest.json").read_text())
    duration = fiche["film"]["duration_s"]
    probe = film_guard.probe(draft)
    if not film_guard.one_video_one_sound(probe["streams"]):
        raise ValueError(content_check.ONE_TRACK_EACH)
    if abs(float(probe["format"]["duration"]) - duration) > 0.08:
        raise ValueError(
            f"témoin de {probe['format']['duration']} s, fiche de {duration} s"
        )
    rate = next(
        s["avg_frame_rate"] for s in probe["streams"] if s["codec_type"] == "video"
    )
    num, den = map(int, rate.split("/"))
    if den == 0 or abs(num / den - FPS) > 0.01:
        raise ValueError(f"témoin à {rate} images par seconde")
    # Une moyenne de 30 peut cacher une image en retard compensée par la suivante (ticket 68).
    period = retouche_locale.cadence(retouche_locale.frames(draft))
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(draft),
            "-map",
            "0:a:0",
            "-f",
            "s16le",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-",
        ]
    )
    return {
        "expected_pcm_sha256": hashlib.sha256(pcm).hexdigest(),
        "expected_video_stream_sha256": film_guard.video_stream_hash(draft),
        "expected_duration_s": duration,
        "expected_fps": FPS,
        "expected_packets_sha256": film_guard.packets_hash(draft),
        "expected_format_tags": probe["format"].get("tags", {}),
    }, period


def main():
    parser = argparse.ArgumentParser(
        description="Brouillon témoin et référence de sortie d'un film."
    )
    parser.add_argument("film", type=Path)
    parser.add_argument("--from", dest="draft", type=Path)
    parser.add_argument("--journal", type=Path)
    args = parser.parse_args()
    film = args.film.resolve()
    try:
        fiche = json.loads((film / "provenance-manifest.json").read_text())
        # Refus vérifié avant tout rendu : un rendu d'une minute ne doit pas précéder un refus connu.
        if fiche["film"].get("output_sha256"):
            raise ValueError(
                "fiche d'un film déjà rendu : sa référence fige ce film, rien n'est écrit"
            )
        if args.journal and not args.draft:
            raise ValueError("--journal ne s'emploie qu'avec --from")
        if args.draft:
            draft, gaps = args.draft.resolve(), journal_gaps(args.journal)
        else:
            draft, gaps = render_witness(film)
        # Un témoin muet, noir ou amputé d'une voix ne doit pas devenir la norme du film (ticket 78).
        reasons = content_check.run(film, draft)
        if not reasons:
            ref, period = reference(film, draft)
            reasons, unproven, _ = content_check.presence(film, draft, period)
            gaps = [*gaps, *unproven]
        if reasons:
            raise ValueError("témoin refusé : " + ", ".join(reasons))
        atomic_text.write_text(
            film / "output-reference.json", json.dumps(ref, indent=2) + "\n"
        )
    except (
        OSError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        subprocess.SubprocessError,
    ) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2
    print(
        json.dumps(
            {
                "status": "UNVERIFIED" if gaps else "PASS",
                "unverified": gaps,
                "witness": str(draft),
                "reference": "output-reference.json",
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
