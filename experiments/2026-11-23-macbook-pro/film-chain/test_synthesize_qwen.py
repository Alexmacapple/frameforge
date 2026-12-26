"""Synthèse Qwen3-TTS avec une voix enregistrée : refus, et une vraie synthèse si tout est installé.

Les refus se testent sans le modèle, avec un faux moteur. La vraie synthèse demande `.venv-qwen`,
le modèle figé et une voix enregistrée sur ce Mac (voir le README) ; sans eux, elle est sautée.
"""

import hashlib
import importlib
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
qwen = importlib.import_module("synthesize_qwen")
base = importlib.import_module("test_synthesize_libra")

VENV_PYTHON = CHAIN.parents[2] / ".venv-qwen" / "bin" / "python"
SAID = "Bonjour, et bienvenue."


def installed_voice():
    """Première voix complète de ce Mac, ou rien."""
    for folder in sorted(qwen.VOICES.glob("*/")):
        if all((folder / name).is_file() for name in (qwen.AUDIO, qwen.TEXT)):
            return folder.name
    return None


class QwenCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "film").mkdir()
        self.film = base.film(self.root / "film")
        self.voice = self.root / "voix" / "moi"
        self.voice.mkdir(parents=True)
        (self.voice / qwen.AUDIO).write_bytes(b"son de la voix")
        (self.voice / qwen.TEXT).write_text(SAID + "\n", "utf-8")
        self.model = self.root / "modele"
        self.expected = {}
        for name in qwen.MODEL_SHA256:
            (self.model / name).parent.mkdir(parents=True, exist_ok=True)
            (self.model / name).write_bytes(name.encode())
            self.expected[name] = hashlib.sha256(name.encode()).hexdigest()
        self.engine = base.FakeEngine()

    def run_synthesis(self, voice="moi"):
        return qwen.synthesize(
            self.film,
            self.model,
            voice,
            voices=self.root / "voix",
            load=lambda model: self.engine,
            expected=self.expected,
        )

    def refused(self, reason, **changes):
        before = sorted(p.name for p in self.film.iterdir())
        with self.assertRaisesRegex(ValueError, reason):
            self.run_synthesis(**changes)
        self.assertEqual(self.engine.calls, [])
        self.assertEqual(sorted(p.name for p in self.film.iterdir()), before)


class SynthesisTests(QwenCase):
    def test_every_sentence_is_said_with_the_recorded_voice(self):
        report = self.run_synthesis()
        recorded = (self.voice / qwen.AUDIO, SAID)
        self.assertEqual(
            self.engine.calls, [("voice1.wav", recorded), ("voice2.wav", recorded)]
        )
        self.assertEqual(self.engine.texts, list(base.SENTENCES))
        self.assertEqual(
            json.loads((self.film / "narration-synthesis.json").read_text()), report
        )
        for clip in report["clips"]:
            self.assertAlmostEqual(clip["lufs"], -23.0, delta=0.5)
            self.assertEqual(
                clip["sha256"],
                hashlib.sha256(
                    (self.film / clip["audio_ref"]).read_bytes()
                ).hexdigest(),
            )

    def test_report_identifies_the_voice_without_its_words_or_its_path(self):
        report = self.run_synthesis()
        self.assertEqual((report["engine"], report["voice"]), ("qwen3-tts", "moi"))
        self.assertEqual(
            report["voice_sha256"], hashlib.sha256(b"son de la voix").hexdigest()
        )
        # Ce rapport est versionné dans un dépôt public.
        written = (self.film / "narration-synthesis.json").read_text()
        self.assertNotIn(SAID, written)
        self.assertNotIn(str(self.root), written)

    def test_lexicon_reaches_the_voice(self):
        (self.film / "prononciation.json").write_text(
            json.dumps({"vidéoprojecteur": "projecteur vidéo"})
        )
        report = self.run_synthesis()
        self.assertEqual(self.engine.texts[1], "L'option projecteur vidéo est cochée.")
        self.assertEqual(report["clips"][1]["text"], base.SENTENCES[1])


class RefusalTests(QwenCase):
    def test_unknown_voice_is_refused(self):
        self.refused("voix_absente:autre", voice="autre")

    def test_voice_name_that_leaves_the_folder_is_refused(self):
        for name in ("../moi", "/tmp", "", ".", ".."):
            with self.subTest(name=name):
                self.refused("nom_de_voix_refuse", voice=name)

    def test_voice_without_its_recording_or_its_words_is_refused(self):
        for name in (qwen.AUDIO, qwen.TEXT):
            with self.subTest(name=name):
                kept = (self.voice / name).read_bytes()
                (self.voice / name).unlink()
                self.refused("voix_absente:moi")
                (self.voice / name).write_bytes(kept)

    def test_a_refusal_is_a_failed_command(self):
        done = subprocess.run(
            [sys.executable, "-B", CHAIN / "synthesize_qwen.py", self.film]
            + ["--voice", "../moi"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("nom_de_voix_refuse", done.stdout)

    def test_voice_with_empty_words_is_refused(self):
        (self.voice / qwen.TEXT).write_text(" \n")
        self.refused("texte_de_voix_vide:moi")

    def test_existing_clip_is_never_overwritten(self):
        (self.film / "voice2.wav").write_bytes(b"clip approuve")
        self.refused("clip_deja_present:voice2.wav")
        self.assertEqual((self.film / "voice2.wav").read_bytes(), b"clip approuve")

    def test_model_with_other_weights_is_refused(self):
        (self.model / "speech_tokenizer/model.safetensors").write_bytes(b"autres")
        self.refused("modele_different:speech_tokenizer/model.safetensors")

    def test_engine_that_writes_nothing_is_a_failure(self):
        self.engine.write = lambda target, text, voice: 0.0
        with self.assertRaisesRegex(ValueError, "aucun_son:voice1.wav"):
            self.run_synthesis()
        self.assertFalse((self.film / "narration-synthesis.json").exists())


@unittest.skipUnless(
    VENV_PYTHON.is_file()
    and (qwen.DEFAULT_MODEL / "config.json").is_file()
    and installed_voice(),
    "Qwen3-TTS non installé sur ce Mac (.venv-qwen, modèle ou voix absente)",
)
class RealSynthesisTests(unittest.TestCase):
    def synthesize(self, root):
        return subprocess.run(
            [
                "sandbox-exec",
                "-p",
                "(version 1)(allow default)(deny network*)",
                str(VENV_PYTHON),
                str(CHAIN / "synthesize_qwen.py"),
                str(base.film(root)),
                "--voice",
                installed_voice(),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=600,
        )

    def test_same_clips_twice_without_network(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for root in (a, b):
                done = self.synthesize(Path(root))
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(json.loads(done.stdout)["status"], "PASS")
            for name in ("voice1.wav", "voice2.wav"):
                clip = Path(a, name).read_bytes()
                self.assertGreater(len(clip), 24000)
                # La recette refuse une phrase dont le son va jusqu'au bout de son créneau.
                with wave.open(str(Path(a, name))) as sound:
                    sound.setpos(sound.getnframes() - int(0.15 * sound.getframerate()))
                    self.assertEqual(set(sound.readframes(sound.getnframes())), {0})
                self.assertEqual(clip, Path(b, name).read_bytes())


if __name__ == "__main__":
    unittest.main()
