"""Prépare les fiches du catalogue et synthétise leurs phrases avec la chaîne existante."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unicodedata

from scenarios import PILOTES, SCENARIOS, VARIANTES

ROOT = Path(__file__).resolve().parent
PILOTS = ROOT.parent
CHAIN = PILOTS.parent / "film-chain"
sys.path.insert(0, str(CHAIN))
import build_from_fiche
import place_cues
import synthesize_libra as libre

META = json.loads((ROOT / "catalogue.json").read_text())
SOURCE = PILOTS / "bouton-primaire/local/portable.html"


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def basename(index):
    label = META["components"][index]["label"].split(" · ")[0]
    ascii_label = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode()
    return f"{index:02d}-" + "-".join(ascii_label.lower().replace(":", " ").split())


def prepare():
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    looked_up = {}
    for i, component in enumerate(META["components"]):
        representative = VARIANTES.get(i, i)
        pilot = PILOTES.get(representative)
        if i in VARIANTES:
            original = META["components"][representative]
            assert [(f["type"], f["label"]) for f in original["fields"]] == [
                (f["type"], f["label"]) for f in component["fields"]
            ], component["id"]
        looked_up[component["id"]] = {
            "label": component["label"],
            "family": component["family"],
            "representative": META["components"][representative]["id"],
            "folder": f"../{pilot}" if pilot else basename(representative),
            "output": f"media/{pilot}.mp4" if pilot else f"media/{basename(representative)}-draft.mp4",
        }
    assert len(looked_up) == 52 and len({x["folder"] for x in looked_up.values()}) == 41
    write(ROOT / "correspondance.json", looked_up)
    for i, (intro, groups, outro) in SCENARIOS.items():
        slug = basename(i)
        folder = ROOT / slug
        if (folder / "provenance-manifest.json").exists():
            continue
        folder.mkdir(exist_ok=True)
        (folder / "local").mkdir(exist_ok=True)
        (folder / "local/portable.html").hardlink_to(SOURCE)
        component = META["components"][i]
        fields = component["fields"]
        cursor = 0
        steps = []
        for values, phrase in groups:
            if values[0] == "!ajouter":
                actions = [{"key": "extra", "type": "additional", "url": values[1], "value": values[2]}]
            else:
                actions = [
                    {"key": field["key"], "type": field["type"], "value": value}
                    for field, value in zip(fields[cursor:cursor + len(values)], values, strict=True)
                ]
                cursor += len(values)
            steps.append({"actions": actions, "phrase": phrase})
        assert cursor == len(fields), component["id"]
        title = component["label"].split(" · ")[0]
        if i == 29:
            title = "Image carrée et source"
        write(folder / "gestes.json", {"component": component, "steps": steps, "catalogue": META["id"]})
        cues = [("ouverture", intro), *((f"saisie{i}", part["phrase"]) for i, part in enumerate(steps, 1)), ("resultat", outro)]
        scenarios = [
            {"scene_id": cue, "shot_type": "continuous_action", "gesture_events": [cue],
             "result": {"event": cue, "observed_key": cue, "expected": True},
             "narration": {"text": phrase, "audio_ref": f"voice{i}.wav", "start_s": 0, "duration_s": 1},
             "caption": {"start_s": 0, "end_s": 1}, "evidence_status": "observed"}
            for i, (cue, phrase) in enumerate(cues, 1)
        ]
        write(folder / "provenance-manifest.json", {
            "manifest_version": 3, "pins_ref": "input-pins.json",
            "film": {"id": slug, "title": title, "capture_zoom": 1, "duration_s": 60,
                     "composition_ref": "index.html", "transcript_ref": "transcript.txt",
                     "caption_refs": ["captions.srt", "captions.vtt"], "output_ref": f"media/{slug}.mp4",
                     "output_sha256": None, "inputs_sha256": None, "approval": {"status": "DRAFT", "ref": None},
                     "open_checks": ["Écoute éditoriale et visionnage humain en attente."]},
            "source": {"ref": "local/portable.html", "sha256": source_hash, "captured_on": "2026-12-03",
                       "authorization": "Atelier portable e41c3bf, lettre et adresses fictives. Copie locale."},
            "capture": {"media_ref": "capture.mp4", "events_ref": "capture-events.json"}, "scenes": scenarios,
        })
        for item in ("package.json", "hyperframes.json"):
            shutil.copyfile(PILOTS / "bouton-primaire" / item, folder / item)


def speak():
    engine = None

    def load(model):
        nonlocal engine
        if engine is None:
            engine = libre.LibraEngine(model)
        return engine

    for idx in SCENARIOS:
        folder = ROOT / basename(idx)
        fiche = folder / "provenance-manifest.json"
        if (folder / "local/pret").exists():
            continue
        try:
            if not (folder / "narration-synthesis.json").exists():
                libre.synthesize(folder, libre.DEFAULT_MODEL, "nina", load=load)
            data = json.loads(fiche.read_text())
            placed = place_cues.place(data, folder, 1.8, 0.9, 0.28, 1.7)
            write(fiche, placed)
            subprocess.run([sys.executable, str(CHAIN / "build_from_fiche.py"), str(fiche)], check=True)
            (folder / "local/pret").touch()
            print(folder.name, placed["film"]["duration_s"], flush=True)
        except (ValueError, OSError, subprocess.SubprocessError) as err:
            print(f"{folder.name} — refus de la narration : {err}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voix", action="store_true")
    args = parser.parse_args()
    prepare()
    if args.voix:
        speak()
