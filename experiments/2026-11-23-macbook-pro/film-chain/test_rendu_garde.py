"""L'enveloppe de rendu ne dépose jamais un film refusé ou dont une source a bougé.

HyperFrames est remplacé par une copie locale d'un petit film : tout le reste est le vrai chemin.
"""

import contextlib
import importlib
import io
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
        self.candidate = "index.html"

    def render(
        self,
        validator=lambda path: True,
        command=None,
        preflight=lambda *a: True,
    ):
        def fake(snapshot, rendered):
            return command or ["cp", str(self.made), str(rendered)]

        args = SimpleNamespace(
            project=self.project,
            baseline=self.project / "baseline.html",
            candidate=self.project / self.candidate,
            output=self.output,
        )
        with mock.patch.object(wrapper, "render_command", side_effect=fake):
            return wrapper.run(
                args,
                preflight_fn=preflight,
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

    def test_endless_render_is_stopped(self):
        with mock.patch.object(wrapper, "RENDER_TIMEOUT", 0.3):
            self.refused(RuntimeError, "hyperframes_timeout", command=["sleep", "60"])

    def test_page_outside_the_project_entry_is_refused(self):
        self.candidate = "autre.html"
        (self.project / "autre.html").write_text("index.html")
        with self.assertRaisesRegex(ValueError, "candidate_not_project_entrypoint"):
            self.render()
        self.assertFalse(self.output.exists())

    def test_project_then_its_copy_are_both_checked(self):
        for refused in (1, 2):
            seen = []

            def check(baseline, candidate):
                seen.append(Path(candidate).parent == self.project)
                if len(seen) == refused:
                    raise ValueError("composition_refusee")

            with (
                self.subTest(refused=refused),
                self.assertRaisesRegex(ValueError, "composition_refusee"),
            ):
                self.render(preflight=check)
            self.assertEqual(seen, [True, False][:refused])
            self.assertFalse(self.output.exists())

    def test_file_changed_during_the_copy_is_refused(self):
        def on_the_copy(name):
            def check(baseline, candidate):
                if Path(candidate).parent != self.project:
                    (self.project / name).write_text("autre")

            return check

        self.refused(
            ValueError,
            "input_changed_while_snapshotting",
            preflight=on_the_copy("voice.wav"),
        )
        self.refused(
            ValueError,
            "baseline_changed_while_snapshotting",
            preflight=on_the_copy("baseline.html"),
        )
        copy = wrapper.shutil.copyfile

        def change_first(source, target):
            if Path(source).name == "voice.wav":
                Path(source).write_text("encore une autre")
            return copy(source, target)

        with mock.patch.object(wrapper.shutil, "copyfile", side_effect=change_first):
            self.refused(ValueError, "source_changed_during_preflight")

    def test_a_refusal_is_a_failed_command(self):
        arguments = ["garde"]
        for name in ("project", "baseline", "candidate", "output"):
            arguments += [f"--{name}", str(self.project / name)]
        with (
            mock.patch.object(sys, "argv", arguments),
            contextlib.redirect_stdout(io.StringIO()) as said,
        ):
            self.assertEqual(wrapper.main(), 2)
        self.assertIn("candidate_not_project_entrypoint", said.getvalue())

    def test_existing_film_is_never_replaced(self):
        self.output.parent.mkdir()
        self.output.write_bytes(b"film approuve")
        with self.assertRaisesRegex(ValueError, "output_already_exists"):
            self.render()
        self.assertEqual(self.output.read_bytes(), b"film approuve")


if __name__ == "__main__":
    unittest.main()
