"""Contrôle du dépôt des clips Kokoro et de la reprise après un échec en milieu de film."""

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from synthesize_kokoro import REPORT, synthesize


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
            patch("synthesize_kokoro.os.link", side_effect=concurrent_link),
            self.assertRaises(FileExistsError),
        ):
            synthesize(self.film, load=lambda: self.write)

        self.assertEqual(other.read_bytes(), b"autre essai")
        self.assertEqual(set(self.film.iterdir()), {self.fiche, other})
        with self.assertRaisesRegex(ValueError, "clip_deja_present:voice2.wav"):
            synthesize(self.film, load=lambda: self.write)


if __name__ == "__main__":
    unittest.main()
