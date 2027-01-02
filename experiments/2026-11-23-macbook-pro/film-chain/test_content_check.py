"""Contrôle du contenu du brouillon témoin (ticket 78).

Les témoins d'essai sont fabriqués par FFmpeg : quatre secondes, deux phrases, la première de
0,5 à 1,5 s, la seconde de 2,5 à 3,5 s. Aucun rendu HyperFrames n'est lancé.
"""

import contextlib
import importlib
import io
import json
import resource
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
content = importlib.import_module("content_check")

EXPERIMENTS = CHAIN.parent
MOVING = "testsrc2=size=320x180:rate=30:duration=4"
# Une image arrive une demi-période trop tard, la suivante à l'heure : même moyenne, même durée.
IRREGULAR = MOVING + r",settb=1/15360,setpts=(N+0.5*eq(N\,60))*512"
BLACK = "color=c=black:size=320x180:rate=30:duration=4"
STILL = "color=c=0x336699:size=320x180:rate=30:duration=4"
# Un son pendant chaque créneau de phrase, le silence ailleurs.
# Dans un graphe de filtres, la virgule sépare les filtres : celles des formules sont protégées.
BOTH_VOICES = r"between(t\,0.5\,1.5)+between(t\,2.5\,3.5)"
FIRST_VOICE_ONLY = r"between(t\,0.5\,1.5)"
NO_VOICE = "0"
NARRATIONS = [
    {"start_s": 0.5, "duration_s": 1.0},
    {"start_s": 2.5, "duration_s": 1.0},
]
APPROVED = (
    ("ff04-room-booking-film", "media/room-booking-draft.mp4"),
    ("ff47-film-fenetres-modales", "media/fenetres-modales-draft.mp4"),
    ("ff59-film-fenetres-modales-recap", "media/fenetres-modales-recap-draft.mp4"),
    (
        "ff10-second-web-demo-transfer/form-pilot-kokoro",
        "media/form-kokoro-pointeur-draft.mp4",
    ),
)


def witness(target, picture=MOVING, voices=BOTH_VOICES, sound=True):
    """Fabrique un témoin d'essai : une image, et un son présent là où « voices » vaut 1."""
    command = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", picture]
    if sound:
        command += [
            "-f",
            "lavfi",
            "-i",
            f"aevalsrc=0.4*sin(2*PI*220*t)*({voices}):d=4:s=48000",
            "-c:a",
            "aac",
        ]
    command += ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"]
    # Garde les instants du graphe de filtres : sans cela, FFmpeg remettrait les images à l'heure.
    command += ["-fps_mode", "passthrough", "-enc_time_base", "1/15360"]
    subprocess.run([*command, str(target)], check=True)
    return target


def second_track(root, kind, target):
    """Un témoin sain et une piste de trop ; la seconde image est celle qu'un lecteur joue."""
    (root / "one.srt").write_text("1\n00:00:00,500 --> 00:00:01,500\nUn.\n")
    inputs, options = {
        "video": (
            ["-f", "lavfi", "-i", MOVING.replace("testsrc2", "testsrc")],
            [
                "-c:v:1",
                "libx264",
                "-disposition:v:0",
                "0",
                "-disposition:v:1",
                "default",
            ],
        ),
        "audio": (["-f", "lavfi", "-i", "sine=660:d=4"], ["-c:a:1", "aac"]),
        "subtitle": (["-i", str(root / "one.srt")], ["-c:s", "mov_text"]),
    }[kind]
    source = str(witness(root / f"single-{kind}.mp4"))
    command = ["ffmpeg", "-v", "error", "-y", "-i", source, *inputs, "-map", "0:v"]
    if kind == "video":
        command += ["-map", "1:v", "-map", "0:a"]
    else:
        command += ["-map", "0:a", "-map", "1"]
    subprocess.run([*command, "-c", "copy", *options, str(target)], check=True)
    return target


def averages(draft):
    """Ce que le contrôle de moyenne voit : cadence moyenne, nombre d'images et durée."""
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "format=duration:stream=avg_frame_rate,nb_frames",
                "-of",
                "json",
                str(draft),
            ]
        )
    )
    stream = data["streams"][0]
    return stream["avg_frame_rate"], stream["nb_frames"], data["format"]["duration"]


def film(root, narrations=NARRATIONS):
    scenes = [
        {"narration": dict(n, text="phrase", audio_ref="v.wav")} for n in narrations
    ]
    (root / "provenance-manifest.json").write_text(
        json.dumps({"film": {"duration_s": 4}, "scenes": scenes})
    )
    return root


def measured(**changes):
    """Mesure d'un témoin sain, dont un test change un seul point."""
    out = {
        "duration_s": 4.0,
        "black_s": 0.0,
        "longest_still_s": 1.2,
        "lufs": -20.0,
        "silences": [(0.0, 0.5), (1.5, 2.5), (3.5, 4.0)],
    }
    out.update(changes)
    return out


class Verdict(unittest.TestCase):
    def reasons(self, **changes):
        return content.failures(measured(**changes), NARRATIONS)

    def test_healthy_witness_is_accepted(self):
        self.assertEqual(self.reasons(), [])

    def test_silent_film_is_refused(self):
        self.assertEqual(
            self.reasons(lufs=float("-inf"), silences=[(0.0, 4.0)]),
            ["son_muet", "voix_absente:1", "voix_absente:2"],
        )

    def test_barely_audible_film_is_refused(self):
        self.assertIn("son_muet", self.reasons(lufs=-61.0))

    def test_quiet_but_audible_film_is_accepted(self):
        self.assertEqual(self.reasons(lufs=-35.0), [])

    def test_sentence_without_voice_is_named_by_its_rank(self):
        self.assertEqual(
            self.reasons(silences=[(0.0, 0.5), (1.5, 4.0)]), ["voix_absente:2"]
        )

    def test_pause_inside_a_sentence_is_not_an_absent_voice(self):
        # Une demi-seconde de silence dans une phrase d'une seconde : la voix est là.
        self.assertEqual(
            self.reasons(silences=[(0.0, 0.5), (0.8, 1.3), (1.5, 2.5)]), []
        )

    def test_mostly_silent_sentence_is_refused(self):
        self.assertEqual(
            self.reasons(silences=[(0.0, 1.4), (1.5, 2.5)]), ["voix_absente:1"]
        )

    def test_mostly_black_film_is_refused(self):
        self.assertEqual(self.reasons(black_s=2.4), ["image_noire:60"])

    def test_short_black_opening_is_accepted(self):
        self.assertEqual(self.reasons(black_s=0.5), [])

    def test_single_still_over_the_whole_film_is_refused(self):
        self.assertEqual(self.reasons(longest_still_s=3.9), ["image_figee:98"])

    def test_long_still_of_a_screen_capture_is_accepted(self):
        # Mesuré sur les films approuvés : le plus long plan fixe tient jusqu'à 34 % du film.
        self.assertEqual(self.reasons(longest_still_s=2.0), [])

    def test_several_reasons_are_all_returned(self):
        self.assertEqual(
            self.reasons(black_s=4.0, longest_still_s=4.0, lufs=-70.0),
            ["son_muet", "image_noire:100", "image_figee:100"],
        )

    def test_film_without_sentences_is_only_judged_on_its_whole(self):
        self.assertEqual(content.failures(measured(), []), [])


class RealWitness(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = film(Path(tmp.name))

    def run_check(self, **options):
        return content.run(self.root, witness(self.root / "draft.mp4", **options))

    def test_healthy_witness_is_accepted(self):
        self.assertEqual(self.run_check(), [])

    def test_silent_witness_is_refused(self):
        self.assertEqual(
            self.run_check(voices=NO_VOICE),
            ["son_muet", "voix_absente:1", "voix_absente:2"],
        )

    def test_witness_missing_the_second_voice_is_refused(self):
        self.assertEqual(self.run_check(voices=FIRST_VOICE_ONLY), ["voix_absente:2"])

    def test_black_witness_is_refused(self):
        # Un écran noir est aussi une image figée : les deux motifs sont rendus.
        reasons = self.run_check(picture=BLACK)
        self.assertEqual(len(reasons), 2)
        self.assertRegex(reasons[0], r"^image_noire:(9\d|100)$")
        self.assertRegex(reasons[1], r"^image_figee:(9\d|100)$")

    def test_still_witness_is_refused(self):
        reasons = self.run_check(picture=STILL)
        self.assertEqual(len(reasons), 1)
        self.assertRegex(reasons[0], r"^image_figee:(9\d|100)$")

    def test_witness_without_any_sound_track_is_refused(self):
        self.assertEqual(self.run_check(sound=False), ["son_illisible"])

    def test_sound_without_any_picture_is_refused(self):
        target = self.root / "son.m4a"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=220:duration=4",
                "-c:a",
                "aac",
                str(target),
            ],
            check=True,
        )
        self.assertEqual(content.run(self.root, target), ["temoin_illisible"])

    def test_second_track_of_any_kind_is_refused(self):
        # Le contrôle ne lit qu'une image et qu'un son : un lecteur peut en jouer d'autres.
        for kind in ("video", "audio", "subtitle"):
            with self.subTest(kind=kind):
                target = self.root / f"{kind}.mp4"
                second_track(self.root, kind, target)
                # Refus avant toute mesure : aucun décodage n'est lancé.
                with mock.patch.object(content, "ffmpeg", side_effect=AssertionError):
                    reasons = " ".join(content.run(self.root, target))
                self.assertIn("pistes_en_trop", reasons)
                self.assertIn(kind, reasons)

    def test_file_that_is_not_a_film_is_refused(self):
        (self.root / "draft.mp4").write_text("pas un film")
        self.assertEqual(
            content.run(self.root, self.root / "draft.mp4"), ["temoin_illisible"]
        )


class WitnessReference(unittest.TestCase):
    """Un témoin refusé ne devient pas la référence du film."""

    def reference(self, **options):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = film(Path(tmp.name))
        draft = witness(root / "draft.mp4", **options)
        return self.write_reference(root, draft), root

    def write_reference(self, root, draft, **options):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                str(CHAIN / "witness_reference.py"),
                str(root),
                "--from",
                str(draft),
            ],
            check=False,
            capture_output=True,
            text=True,
            **options,
        )

    def test_healthy_witness_becomes_the_reference(self):
        done, root = self.reference()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        path = root / "output-reference.json"
        # Mêmes droits qu'un fichier écrit normalement à côté : le remplacement ne les restreint pas.
        neighbour = root / "provenance-manifest.json"
        self.assertEqual(path.stat().st_mode, neighbour.stat().st_mode)

    def test_witness_at_another_average_rate_never_becomes_the_reference(self):
        done, root = self.reference(picture=MOVING.replace("rate=30", "rate=25"))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("témoin à 25/1 images par seconde", done.stdout)
        self.assertFalse((root / "output-reference.json").exists())

    def test_silent_witness_never_becomes_the_reference(self):
        done, root = self.reference(voices=NO_VOICE)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("son_muet", done.stdout)
        self.assertFalse((root / "output-reference.json").exists())

    def test_witness_missing_one_voice_never_becomes_the_reference(self):
        done, root = self.reference(voices=FIRST_VOICE_ONLY)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("voix_absente:2", done.stdout)
        self.assertFalse((root / "output-reference.json").exists())

    def test_witness_with_a_second_track_never_becomes_the_reference(self):
        for kind in ("video", "audio", "subtitle"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                root = film(Path(tmp))
                draft = second_track(root, kind, root / "draft.mp4")
                done = self.write_reference(root, draft)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("pistes_en_trop", done.stdout)
                self.assertFalse((root / "output-reference.json").exists())

    def test_irregular_witness_never_becomes_the_reference(self):
        done, root = self.reference(picture=IRREGULAR)
        # Sans ces égalités, le refus pourrait venir du contrôle de moyenne ou de durée.
        regular = witness(root / "regular.mp4")
        self.assertEqual(averages(regular)[:2], ("30/1", "120"))
        self.assertEqual(averages(root / "draft.mp4"), averages(regular))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("cadence constante", done.stdout)
        self.assertFalse((root / "output-reference.json").exists())

    def test_failed_write_keeps_the_previous_reference(self):
        done, root = self.reference()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        path = root / "output-reference.json"
        previous = path.read_bytes() + b"\n"
        path.write_bytes(previous)
        files = sorted(root.iterdir())

        def almost_full_disk():
            # Tout fichier écrit s'arrête à 64 octets : l'écriture commence, puis échoue.
            resource.setrlimit(resource.RLIMIT_FSIZE, (64, 64))

        draft = root / "draft.mp4"
        done = self.write_reference(root, draft, preexec_fn=almost_full_disk)
        self.assertEqual(path.read_bytes(), previous)
        self.assertEqual(sorted(root.iterdir()), files)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(json.loads(done.stdout)["status"], "BLOCKED")
        # La même commande, une fois la place revenue, remplace bien la référence.
        done = self.write_reference(root, draft)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(path.read_bytes(), previous[:-1])


class ApprovedFilms(unittest.TestCase):
    def test_witnesses_of_the_chain_are_accepted(self):
        seen = 0
        for folder, draft in APPROVED:
            root = EXPERIMENTS / folder
            if not (root / draft).is_file():
                continue
            seen += 1
            with self.subTest(film=folder):
                self.assertEqual(content.run(root, root / draft), [])
        if not seen:
            self.skipTest("aucun brouillon témoin en local")


class ExitCode(unittest.TestCase):
    def test_a_refusal_is_a_failed_command(self):
        for outcome, code in (
            ({"return_value": []}, 0),
            ({"return_value": ["motif"]}, 1),
            ({"side_effect": ValueError("illisible")}, 2),
        ):
            with (
                self.subTest(code=code),
                mock.patch.object(sys, "argv", ["content", "film", "temoin.mp4"]),
                mock.patch.object(content, "run", **outcome),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(content.main(), code)


if __name__ == "__main__":
    unittest.main()
