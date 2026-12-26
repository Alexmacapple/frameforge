"""Outils de fabrication d'un film neuf (ticket 56, manques 1, 2 et 4 relevés sur le film 47).

- place_cues.py : pose les repères de la fiche depuis les durées mesurées des clips.
- witness_reference.py : écrit la référence de sortie depuis le brouillon témoin.
- check_manifest.py : un fichier d'empreintes absent donne un FAIL, pas une trace.

Le film des fenêtres modales sert de témoin : ses repères et sa référence ont été posés à la main
le 25 novembre 2026 ; les outils doivent redonner exactement les mêmes valeurs.
"""

import importlib
import json
import resource
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
check = importlib.import_module("check_manifest")
FILM = CHAIN.parent / "ff47-film-fenetres-modales"
FICHE = json.loads((FILM / "provenance-manifest.json").read_text())
CLIPS = [s["narration"]["audio_ref"] for s in FICHE["scenes"]]
DRAFT = FILM / "media/fenetres-modales-draft.mp4"
HAS_CLIPS = all((FILM / c).is_file() for c in CLIPS)


def almost_full_disk():
    """Tout fichier écrit s'arrête à 64 octets : l'écriture commence, puis échoue."""
    resource.setrlimit(resource.RLIMIT_FSIZE, (64, 64))


def run(tool, *args, **options):
    return subprocess.run(
        [sys.executable, "-B", str(CHAIN / tool), *map(str, args)],
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
        **options,
    )


def draft_copy(root, keep_timings=False):
    """Copie de la fiche du film 47 remise en brouillon, repères effacés, avec ses clips."""
    fiche = json.loads(json.dumps(FICHE))
    fiche["film"]["output_sha256"] = None
    fiche["film"]["inputs_sha256"] = None
    fiche["film"]["approval"] = {"status": "DRAFT", "ref": None}
    if not keep_timings:
        fiche["film"]["duration_s"] = 1
        for s in fiche["scenes"]:
            s["narration"]["start_s"] = s["narration"]["duration_s"] = 0
            s["caption"]["start_s"] = s["caption"]["end_s"] = 0
    (root / "provenance-manifest.json").write_text(
        json.dumps(fiche, indent=2, ensure_ascii=False) + "\n"
    )
    for clip in CLIPS:
        if (FILM / clip).is_file():
            shutil.copyfile(FILM / clip, root / clip)
    return root / "provenance-manifest.json"


@unittest.skipUnless(HAS_CLIPS, "clips de voix du film 47 absents en local")
class PlaceCuesTests(unittest.TestCase):
    def test_redonne_les_reperes_poses_a_la_main(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            out = run(
                "place_cues.py",
                path,
                "--gap",
                "1.2",
                "--first",
                "1.8",
                "--tail",
                "2.5",
                "--pad",
                "0.3",
            )
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            got = json.loads(path.read_text())
            self.assertEqual(got["film"]["duration_s"], FICHE["film"]["duration_s"])
            for mine, ref in zip(got["scenes"], FICHE["scenes"]):
                self.assertEqual(mine["narration"], ref["narration"], ref["scene_id"])
                self.assertEqual(mine["caption"], ref["caption"], ref["scene_id"])

    def test_le_titre_a_le_temps_d_etre_lu(self):
        # Issue 106 : titre court, titre long, puis fiche sans titre (version 1).
        for title, start in (("Au clavier", 2.6), ("a" * 34, 2.6), ("a" * 66, 4.5), (None, 1.8)):
            with self.subTest(title=title), tempfile.TemporaryDirectory() as t:
                path = draft_copy(Path(t))
                fiche = json.loads(path.read_text())
                fiche["film"].pop("title")
                if title:
                    fiche["film"]["title"] = title
                path.write_text(json.dumps(fiche))
                out = run("place_cues.py", path)
                self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
                first = json.loads(path.read_text())["scenes"][0]
                self.assertEqual(first["narration"]["start_s"], start)
                self.assertEqual(first["caption"]["start_s"], start)

    def test_refuse_un_premier_repere_sur_le_titre_en_version_4(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            fiche = json.loads(path.read_text())
            fiche["manifest_version"] = 4
            path.write_text(json.dumps(fiche))
            before = path.read_bytes()
            out = run("place_cues.py", path, "--first", "1")
            self.assertEqual(out.returncode, 2, out.stdout)
            self.assertIn("titre d'ouverture", out.stdout)
            self.assertEqual(path.read_bytes(), before)

    def test_ne_touche_que_les_reperes(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            before = json.loads(path.read_text())
            self.assertEqual(run("place_cues.py", path).returncode, 0)
            after = json.loads(path.read_text())
            for s in before["scenes"] + after["scenes"]:
                del s["narration"], s["caption"]
            del before["film"]["duration_s"], after["film"]["duration_s"]
            self.assertEqual(before, after)

    def test_refuse_la_fiche_d_un_film_deja_rendu(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            path = draft_copy(root, keep_timings=True)
            fiche = json.loads(path.read_text())
            fiche["film"]["output_sha256"] = FICHE["film"]["output_sha256"]
            path.write_text(json.dumps(fiche))
            before = path.read_bytes()
            out = run("place_cues.py", path)
            self.assertNotEqual(out.returncode, 0)
            self.assertEqual(path.read_bytes(), before)

    def test_refuse_un_clip_absent_sans_rien_ecrire(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            path = draft_copy(root)
            (root / CLIPS[3]).unlink()
            before = path.read_bytes()
            out = run("place_cues.py", path)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("clip absent", out.stdout)
            self.assertIn(CLIPS[3], out.stdout)
            self.assertEqual(path.read_bytes(), before)

    def test_refuse_un_clip_illisible_sans_rien_ecrire(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            path = draft_copy(root)
            (root / CLIPS[3]).write_text("pas un son")
            before = path.read_bytes()
            out = run("place_cues.py", path)
            self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
            self.assertIn("clip illisible", out.stdout)
            self.assertEqual(path.read_bytes(), before)

    def test_refuse_une_duree_negative(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            before = path.read_bytes()
            out = run("place_cues.py", path, "--gap", "-1")
            self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
            self.assertEqual(path.read_bytes(), before)

    def test_un_sous_titre_ne_deborde_pas_sur_la_phrase_suivante(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            before = path.read_bytes()
            out = run("place_cues.py", path, "--gap", "0.2", "--pad", "1")
            self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
            self.assertIn("--pad", out.stdout)
            self.assertEqual(path.read_bytes(), before)
            # Sans --pad, un petit écart raccourcit le sous-titre au lieu d'être refusé.
            out = run("place_cues.py", path, "--gap", "0.1")
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            scenes = json.loads(path.read_text())["scenes"]
            for scene, following in zip(scenes, scenes[1:]):
                self.assertLessEqual(
                    scene["caption"]["end_s"], following["caption"]["start_s"]
                )

    def test_une_ecriture_interrompue_garde_la_fiche(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            before, files = path.read_bytes(), sorted(Path(t).iterdir())
            out = run("place_cues.py", path, preexec_fn=almost_full_disk)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(sorted(Path(t).iterdir()), files)
            self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
            self.assertEqual(json.loads(out.stdout)["status"], "BLOCKED")

    def test_refuse_un_premier_repere_sur_le_titre(self):
        with tempfile.TemporaryDirectory() as t:
            path = draft_copy(Path(t))
            before = path.read_bytes()
            out = run("place_cues.py", path, "--first", "1.0")
            self.assertNotEqual(out.returncode, 0)
            self.assertEqual(path.read_bytes(), before)


@unittest.skipUnless(DRAFT.is_file(), "brouillon témoin du film 47 absent en local")
class WitnessReferenceTests(unittest.TestCase):
    def test_redonne_la_reference_ecrite_a_la_main(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            draft_copy(root, keep_timings=True)
            out = run("witness_reference.py", root, "--from", DRAFT)
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            self.assertEqual(
                json.loads((root / "output-reference.json").read_text()),
                json.loads((FILM / "output-reference.json").read_text()),
            )

    def test_refuse_un_film_deja_rendu(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            shutil.copyfile(
                FILM / "provenance-manifest.json", root / "provenance-manifest.json"
            )
            out = run("witness_reference.py", root, "--from", DRAFT)
            self.assertNotEqual(out.returncode, 0)
            self.assertFalse((root / "output-reference.json").exists())

    def test_refuse_un_temoin_de_duree_differente(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            path = draft_copy(root, keep_timings=True)
            fiche = json.loads(path.read_text())
            fiche["film"]["duration_s"] = 60
            path.write_text(json.dumps(fiche))
            out = run("witness_reference.py", root, "--from", DRAFT)
            self.assertNotEqual(out.returncode, 0)
            self.assertFalse((root / "output-reference.json").exists())


class GenerationTests(unittest.TestCase):
    def test_une_ecriture_interrompue_garde_les_fichiers_generes(self):
        film = FICHE["film"]
        names = [film["composition_ref"], film["transcript_ref"], *film["caption_refs"]]
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            path = draft_copy(root)
            old = b"ancien contenu\n" * 20
            for name in names:
                (root / name).write_bytes(old)
            files = sorted(root.iterdir())
            out = run("build_from_fiche.py", path, preexec_fn=almost_full_disk)
            self.assertEqual([(root / name).read_bytes() for name in names], [old] * 4)
            self.assertEqual(sorted(root.iterdir()), files)
            self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
            self.assertEqual(json.loads(out.stdout)["status"], "BLOCKED")
            # La place revenue, la même commande génère tout.
            self.assertEqual(run("build_from_fiche.py", path).returncode, 0)
            self.assertEqual(run("build_from_fiche.py", "--check", path).returncode, 0)


class MissingPinsTests(unittest.TestCase):
    def test_fichier_d_empreintes_absent_donne_un_fail(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            for name in (
                "modales.html",
                "transcript.txt",
                "captions.srt",
                "captions.vtt",
                "index.html",
                "capture-events.json",
            ):
                shutil.copyfile(FILM / name, root / name)
            fiche = json.loads(json.dumps(FICHE))
            results = check.check_data(fiche, root)
            states = {r["check"]: r["status"] for r in results}
            self.assertEqual(states["pinned_media"], "FAIL")
            self.assertEqual(check.exit_code(results), 1)


if __name__ == "__main__":
    unittest.main()
