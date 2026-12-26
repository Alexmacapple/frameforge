"""Copie les films approuvés et leurs entrées sur un autre support, empreintes vérifiées.

Usage : python3 copier_approuves.py DOSSIER_DES_FILMS SUPPORT [--verifier]

Seuls les films dont la fiche porte l'approbation REVIEWED sont pris. Chaque fichier est comparé à
l'empreinte de la fiche ou du fichier d'empreintes avant la copie, puis relu sur le support. Une
copie déjà présente et différente n'est jamais écrasée. Le support doit exister : un disque débranché
est refusé. Un film dit approuvé dont la fiche échoue à check_manifest.py est copié et signalé.
--verifier relit le support sans rien copier. Code de sortie : 0 tout est à l'abri, 1 sinon.
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import check_manifest

FICHE = "provenance-manifest.json"


def sha(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def expected_files(folder, fiche):
    """Fichiers figés du film : ses entrées, son fichier d'empreintes et son MP4."""
    pins_ref = fiche.get("pins_ref", "input-pins.json")
    files = dict(json.loads((folder / pins_ref).read_text(encoding="utf-8")))
    files[pins_ref] = sha(folder / pins_ref)
    files[fiche["film"]["output_ref"]] = fiche["film"]["output_sha256"]
    return files


def failed_checks(fiche, folder):
    """Contrôles de la fiche en échec ; une fiche trop abîmée pour être contrôlée en est un."""
    try:
        results = check_manifest.check_data(fiche, folder)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return [f"controle_impossible : {type(error).__name__}"]
    return sorted({r["check"] for r in results if r["status"] == "FAIL"})


def copy_file(source, target, digest, check):
    """Rend (motif d'échec ou None, copie faite)."""
    if target.exists():
        return (None if sha(target) == digest else "copie_existante_differente"), False
    if check:
        return "copie_absente", False
    if not source.is_file():
        return "source_absente", False
    if sha(source) != digest:
        return "source_differente_de_la_fiche", False
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=target.parent, prefix=".copie-")
    os.close(handle)
    try:
        shutil.copyfile(source, name)
        if sha(name) != digest:
            return "copie_alteree", False
        os.replace(name, target)
    finally:
        Path(name).unlink(missing_ok=True)
    return None, True


def copy_approved(root, support, check=False):
    root, support = Path(root).resolve(), Path(support).resolve()
    report = {
        "status": "FAIL",
        "films": [],
        "not_approved": [],
        "copied": 0,
        "problems": [],
    }
    if not support.is_dir():
        report["problems"].append(["support_absent", str(support)])
        return report
    for path in sorted(root.rglob(FICHE)):
        folder = path.parent
        name = folder.relative_to(root).as_posix()
        try:
            fiche = json.loads(path.read_text(encoding="utf-8"))
            if fiche.get("film", {}).get("approval", {}).get("status") != "REVIEWED":
                report["not_approved"].append(name)
                continue
            files = expected_files(folder, fiche)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            report["problems"].append(["fiche_illisible", name, type(error).__name__])
            continue
        report["films"].append(name)
        # Signalé, et copié quand même : cette copie protège des fichiers absents de Git.
        failed = failed_checks(fiche, folder)
        if failed:
            report["problems"].append(["fiche_en_echec", name, ", ".join(failed)])
        for ref, digest in files.items():
            source = folder / ref
            if not source.resolve().is_relative_to(folder):
                report["problems"].append(["chemin_hors_du_film", name, ref])
                continue
            try:
                problem, done = copy_file(source, support / name / ref, digest, check)
            except OSError as error:
                problem, done = f"erreur_de_fichier : {error.strerror}", False
            report["copied"] += done
            if problem:
                report["problems"].append([problem, name, ref])
    if not report["films"]:
        report["problems"].append(["aucun_film_approuve", str(root)])
    if not report["problems"]:
        report["status"] = "PASS"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("films")
    parser.add_argument("support")
    parser.add_argument("--verifier", action="store_true")
    args = parser.parse_args()
    report = copy_approved(args.films, args.support, args.verifier)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
