"""Tests du contrôle de la fiche de film (manifeste de provenance, FF-04)."""

import copy
import importlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
sys.path.insert(0, str(D.parents[1] / "film-chain"))
m = importlib.import_module("check_manifest")
MANIFEST = json.loads((D / "provenance-manifest.json").read_text())
TEXT_FILES = (
    "index.html",
    "captions.srt",
    "captions.vtt",
    "transcript.txt",
    "capture-events.json",
    "kokoro-input-pins.json",
    "provenance-manifest.json",
)


def statuses(results):
    return {r["check"]: r["status"] for r in results}


def failed(results):
    return sorted(r["check"] for r in results if r["status"] == "FAIL")


def mutated(change):
    data = copy.deepcopy(MANIFEST)
    change(data)
    return m.check_data(data, D)


class ManifestTests(unittest.TestCase):
    def test_nominal_manifest_has_no_failure(self):
        results = m.check_data(MANIFEST, D)
        self.assertEqual(failed(results), [])
        self.assertEqual(len(MANIFEST["scenes"]), 3)

    def test_open_checks_are_reported_unverified_not_passed(self):
        results = m.check_data(MANIFEST, D)
        open_checks = [r for r in results if r["check"] == "open_check"]
        self.assertEqual(len(open_checks), len(MANIFEST["film"]["open_checks"]))
        self.assertTrue(all(r["status"] == "UNVERIFIED" for r in open_checks))
        self.assertEqual(m.exit_code(results), 2)

    def test_unknown_field_rejected(self):
        self.assertIn(
            "schema", failed(mutated(lambda d: d["scenes"][0].update(mood="calme")))
        )

    def test_narration_text_must_match_transcript(self):
        def change(d):
            d["scenes"][0]["narration"]["text"] = "Un autre nom est saisi."

        self.assertIn("texts", failed(mutated(change)))

    def test_narration_start_must_match_composition(self):
        def change(d):
            d["scenes"][1]["narration"]["start_s"] = 5.0

        self.assertIn("composition", failed(mutated(change)))

    def test_caption_timing_must_match_subtitles(self):
        def change(d):
            d["scenes"][2]["caption"]["end_s"] = 13.0

        self.assertIn("captions", failed(mutated(change)))

    def test_result_shown_before_its_announcement_rejected(self):
        # Défaut de l'ancien film : confirmation à 8,43 s pour un sous-titre qui commence à 10 s.
        events = json.loads((D / "capture-events.json").read_text())
        for event in events["events"]:
            if event["name"] in ("send_clicked", "confirmation_visible"):
                event["script_s"] = 8.43
        self.assertIn("gestures", failed(m.check_data(MANIFEST, D, events=events)))

    def test_observed_result_must_match_expected(self):
        def change(d):
            d["scenes"][0]["result"]["expected"] = "Autre nom"

        self.assertIn("results", failed(mutated(change)))

    def test_unpinned_media_rejected(self):
        def change(d):
            d["scenes"][0]["narration"]["audio_ref"] = "voice1.m4a"

        self.assertIn("pinned_media", failed(mutated(change)))

    def test_unverified_scene_blocks_reviewed_film(self):
        def change(d):
            d["scenes"][1]["evidence_status"] = "unverified"

        self.assertIn("statuses", failed(mutated(change)))

    def test_approval_must_name_the_exact_film(self):
        def change(d):
            d["film"]["output_sha256"] = "0" * 64

        self.assertIn("approval", failed(mutated(change)))

    def test_overlapping_narrations_rejected(self):
        def change(d):
            d["scenes"][1]["narration"]["start_s"] = 4.0

        self.assertIn("timeline", failed(mutated(change)))

    def test_changed_source_rejected(self):
        def change(d):
            d["source"]["sha256"] = "0" * 64

        self.assertIn("source", failed(mutated(change)))

    def test_missing_local_media_is_unverified_not_passed(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "pilot"
            root.mkdir()
            (Path(t) / "form-pilot").mkdir()
            for name in TEXT_FILES:
                shutil.copyfile(D / name, root / name)
            shutil.copyfile(
                D.parent / "form-pilot/form.html", Path(t) / "form-pilot/form.html"
            )
            approval = Path(MANIFEST["film"]["approval"]["ref"]).name
            shutil.copyfile(D.parent / approval, Path(t) / approval)
            results = m.check_data(MANIFEST, root)
            self.assertEqual(failed(results), [])
            self.assertEqual(statuses(results)["measured_audio"], "UNVERIFIED")
            self.assertEqual(statuses(results)["output_film"], "UNVERIFIED")

    def test_untimed_scene_is_unverified_not_passed(self):
        def change(d):
            d["scenes"][0]["gesture_events"] = []
            d["scenes"][0]["result"]["event"] = None

        results = mutated(change)
        self.assertEqual(failed(results), ["approval"])
        self.assertEqual(statuses(results)["gestures"], "UNVERIFIED")

    def test_release_status_requires_explicit_wording(self):
        def change(d):
            d["film"]["approval"]["status"] = "APPROVED_FOR_RELEASE"

        self.assertIn("approval", failed(mutated(change)))

    def test_archived_v5_keeps_its_missing_journal_unverified(self):
        # Film V5 : source publique sans empreinte, capture ralentie, journal dans un autre format,
        # et approbation jamais rattachée aux entrées du film (aucune empreinte d'entrées).
        path = (
            D.parents[1] / "ff10-web-workflow-entrypoint/local/provenance-manifest.json"
        )
        fiche = json.loads(path.read_text())
        self.assertEqual(fiche["film"]["approval"]["status"], "REVOKED")
        results = m.check_data(fiche, path.parent)
        self.assertEqual(failed(results), [])
        got = statuses(results)
        for check in ("source", "gestures", "results", "statuses", "approval"):
            self.assertEqual(got[check], "UNVERIFIED", check)
        for check in (
            "schema",
            "texts",
            "captions",
            "composition",
            "timeline",
        ):
            self.assertEqual(got[check], "PASS", check)

    def test_draft_film_not_yet_rendered_is_unverified_not_failed(self):
        def change(d):
            d["film"]["approval"] = {"status": "DRAFT", "ref": None}
            d["film"]["output_sha256"] = None

        results = mutated(change)
        self.assertEqual(failed(results), [])
        self.assertEqual(statuses(results)["output_film"], "UNVERIFIED")

    def test_reviewed_film_needs_an_output_fingerprint(self):
        def change(d):
            d["film"]["output_sha256"] = None

        self.assertIn("approval", failed(mutated(change)))


def copied_film(tmp):
    """Copie temporaire des fichiers texte du film, avec sa page source et son approbation."""
    root = Path(tmp) / "pilot"
    root.mkdir()
    (Path(tmp) / "form-pilot").mkdir()
    for name in TEXT_FILES:
        shutil.copyfile(D / name, root / name)
    shutil.copyfile(
        D.parent / "form-pilot/form.html", Path(tmp) / "form-pilot/form.html"
    )
    approval = Path(MANIFEST["film"]["approval"]["ref"]).name
    shutil.copyfile(D.parent / approval, Path(tmp) / approval)
    return root


class ApprovalTests(unittest.TestCase):
    """Issue 15, constat 4 : une fiche ne peut pas fabriquer sa propre approbation."""

    def test_fiche_cannot_be_its_own_approval_document(self):
        def change(d):
            d["film"]["approval"]["ref"] = "provenance-manifest.json"

        self.assertIn("approval", failed(mutated(change)))

    def test_copy_of_the_fiche_cannot_be_the_approval_document(self):
        with tempfile.TemporaryDirectory() as t:
            root = copied_film(t)
            shutil.copyfile(root / "provenance-manifest.json", root / "approbation.md")
            data = copy.deepcopy(MANIFEST)
            data["film"]["approval"]["ref"] = "approbation.md"
            self.assertIn("approval", failed(m.check_data(data, root)))

    def test_file_cited_by_the_fiche_cannot_be_the_approval_document(self):
        with tempfile.TemporaryDirectory() as t:
            root = copied_film(t)
            fingerprint = MANIFEST["film"]["output_sha256"]
            with (root / "transcript.txt").open("a") as handle:
                handle.write(fingerprint + "\n")
            data = copy.deepcopy(MANIFEST)
            data["film"]["approval"]["ref"] = "transcript.txt"
            results = m.check_data(data, root)
            detail = [r["detail"] for r in results if r["check"] == "approval"][0]
            self.assertIn("approval", failed(results))
            self.assertIn("cité ou figé par la fiche", detail)

    def test_release_status_is_refused_even_with_the_word_in_the_document(self):
        with tempfile.TemporaryDirectory() as t:
            root = copied_film(t)
            approval = Path(t) / Path(MANIFEST["film"]["approval"]["ref"]).name
            with approval.open("a") as handle:
                handle.write("\nCe film est APPROVED_FOR_RELEASE.\n")
            data = copy.deepcopy(MANIFEST)
            data["film"]["approval"]["status"] = "APPROVED_FOR_RELEASE"
            self.assertIn("approval", failed(m.check_data(data, root)))

    def test_reviewed_film_with_its_real_approval_document_still_passes(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertNotIn("approval", failed(m.check_data(MANIFEST, copied_film(t))))


if __name__ == "__main__":
    unittest.main()
