"""Une panne de voix se relance sans ménage, et une phrase se corrige sans refaire les autres.

Joué sur les trois voix avec de faux moteurs : le dépôt des clips leur est commun.

PDG-LARGE-FILE-JUSTIFICATION: un seul contrat, rejoué à l'identique sur trois voix avec le même décor.
"""

import contextlib
import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
base = importlib.import_module("test_synthesize_libra")
kokoro = importlib.import_module("synthesize_kokoro")
libra = importlib.import_module("synthesize_libra")
qwen = importlib.import_module("synthesize_qwen")
narration_paths = importlib.import_module("narration_paths")
REPORT = "narration-synthesis.json"
VOICES = ("kokoro", "libra", "qwen")


class Voice:
    """Faux moteur : note les textes dits, tombe en panne à la demande."""

    def __init__(self, fail_on=None):
        self.said, self.fail_on = [], fail_on

    def write(self, target, text, voice=None):
        if text == self.fail_on:
            raise RuntimeError("panne du moteur")
        self.said.append(text)
        # La hauteur dépend du texte : deux phrases donnent deux sons différents.
        base.tone(target, f"sine=frequency={200 + len(text)}:duration=1", "6")
        return 1.0


class Case(unittest.TestCase):
    @contextlib.contextmanager
    def film(self, name):
        with self.subTest(voix=name), tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "film").mkdir()
            model, expected = base.fake_model(root / "modele")
            voice = root / "voix" / "moi"
            voice.mkdir(parents=True)
            (voice / "reference.wav").write_bytes(b"voix")
            (voice / "reference.txt").write_text("Bonjour.")
            film = base.film(root / "film")

            def run(engine, **options):
                if name == "kokoro":
                    return kokoro.synthesize(film, load=lambda: engine.write, **options)
                options.update(load=lambda model: engine, expected=expected)
                if name == "libra":
                    return libra.synthesize(film, model, "nina", **options)
                return qwen.synthesize(
                    film, model, "moi", voices=root / "voix", **options
                )

            yield film, run

    @staticmethod
    def rewrite(film, rank, text):
        path = film / "provenance-manifest.json"
        fiche = json.loads(path.read_text())
        fiche["scenes"][rank]["narration"]["text"] = text
        path.write_text(json.dumps(fiche, ensure_ascii=False))

    @staticmethod
    def files(film):
        return {
            p.relative_to(film).as_posix(): p.read_bytes()
            for p in film.rglob("*")
            if p.is_file()
        }


class FailureTests(Case):
    def test_a_failure_on_the_second_sentence_leaves_nothing_behind(self):
        for name in VOICES:
            with self.film(name) as (film, run):
                before = self.files(film)
                with self.assertRaisesRegex(RuntimeError, "panne"):
                    run(Voice(fail_on=base.SENTENCES[1]))
                self.assertEqual(self.files(film), before)
                report = run(Voice())
                self.assertEqual(len(report["clips"]), 2)


class CorrectionTests(Case):
    def test_only_the_changed_sentence_is_said_again(self):
        for name in VOICES:
            with self.film(name) as (film, run):
                run(Voice())
                kept, old = ((film / f"voice{n}.wav").read_bytes() for n in (1, 2))
                old_report = (film / REPORT).read_bytes()
                self.rewrite(film, 1, "L'option écran est cochée.")
                engine = Voice()
                report = run(engine, redo=True)
                self.assertEqual(engine.said, ["L'option écran est cochée."])
                self.assertEqual((film / "voice1.wav").read_bytes(), kept)
                self.assertNotEqual((film / "voice2.wav").read_bytes(), old)
                self.assertEqual(json.loads((film / REPORT).read_text()), report)
                fiche = json.loads((film / "provenance-manifest.json").read_text())
                self.assertEqual(narration_paths.compare(film, fiche), ([], []))
                # L'ancien son et son rapport sont mis de côté, jamais effacés.
                (aside,) = (film / "local" / "voix-remplacees").iterdir()
                self.assertEqual((aside / "voice2.wav").read_bytes(), old)
                self.assertEqual((aside / REPORT).read_bytes(), old_report)
                self.assertFalse((aside / "voice1.wav").exists())

    def test_changed_pronunciation_and_removed_clip_are_redone(self):
        for name in VOICES:
            with self.film(name) as (film, run):
                run(Voice())
                (film / "voice1.wav").unlink()
                (film / "prononciation.json").write_text('{"cochée": "co-chée"}')
                engine = Voice()
                run(engine, redo=True)
                self.assertEqual(
                    engine.said,
                    [base.SENTENCES[0], "L'option vidéoprojecteur est co-chée."],
                )

    def test_a_failed_correction_keeps_every_file(self):
        for name in VOICES:
            with self.film(name) as (film, run):
                run(Voice())
                self.rewrite(film, 1, "Autre phrase.")
                before = self.files(film)
                with self.assertRaisesRegex(RuntimeError, "panne"):
                    run(Voice(fail_on="Autre phrase."), redo=True)
                self.assertEqual(self.files(film), before)

    def test_an_interrupted_deposit_puts_the_old_sounds_back(self):
        with self.film("kokoro") as (film, run):
            run(Voice())
            self.rewrite(film, 0, "Première autre.")
            self.rewrite(film, 1, "Seconde autre.")
            before = self.files(film)
            real = narration_paths.os.replace

            def replace(source, target):
                if Path(target) == film / "voice2.wav" and ".voix-" in str(source):
                    raise OSError("disque retiré")
                return real(source, target)

            with (
                mock.patch.object(narration_paths.os, "replace", side_effect=replace),
                self.assertRaisesRegex(OSError, "disque"),
            ):
                run(Voice(), redo=True)
            after = self.files(film)
            self.assertEqual({k: after[k] for k in before}, before)
            run(Voice(), redo=True)

    def test_an_interrupted_deposit_removes_the_new_sound(self):
        with tempfile.TemporaryDirectory() as tmp:
            film, staged = Path(tmp) / "film", Path(tmp) / "neufs"
            film.mkdir()
            staged.mkdir()
            # Le second fichier manque : le premier, déjà posé, ne doit pas rester seul.
            (staged / "voice3.wav").write_bytes(b"neuf")
            with self.assertRaises(FileNotFoundError):
                narration_paths.replace_files(film, staged, ["voice3.wav", REPORT])
            self.assertFalse((film / "voice3.wav").exists())

    def test_refusals_say_nothing_and_change_nothing(self):
        def rendered(film):
            path = film / "provenance-manifest.json"
            fiche = json.loads(path.read_text())
            fiche["film"] = {"output_sha256": "a" * 64}
            path.write_text(json.dumps(fiche, ensure_ascii=False))

        def reviewed(film):
            path = film / "provenance-manifest.json"
            fiche = json.loads(path.read_text())
            fiche["film"] = {"approval": {"status": "REVIEWED"}}
            path.write_text(json.dumps(fiche, ensure_ascii=False))

        def other_voice(film):
            path = film / REPORT
            path.write_text(json.dumps({**json.loads(path.read_text()), "voice": "x"}))

        cases = {
            "rien_a_corriger": lambda film: None,
            "film_deja_rendu": rendered,
            "film_deja_approuve": reviewed,
            "rapport_absent": lambda film: (film / REPORT).unlink(),
            "autre_voix_ou_reglage:voice": other_voice,
        }
        for reason, change in cases.items():
            for name in VOICES:
                with self.film(name) as (film, run):
                    run(Voice())
                    if reason != "rien_a_corriger":
                        self.rewrite(film, 1, "Autre phrase.")
                    change(film)
                    before, engine = self.files(film), Voice()
                    with self.assertRaisesRegex(ValueError, reason):
                        run(engine, redo=True)
                    self.assertEqual(engine.said, [])
                    self.assertEqual(self.files(film), before)

    def test_a_sound_replaced_by_hand_is_kept(self):
        with self.film("kokoro") as (film, run):
            run(Voice())
            (film / "voice1.wav").write_bytes(b"prise humaine")
            self.rewrite(film, 1, "Autre phrase.")
            engine = Voice()
            run(engine, redo=True)
            self.assertEqual(engine.said, ["Autre phrase."])
            self.assertEqual((film / "voice1.wav").read_bytes(), b"prise humaine")

    def test_an_unknown_sound_at_the_name_of_a_new_sentence_is_refused(self):
        with self.film("kokoro") as (film, run):
            run(Voice())
            report = json.loads((film / REPORT).read_text())
            report["clips"].pop()
            (film / REPORT).write_text(json.dumps(report))
            before = self.files(film)
            with self.assertRaisesRegex(ValueError, "clip_deja_present:voice2.wav"):
                run(Voice(), redo=True)
            self.assertEqual(self.files(film), before)

    def test_a_sentence_added_later_joins_the_report(self):
        with self.film("kokoro") as (film, run):
            run(Voice())
            path = film / "provenance-manifest.json"
            fiche = json.loads(path.read_text())
            added = {"text": "Troisième.", "audio_ref": "voice3.wav"}
            fiche["scenes"].append({"narration": added})
            path.write_text(json.dumps(fiche, ensure_ascii=False))
            engine = Voice()
            report = run(engine, redo=True)
            self.assertEqual(engine.said, ["Troisième."])
            self.assertEqual(
                [c["audio_ref"] for c in report["clips"]],
                ["voice1.wav", "voice2.wav", "voice3.wav"],
            )


class NameTests(Case):
    def refused(self, refs, reason):
        for name in VOICES:
            with self.film(name) as (film, run):
                base.film(film, refs=refs)
                with self.assertRaisesRegex(ValueError, reason):
                    run(Voice())

    def test_same_name_but_for_its_case_is_refused(self):
        # Sur un Mac, « Clip.wav » et « clip.wav » sont le même fichier.
        self.refused(("Clip.wav", "clip.wav"), "clip_cite_deux_fois")

    def test_clip_that_is_not_a_wav_is_refused(self):
        self.refused(("voice1.mp3", "voice2.wav"), "un_clip_doit_etre_un_wav")

    def test_film_without_a_sentence_is_refused(self):
        self.refused((), "aucune_phrase")


class CommandTests(Case):
    def test_the_command_line_offers_the_correction(self):
        for module, extra in ((kokoro, []), (libra, []), (qwen, ["--voice", "moi"])):
            with self.subTest(module=module.__name__):
                made = {"voice": "v", "clips": []}
                with (
                    mock.patch.object(module, "synthesize", return_value=made) as run,
                    mock.patch.object(
                        sys, "argv", ["x", "/film", "--corriger", *extra]
                    ),
                    contextlib.redirect_stdout(None),
                ):
                    self.assertEqual(module.main(), 0)
                self.assertTrue(run.call_args.kwargs["redo"])


if __name__ == "__main__":
    unittest.main()
