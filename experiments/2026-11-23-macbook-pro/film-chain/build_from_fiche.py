"""Génère les fichiers texte du film depuis la fiche (provenance-manifest.json).

La fiche est la seule source : composition HyperFrames, sous-titres SRT et VTT, transcription.
L'habillage (cadre, couleurs, taille du texte) reste dans ce fichier. Il dépend de la version de la
fiche : la version 1 garde le bandeau d'origine, octet pour octet ; la version 2 ajoute un titre
d'ouverture, met les sous-titres en cartouche et agrandit la capture selon film.capture_zoom.
Sans option, les fichiers sont écrits. Avec --check, rien n'est écrit : code 1 si un fichier
présent diffère de ce que la fiche génère. Un chemin de fiche en argument vise un autre film.
Chaque fichier est remplacé entier : si une écriture échoue, il garde son ancien contenu. Les fichiers
déjà remplacés le restent ; relancer la commande termine la génération.
"""

import html
import importlib
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
atomic_text = importlib.import_module("atomic_text")

HEAD = (
    '<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>*{box-sizing:border-box}'
    "html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#111;color:white;"
    "font-family:Arial,sans-serif}</style></head><body>\n"
)
CAPTION_STYLE = (
    "position:absolute;bottom:0;width:100%;background:#111;color:white;text-align:center;"
    "padding:20px;font-size:38px"
)
VIDEO_STYLE = "position:absolute;inset:0;width:100%;height:100%;object-fit:fill"
# Version 2. Le cartouche se pose sur le fond clair de la page filmée, d'où l'ombre portée.
HEAD_V2 = HEAD.replace("background:#111;color:white", "background:#f6f7fa;color:white")
CARTOUCHE_STYLE = (
    "position:absolute;left:50%;bottom:44px;transform:translateX(-50%);max-width:1680px;"
    "width:max-content;background:rgba(17,17,17,.9);color:#fff;text-align:center;"
    "padding:18px 36px;border-radius:14px;font-size:42px;line-height:1.3;"
    "box-shadow:0 10px 30px rgba(17,24,39,.22)"
)
TITLE_STYLE = CARTOUCHE_STYLE.replace(
    "font-size:42px", "font-size:46px;font-weight:700"
)
# Le titre s'affiche de TITLE_START jusqu'à TITLE_GAP avant le premier sous-titre, et au moins jusqu'à
# TITLE_END ; le premier sous-titre ne doit pas commencer avant. place_cues.py laisse le temps de lire.
TITLE_START, TITLE_END, TITLE_GAP = 0.2, 1.4, 0.4
# Version 3 : un sous-titre tient en CUE_LINES lignes de LINE_CHARS caractères au plus. Ordre de
# grandeur courant du sous-titrage (deux lignes d'une quarantaine de caractères) ; la valeur exacte
# reste à confronter au lecteur de destination (#37).
LINE_CHARS, CUE_LINES = 42, 2


def wrap(text):
    """Lignes remplies mot à mot jusqu'à LINE_CHARS ; un mot plus long garde sa ligne, entier."""
    lines = []
    for word in text.split(" "):
        if lines and len(lines[-1]) + 1 + len(word) <= LINE_CHARS:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def fits(text):
    return len(wrap(text)) <= CUE_LINES


# Coupures possibles, de la meilleure à la pire : fin de phrase, ponctuation dans la phrase.
BREAKS = (re.compile(r"(?<=[.!?…])\s+"), re.compile(r"(?<=[,;:])\s+"))


def pieces(text, level=0):
    """Morceaux qui tiennent chacun dans un sous-titre, coupés au meilleur endroit possible."""
    if fits(text):
        return [text]
    if level == len(BREAKS):
        # Plus de ponctuation : on coupe entre deux mots, sous-titre plein par sous-titre plein.
        lines = wrap(text)
        return [
            " ".join(lines[i : i + CUE_LINES]) for i in range(0, len(lines), CUE_LINES)
        ]
    parts = BREAKS[level].split(text)
    if len(parts) == 1:
        return pieces(text, level + 1)
    return [p for part in parts for p in pieces(part, level + 1)]


def split_caption(text):
    """Découpe une phrase en sous-titres de CUE_LINES lignes au plus, rendus ligne par ligne.

    Les morceaux voisins sont regroupés tant que le sous-titre tient : on coupe d'abord aux fins
    de phrase, puis aux virgules et points-virgules, et entre deux mots seulement en dernier
    recours. Aucun mot n'est coupé, aucun n'est perdu.
    """
    cues = []
    for piece in pieces(text):
        if cues and fits(cues[-1] + " " + piece):
            cues[-1] += " " + piece
        else:
            cues.append(piece)
    return [wrap(cue) for cue in cues]


# Version 4 : une scène « insert » montre une sous-composition HyperFrames à la place de la capture.
# Le fichier de l'insert déclare cet identifiant et y inscrit sa timeline (window.__timelines).
INSERT_ID = "insert"


def inserts(fiche):
    return [s for s in fiche["scenes"] if s["shot_type"] == "insert"]


def capture_end(fiche):
    """La capture joue jusqu'au début du premier insert, ou jusqu'à la fin du film."""
    found = inserts(fiche)
    return found[0]["narration"]["start_s"] if found else fiche["film"]["duration_s"]


def insert_windows(fiche):
    """(fichier, début, durée) de chaque insert : de sa phrase jusqu'au suivant, ou à la fin."""
    found = inserts(fiche)
    starts = [s["narration"]["start_s"] for s in found] + [fiche["film"]["duration_s"]]
    return [
        (s["insert_ref"], starts[i], starts[i + 1] - starts[i])
        for i, s in enumerate(found)
    ]


def title_end(fiche):
    """Fin du titre d'ouverture : il laisse la place au premier sous-titre."""
    first = fiche["scenes"][0]["caption"]["start_s"]
    return max(TITLE_END, round(first - TITLE_GAP, 3))


def caption_cues(fiche):
    """Sous-titres de chaque scène : liste de (début, fin, lignes).

    Versions 1 et 2 : un sous-titre par phrase, sur une ligne, aux repères de la fiche. Version 3 :
    la phrase est découpée et sa fenêtre partagée au prorata des caractères, sans trou ; le premier
    morceau commence et le dernier finit aux repères de la fiche.
    """
    out = []
    for scene in fiche["scenes"]:
        text, window = scene["narration"]["text"], scene["caption"]
        start, end = window["start_s"], window["end_s"]
        if fiche["manifest_version"] < 3:
            out.append([(start, end, [text])])
            continue
        parts = split_caption(text)
        sizes = [len(" ".join(p)) for p in parts]
        bounds = [start]
        for i in range(1, len(parts)):
            bounds.append(round(start + (end - start) * sum(sizes[:i]) / sum(sizes), 3))
        bounds.append(end)
        out.append([(bounds[i], bounds[i + 1], p) for i, p in enumerate(parts)])
    return out


def number(value):
    """Écrit 10 et non 10.0, 2.78 et non 2.7800000000000002 : au millième, quelle que soit la taille."""
    text = f"{round(float(value), 3):.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def clock(seconds, separator):
    millis = round(float(seconds) * 1000)
    return f"{millis // 3600000:02d}:{millis // 60000 % 60:02d}:{millis // 1000 % 60:02d}{separator}{millis % 1000:03d}"


def video_style(zoom):
    """Capture agrandie depuis le haut, centrée en largeur : ce qui dépasse du cadre est rogné."""
    side = number((1 - zoom) * 50)
    size = number(zoom * 100)
    return f"position:absolute;left:{side}%;top:0;width:{size}%;height:{size}%;object-fit:fill"


def composition(fiche):
    v2 = fiche["manifest_version"] >= 2
    caption_style = CARTOUCHE_STYLE if v2 else CAPTION_STYLE
    capture_style = video_style(fiche["film"]["capture_zoom"]) if v2 else VIDEO_STYLE
    duration = number(fiche["film"]["duration_s"])
    root_open = (
        f'<div id="root" data-composition-id="main" data-no-timeline data-start="0" data-duration="{duration}" '
        'data-width="1920" data-height="1080">'
    )
    video = (
        f'<video id="form-capture" class="clip" src="{html.escape(fiche["capture"]["media_ref"])}" muted playsinline '
        f'data-start="0" data-duration="{number(capture_end(fiche))}" data-track-index="0" '
        f'style="{capture_style}"></video>'
    )
    lines = [root_open, video]
    # Placé juste après la capture : le titre et les sous-titres, écrits ensuite, passent devant.
    for ref, start, length in insert_windows(fiche):
        lines.append(
            f'<div id="insert1" class="clip" data-composition-id="{INSERT_ID}" '
            f'data-composition-src="{html.escape(ref)}" data-start="{number(start)}" '
            f'data-duration="{number(length)}" data-track-index="5"></div>'
        )
    if v2:
        lines.append(
            f'<div id="title" class="clip" data-start="{number(TITLE_START)}" '
            f'data-duration="{number(title_end(fiche) - TITLE_START)}" data-track-index="7" '
            f'style="{TITLE_STYLE}">{html.escape(fiche["film"]["title"], quote=False)}</div>'
        )
    shown = 0
    for i, (scene, cues) in enumerate(zip(fiche["scenes"], caption_cues(fiche)), 1):
        voice = scene["narration"]
        lines.append(
            f'<audio id="voice{i}" src="{html.escape(voice["audio_ref"])}" data-start="{number(voice["start_s"])}" '
            f'data-duration="{number(voice["duration_s"])}" data-track-index="{i}"></audio>'
        )
        # Les lignes d'un sous-titre se suivent : le cartouche les replie à sa largeur.
        for start, end, text in cues:
            shown += 1
            lines.append(
                f'<div id="caption{shown}" class="clip" data-start="{number(start)}" '
                f'data-duration="{number(end - start)}" data-track-index="6" '
                f'style="{caption_style}">{html.escape(" ".join(text), quote=False)}</div>'
            )
    return (HEAD_V2 if v2 else HEAD) + "\n".join(lines) + "\n</div></body></html>\n"


def subtitles(fiche, separator, numbered):
    blocks = []
    flat = [cue for cues in caption_cues(fiche) for cue in cues]
    for i, (start, end, text) in enumerate(flat, 1):
        cue = f"{clock(start, separator)} --> {clock(end, separator)}"
        blocks.append(
            (f"{i}\n" if numbered else "") + f"{cue}\n" + "\n".join(text) + "\n"
        )
    return "\n".join(blocks)


GENERATED_SUFFIXES = (".html", ".txt", ".srt", ".vtt")


def unsafe_targets(fiche):
    """Noms que la génération ne doit pas écrire : hors du dossier, ou déjà pris par une entrée.

    La fiche choisit le nom des fichiers générés. Sans ce contrôle, une fiche qui nomme la
    capture comme transcription la ferait réécrire.
    """
    film = fiche["film"]
    targets = [film["composition_ref"], film["transcript_ref"], *film["caption_refs"]]
    taken = {
        "provenance-manifest.json",
        fiche["pins_ref"],
        fiche["capture"]["media_ref"],
        fiche["capture"]["events_ref"],
        fiche["source"]["ref"],
        film["output_ref"],
        *[scene["narration"]["audio_ref"] for scene in fiche["scenes"]],
    }
    # Deux écritures d'un même fichier (« ./a.html », « A.html » sur un disque qui ignore la
    # casse) se comparent une fois ramenées à une seule forme.
    spelled = [same_file_key(name) for name in targets]
    taken = {same_file_key(name) for name in taken}
    return sorted(
        {
            str(name)
            for name in targets
            if not isinstance(name, str)
            or Path(name).is_absolute()
            or ".." in Path(name).parts
            or os.path.normpath(name) != name
            or not name.endswith(GENERATED_SUFFIXES)
            or same_file_key(name) in taken
            or spelled.count(same_file_key(name)) > 1
        }
    )


def same_file_key(name):
    """Forme unique d'un nom de fichier, pour reconnaître deux écritures du même fichier."""
    if not isinstance(name, str):
        return name
    # Un accent s'écrit en un caractère ou en deux : macOS y voit le même fichier.
    return unicodedata.normalize("NFC", os.path.normpath(name)).casefold()


def kept_files(fiche, root, path):
    """Fichiers du film que la génération ne doit jamais réécrire, quel que soit leur nom.

    La fiche elle-même, le fichier d'empreintes, les médias, la source et le document
    d'approbation. Les fichiers générés sont eux aussi figés par empreinte : le fichier
    d'empreintes ne dit donc pas, à lui seul, ce qui est à conserver.
    """
    film = fiche["film"]
    names = [
        fiche["pins_ref"],
        fiche["capture"]["media_ref"],
        fiche["capture"]["events_ref"],
        fiche["source"]["ref"],
        film["output_ref"],
        (film.get("approval") or {}).get("ref"),
        *[scene["narration"]["audio_ref"] for scene in fiche["scenes"]],
    ]
    return [Path(path)] + [Path(root) / name for name in names if isinstance(name, str)]


def overwrites_kept_file(root, name, kept):
    """Vrai si écrire ce nom réécrirait un fichier à conserver, y compris par un lien."""
    target = Path(root) / name
    for other in kept:
        if target.resolve() == other.resolve():
            return True
        # Un lien physique donne deux noms au même fichier.
        if target.exists() and other.exists() and os.path.samefile(target, other):
            return True
    return False


def through_link(root, name):
    """Vrai si écrire ce nom passerait par un lien symbolique, fichier ou dossier."""
    parts = Path(name).parts
    return any(
        (Path(root).joinpath(*parts[: i + 1])).is_symlink() for i in range(len(parts))
    )


def render(fiche):
    """Contenu de chaque fichier, par nom, tel que la fiche le détermine."""
    unsafe = unsafe_targets(fiche)
    if unsafe:
        raise ValueError("nom de fichier généré refusé : " + ", ".join(unsafe))
    film = fiche["film"]
    files = {
        film["composition_ref"]: composition(fiche),
        # Le titre est un texte affiché que la voix ne dit pas : il ouvre la transcription.
        film["transcript_ref"]: (film["title"] + "\n" if "title" in film else "")
        + "".join(s["narration"]["text"] + "\n" for s in fiche["scenes"]),
    }
    for ref in film["caption_refs"]:
        if ref.endswith(".srt"):
            files[ref] = subtitles(fiche, ",", numbered=True)
        elif ref.endswith(".vtt"):
            files[ref] = "WEBVTT\n\n" + subtitles(fiche, ".", numbered=False)
        else:
            raise ValueError("format de sous-titres non pris en charge : " + ref)
    return files


def stale_files(fiche, root):
    """Fichiers absents ou différents de ce que la fiche génère."""
    root = Path(root)
    return sorted(
        name
        for name, text in render(fiche).items()
        if not (root / name).is_file() or (root / name).read_bytes() != text.encode()
    )


def main():
    # Sans chemin, la fiche du dossier courant ; avec un chemin, celle du film visé.
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = [a for a in sys.argv[1:] if a.startswith("--")]
    # Une option mal tapée ne doit pas devenir « écrire » : elle est refusée.
    if len(paths) > 1 or any(a != "--check" for a in options):
        print(
            json.dumps(
                {
                    "status": "BLOCKED",
                    "reason": "usage : [--check] [chemin de la fiche]",
                },
                ensure_ascii=False,
            )
        )
        return 2
    path = (
        Path(paths[0]).resolve() if paths else Path.cwd() / "provenance-manifest.json"
    )
    try:
        fiche, root = json.loads(path.read_text()), path.parent
        # Chargé ici : check_manifest importe ce module pour ses constantes.
        problems = importlib.import_module("check_manifest").schema_problems(fiche)
        if problems:
            raise ValueError("fiche refusée par son schéma : " + " ; ".join(problems))
        stale = stale_files(fiche, root)
        # Écrire à travers un lien modifierait un fichier que la fiche ne nomme pas.
        linked = [name for name in stale if through_link(root, name)]
        if linked and "--check" not in options:
            raise ValueError(
                "fichier généré qui passe par un lien, rien n'est écrit : "
                + ", ".join(linked)
            )
        kept = kept_files(fiche, root, path)
        lost = [name for name in stale if overwrites_kept_file(root, name, kept)]
        if lost and "--check" not in options:
            raise ValueError(
                "la génération réécrirait un fichier du film à conserver, rien n'est écrit : "
                + ", ".join(lost)
            )
        if "--check" not in options:
            for name in stale:
                atomic_text.write_text(root / name, render(fiche)[name])
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2
    if "--check" in sys.argv[1:]:
        print(json.dumps({"status": "FAIL" if stale else "PASS", "stale": stale}))
        return 1 if stale else 0
    print(json.dumps({"status": "PASS", "written": stale}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
