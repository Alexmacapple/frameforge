"""Contrôle du dépôt des clips Kokoro et de la reprise après un échec en milieu de film."""

import contextlib
import hashlib
import io
import json
import os
import tempfile
import unicodedata
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from narration_paths import LEXICON, REPORT, compare, spoken
from synthesize_kokoro import load_engine, main, synthesize


class KokoroPublication(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.film = Path(directory.name)
        self.fiche = self.film / "provenance-manifest.json"
        self.fiche.write_text(
            json.dumps(
                {
                    "scenes": [
                        {"narration": {"text": "Première.", "audio_ref": "voice1.wav"}},
                        {"narration": {"text": "Seconde.", "audio_ref": "voice2.wav"}},
                    ],
                }
            )
        )

    @staticmethod
    def write(path, text):
        path.write_bytes(text.encode())
        return 2.0

    def test_second_phrase_failure_leaves_the_film_available_for_retry(self):
        def fail_second(path, text):
            if path.name == "voice2.wav":
                return 0
            return self.write(path, text)

        with self.assertRaisesRegex(ValueError, "aucun_son:voice2.wav"):
            synthesize(self.film, load=lambda: fail_second)
        self.assertEqual(list(self.film.iterdir()), [self.fiche])

        report = synthesize(self.film, load=lambda: self.write)
        self.assertEqual(json.loads((self.film / REPORT).read_text()), report)
        for clip in report["clips"]:
            media = self.film / clip["audio_ref"]
            self.assertEqual(media.read_text(), clip["text"])
            self.assertEqual(
                hashlib.sha256(media.read_bytes()).hexdigest(), clip["sha256"]
            )

    def test_existing_clip_is_preserved_when_it_appears_during_publication(self):
        other = self.film / "voice2.wav"
        real_link = os.link

        def concurrent_link(source, target):
            if target == other:
                other.write_bytes(b"autre essai")
            return real_link(source, target)

        with (
            patch("narration_paths.os.link", side_effect=concurrent_link),
            self.assertRaises(FileExistsError),
        ):
            synthesize(self.film, load=lambda: self.write)

        self.assertEqual(other.read_bytes(), b"autre essai")
        self.assertEqual(set(self.film.iterdir()), {self.fiche, other})
        with self.assertRaisesRegex(ValueError, "clip_deja_present:voice2.wav"):
            synthesize(self.film, load=lambda: self.write)

    def lexicon(self, words):
        (self.film / LEXICON).write_text(json.dumps(words))

    def test_lexicon_changes_the_voice_and_never_the_written_text(self):
        self.lexicon({"première": "preumière"})
        before = self.fiche.read_bytes()
        report = synthesize(self.film, load=lambda: self.write)
        self.assertEqual((self.film / "voice1.wav").read_text(), "preumière.")
        self.assertEqual(report["clips"][0]["text"], "Première.")
        self.assertEqual(report["clips"][0]["spoken"], "preumière.")
        self.assertNotIn("spoken", report["clips"][1])
        self.assertEqual(self.fiche.read_bytes(), before)

    def test_lexicon_finds_a_word_whatever_its_accent_encoding(self):
        decomposed = unicodedata.normalize("NFD", "première")
        self.lexicon({decomposed: "preumière"})
        self.assertEqual(spoken(self.film, "Première."), "preumière.")
        self.lexicon({"première": "preumière"})
        self.assertEqual(spoken(self.film, f"{decomposed}."), "preumière.")
        # Sans mot du lexique, le texte écrit est rendu tel quel, à l'octet près.
        other = unicodedata.normalize("NFD", "été")
        self.assertEqual(spoken(self.film, other), other)
        self.lexicon({"i": "y"})
        self.assertEqual(spoken(self.film, "İ"), "İ")

    def test_lexicon_finds_a_word_whatever_its_apostrophe(self):
        for written, listed in (("L’API", "l'API"), ("L'API", "l’API")):
            with self.subTest(written=written):
                self.lexicon({listed: "la pé i"})
                self.assertEqual(
                    spoken(self.film, f"Ouvrez {written}."), "Ouvrez la pé i."
                )
        # Sans mot du lexique, l'apostrophe écrite reste telle quelle.
        self.assertEqual(spoken(self.film, "L’écran."), "L’écran.")

    def test_unusable_lexicon_is_refused_before_loading_the_voice(self):
        for content in (
            "[]",
            '{"DSFR ": "d"}',
            '{"DSFR": ""}',
            '{"": "vide"}',
            '{"DSFR": 3}',
            "{",
        ):
            with self.subTest(content=content):
                (self.film / LEXICON).write_text(content)
                with self.assertRaisesRegex(ValueError, "lexique_illisible"):
                    synthesize(self.film, load=lambda: self.fail("voix chargée"))

    def test_any_rerun_is_refused_whatever_has_changed(self):
        synthesize(self.film, load=lambda: self.write)
        clips = {p.name: p.read_bytes() for p in self.film.glob("*.wav")}
        fiche = self.fiche.read_text()
        changes = {
            "texte": lambda: self.fiche.write_text(fiche.replace("Seconde", "Autre")),
            "lexique": lambda: self.lexicon({"seconde": "ségonde"}),
            "voix": lambda: patch("synthesize_kokoro.VOICE", "autre").start(),
            "débit": lambda: patch("synthesize_kokoro.SPEED", 1.0).start(),
        }
        self.addCleanup(patch.stopall)
        for name, change in changes.items():
            with self.subTest(name):
                change()
                # Refus franc : ni succès annoncé, ni ancien clip rendu comme neuf.
                with self.assertRaisesRegex(ValueError, "rapport_deja_present"):
                    synthesize(self.film, load=lambda: self.write)
                self.assertEqual(
                    {p.name: p.read_bytes() for p in self.film.glob("*.wav")}, clips
                )

    def test_engine_without_a_sound_is_refused(self):
        written = []
        modules = {
            "numpy": SimpleNamespace(
                asarray=lambda audio, dtype: audio,
                concatenate=lambda parts: sum(parts, []),
                float32=None,
            ),
            "soundfile": SimpleNamespace(write=lambda *a, **_: written.append(a)),
            "torch": SimpleNamespace(manual_seed=lambda seed: None),
        }
        for parts, sound in (([], False), ([[]], False), ([[], [0.1] * 24], True)):
            pipeline = [(None, None, part) for part in parts]
            modules["kokoro"] = SimpleNamespace(
                KPipeline=lambda said=pipeline, **_: lambda *a, **k: said
            )
            with self.subTest(parts=len(parts)), patch.dict("sys.modules", modules):
                write = load_engine()
                if sound:
                    self.assertEqual(write(Path("voice1.wav"), "Un."), 0.001)
                else:
                    with self.assertRaisesRegex(ValueError, "aucun_son:voice1.wav"):
                        write(Path("voice1.wav"), "Un.")
        self.assertEqual(len(written), 1)

    def test_command_reports_a_failed_synthesis(self):
        with (
            patch("sys.argv", ["synthesize_kokoro.py", str(self.film)]),
            patch("synthesize_kokoro.synthesize", side_effect=ValueError("aucun_son")),
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            self.assertEqual(main(), 1)
        self.assertEqual(json.loads(output.getvalue())["status"], "FAIL")


class StaleNarration(unittest.TestCase):
    """Le rapport de synthèse doit décrire la fiche, le lexique et les clips actuels."""

    def setUp(self):
        KokoroPublication.setUp(self)
        synthesize(self.film, load=lambda: lambda path, text: path.write_text(text))

    def check(self):
        return compare(self.film, json.loads(self.fiche.read_text()))

    def test_unchanged_narration_is_accepted(self):
        self.assertEqual(self.check(), ([], []))

    def test_changed_text_lexicon_or_clip_is_named(self):
        fiche = self.fiche.read_text()
        self.fiche.write_text(fiche.replace("Seconde", "Autre"))
        self.assertEqual(self.check()[0], ["voice2.wav : texte changé depuis la voix"])
        self.fiche.write_text(fiche)
        (self.film / LEXICON).write_text('{"seconde": "ségonde"}')
        self.assertEqual(
            self.check()[0], ["voice2.wav : prononciation changée depuis la voix"]
        )
        (self.film / LEXICON).unlink()
        (self.film / "voice1.wav").write_text("autre son")
        self.assertEqual(self.check()[0], ["voice1.wav : clip remplacé depuis la voix"])

    def test_missing_report_or_clip_is_unverified(self):
        kept = (self.film / "voice1.wav").read_bytes()
        (self.film / "voice1.wav").unlink()
        self.assertEqual(self.check(), ([], ["voice1.wav : clip absent en local"]))
        (self.film / "voice1.wav").write_bytes(kept)
        report = json.loads((self.film / REPORT).read_text())
        report["clips"].pop()
        (self.film / REPORT).write_text(json.dumps(report))
        self.assertEqual(self.check(), ([], ["voice2.wav : absent du rapport de voix"]))
        (self.film / REPORT).unlink()
        self.assertEqual(self.check(), ([], ["rapport de voix absent"]))


if __name__ == "__main__":
    unittest.main()
