"""Vérifie la recette audio en exécutant la commande sur de vrais MP4 éphémères."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import measure_audio

SCRIPT = Path(__file__).with_name("measure_audio.py")


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg absent")
class MeasureAudio(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.video = Path(directory.name) / "film de recette.mp4"

    def make_mp4(self, audio=None):
        command = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=s=32x32:r=10:d=2",
        ]
        if audio:
            command += ["-f", "lavfi", "-i", audio, "-c:a", "aac"]
        subprocess.run(
            command + ["-t", "2", "-c:v", "mpeg4", str(self.video)],
            check=True,
            timeout=30,
        )

    def run_recipe(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(self.video)],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode, json.loads(result.stdout)

    def test_reads_the_encoded_track_and_binds_the_report_to_the_file(self):
        self.make_mp4("sine=frequency=440:sample_rate=48000:duration=2")
        before = self.video.read_bytes()
        code, report = self.run_recipe()
        self.assertEqual((code, report["status"]), (0, "PASS"))
        self.assertAlmostEqual(report["integrated_lufs"], -21.8, delta=0.5)
        # La crête vraie dépend des échantillons reconstruits par le décodeur AAC.
        self.assertGreater(report["true_peak_dbtp"], -20.0)
        self.assertLess(report["true_peak_dbtp"], -14.0)
        self.assertGreaterEqual(report["loudness_range_lu"], 0)
        self.assertEqual(report["output_sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(self.video.read_bytes(), before)

    def test_a_video_without_audio_returns_no_measurement(self):
        self.make_mp4()
        code, report = self.run_recipe()
        self.assertEqual((code, report["status"]), (2, "UNVERIFIED"))
        self.assertNotIn("true_peak_dbtp", report)

    def test_digital_silence_has_no_finite_levels(self):
        self.make_mp4("anullsrc=r=48000:cl=stereo")
        code, report = self.run_recipe()
        self.assertEqual((code, report["status"]), (0, "PASS"))
        self.assertTrue(report["digital_silence"])
        self.assertIsNone(report["integrated_lufs"])
        self.assertIsNone(report["true_peak_dbtp"])


class Refusals(unittest.TestCase):
    """Chaque refus est nommé : FFmpeg est simulé, le fichier est vrai."""

    SUMMARY = "ffmpeg version 8\n"

    def refused(self, reason, code=0, stderr=SUMMARY, during=None, readings=()):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "film.mp4"
            video.write_bytes(b"film")

            def run(command, **_):
                if during:
                    during(video)
                return subprocess.CompletedProcess(command, code, None, stderr)

            with (
                mock.patch.object(measure_audio.subprocess, "run", side_effect=run),
                mock.patch.object(measure_audio, "SUMMARY") as summary,
                self.assertRaisesRegex(ValueError, reason),
            ):
                summary.findall.return_value = list(readings)
                measure_audio.measure(video)

    def test_each_refusal_has_its_reason(self):
        one = [("-23.0", "1.0", "-3.0")]
        with self.assertRaisesRegex(ValueError, "MP4 absent"):
            measure_audio.measure(Path("/absent/film.mp4"))
        self.refused("en échec .code 1", code=1, readings=one)
        self.refused("résumé de mesure", readings=one * 2)
        self.refused("résumé de mesure", stderr="", readings=one)
        self.refused(
            "modifié pendant la mesure",
            readings=one,
            during=lambda video: video.write_bytes(b"autre"),
        )


if __name__ == "__main__":
    unittest.main()
