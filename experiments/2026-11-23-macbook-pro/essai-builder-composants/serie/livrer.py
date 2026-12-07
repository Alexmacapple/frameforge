"""Construit l’index local quand toutes les capsules sont techniquement vérifiées."""
from collections import defaultdict
import hashlib
from html import escape
import json
import subprocess
from urllib.parse import quote

from preparer import ROOT

DELIVERY = ROOT / "Catalogue"
CORRESPONDENCE = ROOT / "correspondance.json"


def text(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def link(source, target):
    if target.exists():
        if target.samefile(source):
            return
        raise RuntimeError(f"Un autre fichier occupe {target}")
    target.hardlink_to(source)


def identify(entry):
    folder = (ROOT / entry["folder"]).resolve()
    ficha = text(folder / "provenance-manifest.json")
    film = ficha["film"]
    mesure = text(folder / "mesure-audio.json")
    pilot = entry["folder"].startswith("../")
    video = folder / entry["output"]
    assert video.name == mesure["video"]
    if not pilot:
        assert (folder / "local/recette-ok").exists()
        capture = text(folder / "capture-events.json")
        assert capture["layoutRevision"] == 2
        if entry["representative"] in {"mail-03", "mail-31", "mail-37", "mail-46", "mail-47", "mail-48"}:
            assert capture["fileNoteBelow"]
        assert all(capture["observed"].values()) and len(capture["observed"]) == len(ficha["scenes"])
        assert text(folder / "output-reference.json")["expected_duration_s"] == film["duration_s"]
        assert "-draft.mp4" in video.name
    assert mesure["status"] == "PASS" and not mesure["digital_silence"]
    assert sha(video) == mesure["output_sha256"]
    assert abs(float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(video)], text=True
    )) - film["duration_s"]) < 0.08
    return folder, film, mesure, video


def page(sections, total):
    content = []
    for family, rows in sections.items():
        content.extend([
            f'<section><h2>{escape(family)}</h2>',
            '<ul>',
            *rows,
            '</ul></section>',
        ])
    return """<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capsules du catalogue de courriels</title>
<style>
  :root {color-scheme: light; background:#f2f4fa; color:#161635; font: 1.125rem/1.55 system-ui,sans-serif}
  body {margin:0 auto; max-width:76rem; padding:2rem clamp(1rem,4vw,4rem)}
  header {border-top:.25rem solid #000091; padding-top:.7rem; margin-bottom:2.5rem}
  h1 {font-size:clamp(2rem,4vw,3rem); line-height:1.13; margin:.6em 0 .4em}
  h2 {margin-top:0; font-size:1.4rem}
  p {max-width:60ch}
  main {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,22rem),1fr)); gap:1.25rem}
  section {padding:1.2rem 1.4rem; border:1px solid #d5daea; background:#fff; border-radius:.6rem}
  ul {list-style:none; padding:0; margin:0}
  li {border-top:1px solid #d5daea; padding:.75rem 0}
  a {color:#000091; text-underline-offset:.18em}
  a:focus-visible {outline:.16rem solid #000091; outline-offset:.2rem}
  small {display:block; color:#45455a; line-height:1.4}
</style></head>
<body><header><h1>Capsules du catalogue de courriels</h1>
<p>52 entrées, 41 vidéos sous-titrées et narrées par Nina. """ + total + """ au total.</p>
<p>Chaque capsule montre l’aperçu du courriel et la saisie dans l’atelier. Les variantes signalées partagent les mêmes champs.</p>
<p><a href="RECETTE.md">Recette technique et provenance</a></p></header><main>
""" + "\n".join(content) + "\n</main></body></html>\n"


def index():
    mapping = text(CORRESPONDENCE)
    records = {}
    incomplete = {}
    for key, entry in mapping.items():
        if key != entry["representative"]:
            continue
        try:
            records[key] = identify(entry)
        except (AssertionError, OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
            incomplete[key] = str(err) or "recette incomplète"
    if incomplete:
        print(json.dumps(incomplete, ensure_ascii=False))
        return 2
    assert len(records) == 41 and len(mapping) == 52

    for folder in ("Vidéos", "Sous-titres", "Transcriptions"):
        (DELIVERY / folder).mkdir(parents=True, exist_ok=True)

    references = {}
    report = [
        "# Recette du catalogue vidéo", "",
        "3 décembre 2026. Atelier `e41c3bf`, FrameForge `384ff38`. "
        "Trois pilotes déjà produits et trente-huit nouveaux brouillons témoins HyperFrames.",
        "",
        "**PASS** — Couverture des 52 entrées, gestes et résultats vérifiés dans la capture "
        "pour les 38 nouveaux films, décodage vidéo et audio, mesure sonore et concordance des "
        "transcriptions et sous-titres avec les fiches. Le contre-essai du titre principal refuse la "
        "capture lorsque la saisie est omise. Chaque fichier ci-dessous est identifié par son empreinte.",
        "",
        "**UNVERIFIED** — Revue éditoriale complète et écoute humaine du nouveau lot. Les nouveaux MP4 "
        "suivent la recette du brouillon témoin. Pour les trois pilotes, la recette du 3 décembre établit "
        "aussi l’identité octet pour octet du témoin et du rendu gardé. Les adresses de démonstration sont fictives. "
        "La réception effective du pré-en-tête et le comportement dans une messagerie restent un point de revue.",
        "",
        "**NOT_APPLICABLE** — Contrôle sur un support de diffusion pour ce lot de brouillons locaux.",
        "",
        "| Entrée de référence | Durée | LUFS | SHA-256 du MP4 |",
        "|---|---:|---:|---|",
    ]
    total = 0
    for key, (folder, film, mesure, video) in records.items():
        number = key.split("-")[-1]
        name = f"{number} {film['title']}".replace(":", "–").replace("/", "–")
        href = f"Vidéos/{name}.mp4"
        link(video, DELIVERY / href)
        link(folder / "captions.srt", DELIVERY / f"Sous-titres/{name}.srt")
        link(folder / "transcript.txt", DELIVERY / f"Transcriptions/{name}.txt")
        references[key] = (name, href, film["duration_s"])
        total += film["duration_s"]
        level = str(mesure["integrated_lufs"]).replace(".", ",").replace("-", "−")
        report.append(f"| {film['title']} | {film['duration_s']} s | {level} | `{mesure['output_sha256']}` |")

    sections = defaultdict(list)
    for key, entry in mapping.items():
        representative = entry["representative"]
        name, href, duration = references[representative]
        variant = f" · Même saisie que « {escape(mapping[representative]['label'])} »" if key != representative else ""
        sections[entry["family"]].append(
            f'<li><a href="{quote(href)}">{escape(entry["label"])}</a>'
            f'<small>{duration} s{variant} · '
            f'<a href="{quote(f"Sous-titres/{name}.srt")}" aria-label="{escape("Sous-titres pour " + entry["label"])}">Sous-titres</a> · '
            f'<a href="{quote(f"Transcriptions/{name}.txt")}" aria-label="{escape("Transcription pour " + entry["label"])}">Transcription</a>'
            f'</small></li>'
        )
    duration = f"{total // 60} min {total % 60:02d} s"
    (DELIVERY / "Ouvrir le catalogue.html").write_text(page(sections, duration))
    (DELIVERY / "RECETTE.md").write_text("\n".join(report) + "\n")
    print(f"PASS — {len(mapping)} entrées, {len(records)} MP4, {duration}")
    return 0


if __name__ == "__main__":
    raise SystemExit(index())
