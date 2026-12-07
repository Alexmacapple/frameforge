"""Capture et rend des brouillons locaux via la chaîne FrameForge."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from preparer import CHAIN, ROOT, basename
from scenarios import SCENARIOS

ENV = dict(os.environ, npm_config_offline="true", FF_CAPTURE_LANG="fr-FR")
PINS = ("index.html", "hyperframes.json", "package.json", "captions.srt", "captions.vtt",
        "transcript.txt", "capture-events.json", "provenance-manifest.json")


def run(folder, step, *args, timeout=360):
    path = folder / "local" / f"{step}.log"
    with path.open("w") as log:
        proc = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, env=ENV, timeout=timeout)
    if proc.returncode:
        raise RuntimeError(f"{step} code {proc.returncode} — {path.relative_to(ROOT)}")


def guard_inputs(folder, fiche):
    media = ("capture.mp4", *(s["narration"]["audio_ref"] for s in fiche["scenes"]))
    sha = {key: hashlib.sha256((folder / key).read_bytes()).hexdigest() for key in (*PINS, *media)}
    (folder / "input-pins.json").write_text(json.dumps(sha, indent=2) + "\n")
    shutil.copyfile(folder / "index.html", folder / "baseline.html")
    (folder / "render_guarded.py").write_text(f'''"""Entrées du garde FrameForge pour cette capsule."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "film-chain"))

from film_guard import FilmGuard

PIN_MANIFEST_SHA256 = "{'0' * 64}"
PIN_HTML_SHA256 = "{'0' * 64}"
PIN_OUTPUT_REFERENCE_SHA256 = "{'0' * 64}"
GUARD = FilmGuard(root=ROOT, prefix="film", media={media!r},
                  config={(*PINS, "input-pins.json", "output-reference.json")!r},
                  pins_ref="input-pins.json", reference_ref="output-reference.json",
                  output="media/{folder.name}.mp4",
                  pins=(PIN_MANIFEST_SHA256, PIN_HTML_SHA256, PIN_OUTPUT_REFERENCE_SHA256))
validate_output = GUARD.validate_output

if __name__ == "__main__":
    sys.exit(GUARD.main(GUARD.preflight, validate_output))
''')


def capture(folder):
    fichepath = folder / "provenance-manifest.json"
    fiche = json.loads(fichepath.read_text())
    if not (folder / "capture-events.json").exists():
        run(folder, "capture", "node", str(ROOT / "capture.cjs"), folder.name, timeout=150)
    guard_inputs(folder, fiche)
    with (folder / "local/fiche.log").open("w") as log:
        subprocess.run([sys.executable, str(CHAIN / "check_manifest.py"), str(fichepath)], stdout=log, stderr=log, timeout=60)
    if "FAIL " in (folder / "local/fiche.log").read_text():
        raise RuntimeError(f"fiche refusée — {folder.name}")


def render(folder):
    witness = folder / "media" / f"{folder.name}-draft.mp4"
    if not (folder / "output-reference.json").exists():
        if witness.exists():
            run(folder, "temoin", sys.executable, str(CHAIN / "witness_reference.py"), str(folder), "--from", str(witness))
        else:
            run(folder, "temoin", sys.executable, str(CHAIN / "witness_reference.py"), str(folder), timeout=600)
    run(folder, "empreintes", sys.executable, str(CHAIN / "repin.py"), str(folder))
    run(folder, "decodage", "ffmpeg", "-v", "error", "-xerror", "-i", str(witness), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")
    run(folder, "audio", sys.executable, str(CHAIN / "measure_audio.py"), str(witness))
    shutil.copyfile(folder / "local/audio.log", folder / "mesure-audio.json")
    sheet = witness.with_name(f"{folder.name}-planche.png")
    if not sheet.exists():
        run(folder, "planche", sys.executable, str(CHAIN / "contact_sheet.py"), str(witness), "--out", str(sheet))
    (folder / "local/recette-ok").touch()


def produce(capture_workers, render_workers, follow, selected):
    folders = [ROOT / basename(i) for i in SCENARIOS if not selected or i in selected]
    pending = set(folder for folder in folders if not (folder / "local/recette-ok").exists())
    active = {}
    deadline = time.monotonic() + 1800
    with ThreadPoolExecutor(capture_workers) as capture_pool, ThreadPoolExecutor(render_workers) as render_pool:
        while pending or active:
            for folder in folders:
                if folder not in pending or not (folder / "local/pret").exists():
                    continue
                pending.remove(folder)
                active[capture_pool.submit(capture, folder)] = (folder, "capture")
            if not active:
                if not follow or time.monotonic() > deadline:
                    break
                time.sleep(2)
                continue
            done, _ = wait(active, timeout=2, return_when=FIRST_COMPLETED)
            for future in done:
                folder, stage = active.pop(future)
                try:
                    future.result()
                except (RuntimeError, OSError, subprocess.SubprocessError) as err:
                    print(f"FAIL {folder.name} — {err}", flush=True)
                    continue
                if stage == "capture":
                    print(f"CAPTURE {folder.name}", flush=True)
                    active[render_pool.submit(render, folder)] = (folder, "rendu")
                else:
                    print(f"PASS {folder.name}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=int, default=6)
    parser.add_argument("--rendus", type=int, default=5)
    parser.add_argument("--attendre-voix", action="store_true")
    parser.add_argument("--composant", type=int, action="append", default=[])
    args = parser.parse_args()
    produce(args.captures, args.rendus, args.attendre_voix, args.composant)
