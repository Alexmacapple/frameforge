"""La copie de sauvegarde prend les films approuvés, et eux seuls, sans jamais écraser ni mentir."""

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import copier_approuves


def sha(data):
    return hashlib.sha256(data).hexdigest()


class CopierApprouvesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "films"
        self.dest = Path(tmp.name) / "support"
        self.dest.mkdir()
        self.film("approuve", "REVIEWED")
        # Ces fiches réduites ne passent pas le contrôle complet : il est joué à part.
        review = mock.patch.object(copier_approuves, "failed_checks", return_value=[])
        self.review = review.start()
        self.addCleanup(review.stop)
        self.film("brouillon", "DRAFT")

    def film(self, name, status):
        folder = self.root / name
        (folder / "media").mkdir(parents=True)
        (folder / "voice1.wav").write_bytes(b"voix " + name.encode())
        (folder / "media/film.mp4").write_bytes(b"film " + name.encode())
        fiche = {
            "pins_ref": "input-pins.json",
            "film": {
                "output_ref": "media/film.mp4",
                "output_sha256": sha(b"film " + name.encode()),
                "approval": {"status": status},
            },
        }
        (folder / "provenance-manifest.json").write_text(json.dumps(fiche))
        fiche_sha = sha((folder / "provenance-manifest.json").read_bytes())
        pins = {
            "voice1.wav": sha(b"voix " + name.encode()),
            "provenance-manifest.json": fiche_sha,
        }
        (folder / "input-pins.json").write_text(json.dumps(pins))
        return folder

    def test_copie_le_film_approuve_et_pas_le_brouillon(self):
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("PASS", report["status"], report)
        self.assertEqual(
            b"film approuve", (self.dest / "approuve/media/film.mp4").read_bytes()
        )
        self.assertEqual(
            b"voix approuve", (self.dest / "approuve/voice1.wav").read_bytes()
        )
        self.assertFalse((self.dest / "brouillon").exists())

    def test_relance_sans_rien_recopier(self):
        copier_approuves.copy_approved(self.root, self.dest)
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual(("PASS", 0), (report["status"], report["copied"]))

    def test_source_differente_de_la_fiche_refusee_et_non_copiee(self):
        (self.root / "approuve/media/film.mp4").write_bytes(b"autre film")
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("FAIL", report["status"])
        self.assertIn("source_differente_de_la_fiche", json.dumps(report))
        self.assertFalse((self.dest / "approuve/media/film.mp4").exists())

    def test_source_absente_refusee(self):
        (self.root / "approuve/voice1.wav").unlink()
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("FAIL", report["status"])
        self.assertIn("source_absente", json.dumps(report))

    def test_copie_alteree_retiree(self):
        def altere(_source, target):
            Path(target).write_bytes(b"abime")

        with mock.patch.object(copier_approuves.shutil, "copyfile", altere):
            report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("FAIL", report["status"])
        self.assertEqual({"copie_alteree"}, {p[0] for p in report["problems"]})
        self.assertEqual([], [p for p in self.dest.rglob("*") if p.is_file()])

    def test_copie_existante_differente_jamais_ecrasee(self):
        copier_approuves.copy_approved(self.root, self.dest)
        (self.dest / "approuve/voice1.wav").write_bytes(b"autre")
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("FAIL", report["status"])
        self.assertEqual(b"autre", (self.dest / "approuve/voice1.wav").read_bytes())

    def test_chemin_sortant_du_film_refuse(self):
        pins = self.root / "approuve/input-pins.json"
        pins.write_text(json.dumps({"../../secret.txt": "0" * 64}))
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("FAIL", report["status"])
        self.assertIn("chemin_hors_du_film", json.dumps(report))

    def test_verifier_ne_copie_rien_et_signale_l_absence(self):
        report = copier_approuves.copy_approved(self.root, self.dest, check=True)
        self.assertEqual("FAIL", report["status"])
        self.assertIn("copie_absente", json.dumps(report))
        self.assertEqual([], list(self.dest.iterdir()))

    def test_aucun_film_approuve_n_est_pas_un_succes(self):
        report = copier_approuves.copy_approved(self.root / "brouillon", self.dest)
        self.assertEqual("FAIL", report["status"])

    def test_fiche_sans_film_listee_comme_non_approuvee(self):
        folder = self.root / "ebauche"
        folder.mkdir()
        (folder / "provenance-manifest.json").write_text('{"scenes": []}')
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("PASS", report["status"], report)
        self.assertEqual(["brouillon", "ebauche"], report["not_approved"])

    def test_fiche_illisible_signalee(self):
        (self.root / "brouillon/provenance-manifest.json").write_text("{")
        report = copier_approuves.copy_approved(self.root, self.dest)
        self.assertEqual("FAIL", report["status"])
        self.assertIn("fiche_illisible", json.dumps(report))

    def test_film_dont_la_fiche_echoue_est_copie_et_signale(self):
        self.review.return_value = ["approval", "schema"]
        for check in (False, True):
            with self.subTest(verifier=check):
                report = copier_approuves.copy_approved(self.root, self.dest, check)
                self.assertEqual("FAIL", report["status"])
                self.assertEqual(
                    [["fiche_en_echec", "approuve", "approval, schema"]],
                    report["problems"],
                )
        self.assertTrue((self.dest / "approuve/media/film.mp4").is_file())

    def test_support_absent_refuse(self):
        report = copier_approuves.copy_approved(self.root, self.dest / "debranche")
        self.assertEqual("FAIL", report["status"])
        self.assertEqual("support_absent", report["problems"][0][0])
        self.assertFalse((self.dest / "debranche").exists())


class CommandeTest(unittest.TestCase):
    def test_le_code_de_sortie_suit_le_verdict(self):
        for status, code in (("PASS", 0), ("FAIL", 1)):
            with (
                self.subTest(status=status),
                mock.patch.object(sys, "argv", ["copier", "films", "support"]),
                mock.patch.object(
                    copier_approuves, "copy_approved", return_value={"status": status}
                ),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(code, copier_approuves.main())


class ControleDeFicheTest(unittest.TestCase):
    def test_une_fiche_incomplete_est_en_echec(self):
        with tempfile.TemporaryDirectory() as folder:
            fiche = {"film": {"approval": {"status": "REVIEWED"}}}
            self.assertTrue(copier_approuves.failed_checks(fiche, Path(folder)))

    def test_un_vrai_film_approuve_n_a_pas_d_echec(self):
        folder = Path(__file__).resolve().parent.parent / "ff04-room-booking-film"
        fiche = json.loads((folder / "provenance-manifest.json").read_text())
        self.assertEqual([], copier_approuves.failed_checks(fiche, folder))


if __name__ == "__main__":
    unittest.main()
