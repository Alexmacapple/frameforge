"""Pose les repères d'une partie du film unique, avec un écart propre à chaque scène.

Usage : python3 poser_reperes.py FICHE ECARTS_JSON
ECARTS_JSON associe un rang de scène (1 pour la première) à l'écart qui la précède, en secondes ;
les autres scènes suivent l'écart par défaut. Même calcul que film-chain/place_cues.py (durées
mesurées par ffprobe, sous-titre encadrant la phrase, marge et fin de film), écarts mis à part.
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "film-chain"))
from place_cues import measured  # noqa: E402

FIRST, GAP, PAD, TAIL = 1.8, 2.0, 0.3, 3.0


def main(fiche_path, gaps_path):
    path = Path(fiche_path)
    fiche = json.loads(path.read_text())
    if fiche["film"].get("output_sha256"):
        sys.exit("fiche d'un film déjà rendu : rien n'est écrit")
    gaps = {int(k): float(v) for k, v in json.loads(Path(gaps_path).read_text()).items()}
    t, last_end = FIRST, 0.0
    for i, scene in enumerate(fiche["scenes"], 1):
        if i > 1:
            t += gaps.get(i, GAP)
        d = measured(path.parent / scene["narration"]["audio_ref"])
        start = round(t, 3)
        scene["narration"]["start_s"], scene["narration"]["duration_s"] = start, d
        last_end = round(t + d + PAD, 3)
        scene["caption"]["start_s"], scene["caption"]["end_s"] = start, last_end
        t += d
    fiche["film"]["duration_s"] = max(round(t + TAIL), math.ceil(last_end))
    path.write_text(json.dumps(fiche, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({"status": "PASS", "duration_s": fiche["film"]["duration_s"]}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
