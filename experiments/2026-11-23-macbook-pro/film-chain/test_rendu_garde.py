"""L'enveloppe de rendu ne dépose jamais un film refusé ou dont une source a bougé.

HyperFrames est remplacé par une copie locale d'un petit film : tout le reste est le vrai chemin.
"""

import importlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN.parent / "ff10-hyperframes-guarded-integration"))
wrapper = importlib.import_module("guarded_hyperframes_v2")


class DepositTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.made = self.root / "rendu.mp4"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=64x64:d=0.2"]
            + ["-pix_fmt", "yuv420p", str(self.made)],
            check=True,
        )
        self.project = self.root / "film"
        self.project.mkdir()
        for name in ("index.html", "baseline.html", "voice.wav"):
            (self.project / name).write_text(name)
        self.output = self.project / "media" / "film.mp4"

    def render(self, validator=lambda path: True, command=None):
        def fake(snapshot, rendered):
            return command or ["cp", str(self.made), str(rendered)]

        args = SimpleNamespace(
            project=self.project,
            baseline=self.project / "baseline.html",
            candidate=self.project / "index.html",
            output=self.output,
        )
        with mock.patch.object(wrapper, "render_command", side_effect=fake):
            return wrapper.run(
                args,
                preflight_fn=lambda *a: True,
                media=("voice.wav",),
                config=("index.html",),
                output_validator=validator,
            )

    def refused(self, error, reason, **options):
        with self.assertRaisesRegex(error, reason):
            self.render(**options)
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_accepted_film_is_deposited(self):
        self.assertEqual(self.render()["status"], "PASS")
        self.assertEqual(self.output.read_bytes(), self.made.read_bytes())

    def test_film_refused_by_its_validator_is_not_deposited(self):
        def refuse(path):
            self.assertEqual(path.read_bytes(), self.made.read_bytes())
            raise ValueError("film_refuse")

        self.refused(ValueError, "film_refuse", validator=refuse)

    def test_source_changed_during_the_render_is_refused(self):
        def touch(path):
            (self.project / "voice.wav").write_text("autre voix")

        self.refused(ValueError, "source_changed_during_render", validator=touch)

    def test_failed_render_is_not_deposited(self):
        self.refused(RuntimeError, "hyperframes_failed", command=["false"])

    def test_existing_film_is_never_replaced(self):
        self.output.parent.mkdir()
        self.output.write_bytes(b"film approuve")
        with self.assertRaisesRegex(ValueError, "output_already_exists"):
            self.render()
        self.assertEqual(self.output.read_bytes(), b"film approuve")


if __name__ == "__main__":
    unittest.main()
