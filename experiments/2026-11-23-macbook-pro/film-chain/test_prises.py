"""Autres prises d'une phrase inchangée : rien ne remplace l'original sans choix explicite (issue 135).

Faux moteurs seulement, et aucun son joué : ces tests ne disent rien de l'intonation ni de la
diversité d'un vrai moteur. Le film d'essai a trois phrases d'une seconde ; on reprend la deuxième.

Une seule tolérance, reprise du contrôle `measured_audio` de la fiche : 0,02 s entre la durée qu'une
prise annonce et celle de son fichier. Les sons, eux, se comparent par empreinte.

PDG-LARGE-FILE-JUSTIFICATION: un seul contrat, l'original ne se perd pas, éprouvé entre chaque écriture.
"""

import contextlib
import copy
import hashlib
import importlib
import inspect
import io
import json
import os
import random
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
build = importlib.import_module("build_from_fiche")
check = importlib.import_module("check_manifest")
cues = importlib.import_module("place_cues")
corriger = importlib.import_module("test_corriger_narration")
reglages = importlib.import_module("test_reglages_voix")
scene = importlib.import_module("test_recette").scene
base, voix = corriger.base, corriger.narration_paths
FICHE, REPORT, REF = "provenance-manifest.json", corriger.REPORT, "voice2.wav"
TRIAL = f"local/prises/{REF}"
TEXT = "Phrase numéro 2."
# Durée et hauteur des prises d'essai : plus courte, plus longue, même durée que l'original.
SHORT, LONG, EQUAL = (0.8, 300), (1.3, 400), (1, 500)
# Le son que le faux moteur des corrections donne à cette phrase.
SAME = (1, 200 + len(TEXT))


class Takes(corriger.Voice):
    """Faux moteur qui donne un son choisi à chaque prise, et note la graine reçue."""

    def __init__(self, *sounds, fail_at=None, failure=RuntimeError):
        super().__init__()
        self.sounds, self.seeds = sounds or (SHORT, LONG, EQUAL), []
        self.fail_at, self.failure = fail_at, failure

    def write(self, target, text, voice=None, seed=None):
        self.said.append(text)
        self.seeds.append(seed)
        if len(self.seeds) == self.fail_at:
            raise self.failure("panne du moteur")
        duration, pitch = self.sounds[len(self.seeds) - 1]
        if duration:
            base.tone(target, f"sine=frequency={pitch}:duration={duration}", "6")
        return duration


class Odd(Takes):
    """Dit un son, puis récrit son fichier ou annonce une autre durée que la sienne."""

    def __init__(self, *sounds, told=None, change=bytes):
        super().__init__(*sounds)
        self.told, self.change = told, change

    def write(self, target, text, voice=None, seed=None):
        duration = super().write(target, text, voice, seed)
        target.write_bytes(self.change(target.read_bytes()))
        return duration if self.told is None else self.told


def video(folder, empty_track=False):
    """Une seconde d'image, sans piste audio, ou avec une piste qui n'a aucun échantillon."""
    path = folder / "image.mkv"
    source = ["-f", "lavfi", "-i", "color=black:s=16x16:d=1"]
    if empty_track:
        source += ["-f", "lavfi", "-i", "sine=duration=1,atrim=end=0", "-t", "1"]
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", *source, str(path)], check=True
    )
    content = path.read_bytes()
    path.unlink()
    return content


class Content(bytes):
    """Contenu d'un fichier, cité par son empreinte : sinon un échec compare des sons ligne à ligne, sans fin."""

    def __repr__(self):
        return hashlib.sha256(self).hexdigest()[:8]


class Cut:
    """Arrête le travail juste avant la n-ième écriture sur le disque, ou le n-ième programme lancé.

    Les écritures sont celles que Python annonce lui-même à ses crochets d'audit : aucune n'est
    choisie à la main.
    """

    left, stop = 0, None
    WRITES = ("os.mkdir", "os.link", "os.rename", "os.remove", "os.rmdir")

    @classmethod
    def hook(cls, event, args):
        if not cls.left:
            return
        writes = event == "open" and (
            (isinstance(args[1], str) and set(args[1]) & set("wax+"))
            or (isinstance(args[2], int) and args[2] & (os.O_WRONLY | os.O_RDWR))
        )
        if writes or event in cls.WRITES or event == "subprocess.Popen":
            cls.left -= 1
            if not cls.left:
                cls.stop()

    @classmethod
    @contextlib.contextmanager
    def at(cls, rank, stop):
        cls.left, cls.stop = rank, stop
        try:
            yield
        finally:
            cls.left = 0


sys.addaudithook(Cut.hook)


def killed(rank, work):
    """Joue work dans un processus arrêté net avant sa n-ième écriture ; faux s'il est allé au bout."""
    child = os.fork()
    if not child:
        code = 1
        try:
            with (
                open(os.devnull, "w") as nowhere,
                contextlib.redirect_stdout(nowhere),
                Cut.at(rank, lambda: os._exit(9)),
            ):
                work()
            code = 0
        finally:
            os._exit(code)
    code = os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])
    if code not in (0, 9):
        raise AssertionError(f"processus sorti en {code} à l'écriture {rank}")
    return code == 9


class TakesCase(reglages.ReglagesCase):
    def setUp(self):
        """Ni vrai lecteur ni vrai hasard, même quand le contrôle éprouvé a été retiré."""
        super().setUp()
        real, draw = subprocess.run, random.Random(135)

        def quiet(command, **options):
            if command[0] == "afplay":
                return SimpleNamespace(returncode=0)
            return real(command, **options)

        prises = importlib.import_module("prises")
        for patch in (
            mock.patch("subprocess.run", quiet),
            mock.patch.object(prises, "SystemRandom", lambda: draw),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    @contextlib.contextmanager
    def trio(self, name="kokoro"):
        """Brouillon de trois phrases, chacune avec sa voix validée, déjà synthétisées."""
        with self.film(name) as (film, run):
            fiche = reglages.fiche(reglages.VALIDES[name])
            fiche["scenes"] = [scene(rank, 3.0 * rank) for rank in (1, 2, 3)]
            for each in fiche["scenes"]:
                each["narration"]["voice_settings"] = dict(reglages.VALIDES[name])
            self.ecrire(film, fiche)
            run(corriger.Voice())
            yield film, run

    def ask(self, run, engine, target=REF, count=3):
        """Demande des prises qui doivent être acceptées."""
        with self.no_trace():
            return self.request(run, engine, target, count)

    def request(self, run, engine, target=REF, count=3):
        """Demande des prises. Avant ce correctif, seule la correction existe : son refus est cité."""
        self.possible(lambda: run(engine, redo=True))
        return run(engine, takes=(target, count))

    def possible(self, otherwise=lambda: None):
        if "takes" in inspect.signature(corriger.kokoro.synthesize).parameters:
            return
        try:
            otherwise()
        except ValueError as refusal:
            self.fail(f"aucune nouvelle prise possible : {refusal}")
        self.fail("aucune nouvelle prise possible")

    @contextlib.contextmanager
    def no_trace(self):
        """Un arrêt imprévu est un échec de l'essai, pas une erreur : le contrôle en cause est nommé."""
        try:
            yield
        except (
            ArithmeticError,
            AttributeError,
            LookupError,
            NameError,
            OSError,
            TypeError,
            ValueError,
            subprocess.SubprocessError,
        ) as error:
            self.fail(f"arrêt imprévu : {error!r}")

    def denied(self, film, run, engine, reason, **options):
        """La demande refuse, dit pourquoi, et aucun fichier du dossier n'a bougé."""
        before, text = self.files(film), None
        with self.no_trace():
            try:
                self.request(run, engine, **options)
            except ValueError as refusal:
                text = str(refusal)
        if text is None:
            # Le cas suivant repart d'un film sans essai.
            shutil.rmtree(film / TRIAL, ignore_errors=True)
            self.fail("demande acceptée")
        self.assertRegex(text, reason)
        self.assertEqual(self.files(film), before)
        return text

    def order(self, film, *words):
        """Lance prises.py comme au clavier ; rend (code, texte)."""
        out = io.StringIO()
        argv = ["prises.py", str(film), *map(str, words)]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(out),
            self.no_trace(),
        ):
            code = importlib.import_module("prises").main()
        return code, out.getvalue()

    def done(self, film, *words):
        code, text = self.order(film, *words)
        self.assertEqual(code, 0, text)
        return text

    def refused(self, film, *words, reason="."):
        """La commande refuse, dit pourquoi, et aucun fichier du dossier n'a bougé."""
        before = self.files(film)
        code, text = self.order(film, *words)
        self.assertEqual(code, 1, text)
        self.assertRegex(text, reason)
        self.assertEqual(self.files(film), before)
        return text

    @staticmethod
    def files(film):
        found = corriger.Case.files(film)
        return {name: Content(content) for name, content in found.items()}

    def outside(self, film):
        """Le film, sans le dossier de travail."""
        return {
            name: content
            for name, content in self.files(film).items()
            if not name.startswith("local/")
        }

    def entry(self, film, rank=1):
        return self.lire(film)["clips"][rank]

    def stranger(self, path):
        """Un vrai son d'une seconde, que ni le film ni ses essais ne connaissent."""
        path.unlink(missing_ok=True)
        base.tone(path, "sine=frequency=900:duration=1", "6")
        return path

    def trial_sound(self, film, rank):
        return self.lire(film / TRIAL, "essai.json")["sounds"][rank]

    def trial(self, film, change):
        """Récrit essai.json avec ce changement."""
        path = film / TRIAL / "essai.json"
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, ensure_ascii=False))


class AskTests(TakesCase):
    """Demander : la phrase visée, d'autres graines, et l'original reste en place."""

    def test_unchanged_sentence_gets_three_takes_and_keeps_its_sound(self):
        for name in corriger.VOICES:
            with self.trio(name) as (film, run):
                before, engine = self.files(film), Takes()
                text = "\n".join(self.ask(run, engine))
                self.assertEqual(engine.said, [TEXT] * 3)
                self.assertEqual(len(set(engine.seeds)), 3)
                self.assertNotIn(reglages.VALIDES[name]["seed"], engine.seeds)
                self.assertEqual(self.outside(film), before)
                trial = self.lire(film / TRIAL, "essai.json")
                self.assertEqual(trial["settings"], reglages.VALIDES[name])
                self.assertEqual(trial["sounds"][0], self.entry(film))
                self.assertEqual(
                    (film / TRIAL / "original.wav").read_bytes(), before[REF]
                )
                for rank, length in ((1, "0,800"), (2, "1,300"), (3, "1,000")):
                    made = trial["sounds"][rank]
                    sound = (film / TRIAL / f"prise-{rank}.wav").read_bytes()
                    digest = hashlib.sha256(sound).hexdigest()
                    self.assertEqual(made["sha256"], digest)
                    self.assertEqual(made["seed"], engine.seeds[rank - 1])
                    self.assertIn(
                        f"Prise {rank} : {length} s, graine {made['seed']}, "
                        f"empreinte {digest[:8]}.",
                        text,
                    )
                seed = reglages.VALIDES[name]["seed"]
                self.assertIn(f"Original : 1,000 s, graine {seed}, empreinte", text)
                self.assertIn("Dans le film : original.", text)
                self.assertNotIn("Même son", text)
                self.assertNotIn("identiques à l'original", text)
                self.assertEqual(self.done(film), text + "\n")
                # La correction ordinaire n'a toujours rien à faire, et la recette rien à redire.
                with self.assertRaisesRegex(ValueError, "rien_a_corriger"):
                    run(corriger.Voice(), redo=True)
                self.attend(film, "PASS")

    def test_pronunciation_given_to_the_voice_is_kept(self):
        with self.trio() as (film, run):
            (film / "prononciation.json").write_text('{"numéro": "numérau"}')
            run(corriger.Voice(), redo=True)
            engine = Takes()
            self.ask(run, engine, count=1)
            self.assertEqual(engine.said, ["Phrase numérau 2."])
            self.done(film, "garder", REF, 1)
            self.assertEqual(self.entry(film)["spoken"], "Phrase numérau 2.")
            self.assertEqual(self.entry(film)["text"], TEXT)
            self.attend(film, "FAIL", "scene-2 : seed attendu")

    def test_each_engine_is_given_the_seed_of_the_take(self):
        self.possible()
        given = {}

        class Libra:
            sample_rate = 24000

            def __init__(self, model, backend):
                pass

            def synthesize(self, text, **options):
                given.update(options)
                return []

        core = SimpleNamespace(
            random=SimpleNamespace(seed=lambda n: given.update(seed=n))
        )
        modules = {
            "numpy": SimpleNamespace(),
            "soundfile": SimpleNamespace(),
            "torch": SimpleNamespace(manual_seed=lambda n: given.update(seed=n)),
            "kokoro": SimpleNamespace(KPipeline=lambda **_: lambda *_, **__: []),
            "libra_tts": SimpleNamespace(LibraTTS=Libra),
            "mlx": SimpleNamespace(core=core),
            "mlx.core": core,
            "mlx_audio": SimpleNamespace(),
            "mlx_audio.tts": SimpleNamespace(),
            "mlx_audio.tts.utils": SimpleNamespace(
                load_model=lambda _: SimpleNamespace(generate=lambda **_: [])
            ),
        }
        target = Path("prise-1.wav")
        with (
            mock.patch.dict("sys.modules", modules),
            mock.patch.dict("os.environ"),
        ):
            for name in corriger.VOICES:
                with self.subTest(voix=name):
                    given.clear()
                    if name == "kokoro":
                        with self.assertRaisesRegex(ValueError, "aucun_son"):
                            corriger.kokoro.load_engine()(target, "Un.", seed=7)
                    elif name == "libra":
                        engine = corriger.libra.LibraEngine("m")
                        engine.write(target, "Un.", "nina", seed=7)
                    else:
                        engine = corriger.qwen.QwenEngine("m")
                        engine.write(target, "Un.", (target, "Bonjour."), seed=7)
                    self.assertEqual(given["seed"], 7)

    def test_target_is_a_scene_or_a_clip_written_exactly(self):
        with self.trio() as (film, run):
            self.ask(run, Takes(), target="scene-2", count=1)
            self.assertTrue((film / TRIAL).is_dir())
            self.assertIn("prise 1", self.done(film, "garder", "scene-2", 1))
            self.assertIn("original", self.done(film, "garder", REF, "original"))
            for unknown in ("scene-9", "voice9.wav", "VOICE1.WAV", "scene-1 ", "", "2"):
                with self.subTest(cible=unknown):
                    engine = Takes()
                    text = self.denied(
                        film, run, engine, "cible inconnue", target=unknown
                    )
                    self.assertIn("voice1.wav (scene-1)", text)
                    self.assertEqual(engine.said, [])
                    self.refused(film, "garder", unknown, 1, reason="cible inconnue")

    def test_ambiguous_target_is_refused_before_any_sound(self):
        # Deux scènes au même identifiant, puis une scène qui porte le nom du clip d'une autre.
        for name, target, choices in (
            ("scene-2", "scene-2", "voice1.wav (scene-2), voice2.wav (scene-2)"),
            (REF, REF, "voice1.wav (voice2.wav), voice2.wav (scene-2)"),
        ):
            with self.subTest(identifiant=name), self.trio() as (film, run):
                fiche = self.lire(film, FICHE)
                fiche["scenes"][0]["scene_id"] = name
                self.ecrire(film, fiche)
                engine = Takes()
                text = self.denied(film, run, engine, "cible ambiguë", target=target)
                self.assertIn(choices, text)
                self.assertEqual(engine.said, [])

    def test_more_than_three_takes_are_refused(self):
        with self.trio() as (film, run):
            engine = Takes()
            for count in (4, 0, -1):
                with self.subTest(nombre=count):
                    self.denied(film, run, engine, "de 1 à 3 prises", count=count)
            self.assertEqual(engine.said, [])

    def test_command_line_of_each_voice_asks_for_takes(self):
        self.possible()
        modules = ((corriger.kokoro, []), (corriger.libra, []))
        for module, extra in (*modules, (corriger.qwen, ["--voice", "moi"])):
            for words, wanted in (
                (["--prises", "scene-2"], ("scene-2", 3)),
                (["--prises", "scene-2", "--nombre", "1"], ("scene-2", 1)),
                (["--prises", ""], ("", 3)),
                ([], None),
                (["--prises", "scene-2", "--nombre", "4"], SystemExit),
                (["--prises", "scene-2", "--corriger"], SystemExit),
                (["--nombre", "2"], SystemExit),
                (["--prises", "scene-1", "--prises", "scene-2"], SystemExit),
                (["--prises", "", "--prises", "scene-2"], SystemExit),
                (["--prises", "scene-2", "--prises", "scene-2"], SystemExit),
            ):
                with self.subTest(module=module.__name__, options=words):
                    out = io.StringIO()
                    made = (
                        {"voice": "v", "clips": []}
                        if wanted is None
                        else ["Un.", "Deux."]
                    )
                    with (
                        mock.patch.object(
                            module, "synthesize", return_value=made
                        ) as run,
                        mock.patch.object(sys, "argv", ["x", "/film", *words, *extra]),
                        contextlib.redirect_stdout(out),
                        contextlib.redirect_stderr(io.StringIO()),
                    ):
                        if wanted is SystemExit:
                            with self.assertRaises(SystemExit) as seen, self.no_trace():
                                module.main()
                            self.assertEqual(seen.exception.code, 2)
                            run.assert_not_called()
                            continue
                        self.assertEqual(module.main(), 0)
                    self.assertEqual(run.call_args.kwargs["takes"], wanted)
                    if wanted:
                        self.assertEqual(out.getvalue(), "Un.\nDeux.\n")

    def test_answer_of_each_voice_is_told_without_accents_in_the_terminal(self):
        self.possible()
        modules = ((corriger.kokoro, []), (corriger.libra, []))
        for module, extra in (*modules, (corriger.qwen, ["--voice", "moi"])):
            for outcome, wanted in (
                ({"return_value": ["Durée."]}, 0),
                ({"side_effect": ValueError("abîmé")}, 1),
            ):
                out = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
                with (
                    self.subTest(module=module.__name__, code=wanted),
                    mock.patch.object(module, "synthesize", **outcome),
                    mock.patch.object(
                        sys, "argv", ["x", "/film", "--prises", REF, *extra]
                    ),
                    contextlib.redirect_stdout(out),
                    self.no_trace(),
                ):
                    self.assertEqual(module.main(), wanted)
                    out.flush()
                    self.assertIn(
                        b"ab\\xeem\\xe9" if wanted else b"Dur\\xe9e.",
                        out.buffer.getvalue(),
                    )

    def test_identical_takes_are_named(self):
        for sounds, twins, silent in (
            ((SHORT, SAME, LONG), {2: "original"}, False),
            ((SHORT, LONG, SHORT), {3: "prise 1"}, False),
            ((SAME, SAME, SAME), dict.fromkeys((1, 2, 3), "original"), True),
        ):
            with self.subTest(sons=sounds), self.trio() as (film, run):
                lines = self.ask(run, Takes(*sounds))
                for rank in (1, 2, 3):
                    (line,) = (x for x in lines if x.startswith(f"Prise {rank} "))
                    twin = f"Même son que : {twins[rank]}." if rank in twins else None
                    self.assertEqual(line.endswith(twin or "@"), rank in twins, line)
                    self.assertEqual("Même son" in line, rank in twins, line)
                self.assertEqual(
                    any(
                        "prises sont identiques à l'original" in line for line in lines
                    ),
                    silent,
                )
                if silent:
                    # Même son, mais c'est bien la prise choisie que le rapport décrit ensuite.
                    self.done(film, "garder", REF, 2)
                    self.assertIn("Dans le film : prise 2.", self.done(film))
                    # Un fichier abîmé n'est plus dit identique.
                    (film / TRIAL / "prise-3.wav").write_bytes(b"autre")
                    self.assertNotIn("identiques", self.done(film))

    def test_failure_or_interruption_leaves_no_take(self):
        for name in corriger.VOICES:
            with self.trio(name) as (film, run):
                self.possible(lambda run=run: run(Takes(), redo=True))
                before = self.files(film)
                for engine, failure in (
                    (Takes(fail_at=1), RuntimeError),
                    (Takes(fail_at=3), RuntimeError),
                    (Takes(fail_at=2, failure=KeyboardInterrupt), KeyboardInterrupt),
                    (Takes(SHORT, (0, 0)), ValueError),
                ):
                    with self.subTest(panne=failure, rang=engine.fail_at):
                        with self.no_trace(), self.assertRaises(failure):
                            self.request(run, engine)
                        self.assertEqual(self.files(film), before)
                        self.assertEqual(list((film / "local").glob(".prises-*")), [])
                self.assertIn("Aucun essai en cours", self.done(film))
                self.ask(run, Takes())

    def test_take_without_a_readable_sound_is_refused(self):
        class Mute(Takes):
            """Annonce une seconde, et n'écrit rien ou un fichier qui n'est pas un son."""

            content = None

            def write(self, target, text, voice=None, seed=None):
                if self.content is not None:
                    target.write_bytes(self.content)
                return 1.0

        with self.trio() as (film, run):
            for content, reason in (
                (None, "prise-1.wav"),
                (b"pas un son", "prise-1.wav : .*lisible"),
                (video(film.parent), "prise-1.wav : aucun son lisible"),
                (video(film.parent, True), "prise-1.wav : aucun son lisible"),
            ):
                engine = Mute()
                engine.content = content
                with self.subTest(contenu=content and len(content)):
                    self.denied(film, run, engine, reason)

    def test_take_that_lies_about_its_length_is_not_deposited(self):
        # Le fichier dure 0,800 s ; un écart de 20 ms, et pas un de plus, passe dans les deux sens.
        with self.trio() as (film, run):
            for told in (0.779, 0.821, 1.8, 0, -0.8, float("nan"), float("inf")):
                with self.subTest(duree=told):
                    engine = Odd(SHORT, told=told)
                    self.denied(film, run, engine, "prise-1.wav", count=1)
            for told in (0.78, 0.82):
                with self.subTest(duree=told):
                    shutil.rmtree(film / TRIAL, ignore_errors=True)
                    self.ask(run, Odd(SHORT, told=told), count=1)
                    text = self.done(film, "garder", REF, 1)
                    self.assertIn("0,400 s de moins que le créneau", text)
                    self.done(film, "garder", REF, "original")
                    self.done(film, "clore", REF)

    def test_same_samples_in_another_file_are_the_same_sound(self):
        def noted(content):
            """Même son, avec une note de plus à la fin du fichier."""
            return content + b"LIST\x04\x00\x00\x00INFO"

        def slower(content):
            """Mêmes échantillons, lus deux fois moins vite : un autre son."""
            rate = int.from_bytes(content[24:28], "little") // 2
            return content[:24] + rate.to_bytes(4, "little") + content[28:]

        with self.trio() as (film, run):
            lines = self.ask(run, Odd(SAME, LONG, LONG, change=noted))
            self.assertRegex(lines[2], "^Prise 1 : .* Même son que : original.$")
            self.assertNotIn("Même son", lines[3])
            self.assertRegex(lines[4], "^Prise 3 : .* Même son que : prise 2.$")
            self.done(film, "garder", REF, 1)
            # L'empreinte du rapport reste celle du fichier retenu.
            self.assertIn("Dans le film : prise 1.", self.done(film))
            digest = hashlib.sha256((film / REF).read_bytes()).hexdigest()
            self.assertEqual(self.entry(film)["sha256"], digest)
            self.assertNotEqual(digest, self.trial_sound(film, 0)["sha256"])
            self.done(film, "garder", REF, "original")
            self.done(film, "clore", REF)
            lines = self.ask(run, Odd(SAME, SAME, SAME, change=noted))
            self.assertTrue(any("identiques à l'original" in line for line in lines))
            self.done(film, "clore", REF)
            engine = Odd(SAME, told=2.0, change=slower)
            lines = self.ask(run, engine, count=1)
            self.assertNotIn("Même son", "\n".join(lines))

    def test_seeds_of_a_trial_are_all_different(self):
        self.possible()
        prises = importlib.import_module("prises")
        with self.trio() as (film, run):
            with mock.patch.object(prises, "SEEDS", range(1, 4)):
                # Ce tirage rendrait deux fois la même graine s'il remettait chaque graine dans le sac.
                self.assertLess(
                    len(set(random.Random(0).choices(prises.SEEDS, k=3))), 3
                )
                fixed = mock.patch.object(
                    prises, "SystemRandom", lambda: random.Random(0)
                )
                with fixed:
                    self.ask(run, engine := Takes())
                self.assertEqual(sorted(engine.seeds), [1, 2, 3])
                self.done(film, "garder", REF, 2)
                self.done(film, "clore", REF)
                # La prise gardée est le nouvel original : tirer de nouveau sa graine ne dépose rien.
                self.denied(film, run, Takes(), "essai.json de voice2.wav se contredit")
            self.ask(run, Takes())

    def test_film_changed_while_the_voice_speaks_is_left_alone(self):
        with self.trio() as (film, run):
            self.possible(lambda: run(Takes(), redo=True))
            before, sound = self.files(film), (film / REF).read_bytes()

            def load():
                (film / REF).write_bytes(b"prise humaine")
                return Takes().write

            refusal = self.assertRaisesRegex(
                ValueError, "original.wav|a changé pendant"
            )
            with self.no_trace(), refusal:
                corriger.kokoro.synthesize(film, load=load, takes=(REF, 1))
            self.assertEqual(self.files(film), {**before, REF: b"prise humaine"})
            # Un clip qui n'est pas un son, même décrit par le rapport, n'a pas de prise.
            report = self.lire(film)
            digest = hashlib.sha256(b"prise humaine").hexdigest()
            self.ecrire(
                film,
                {
                    **report,
                    "clips": [
                        {**c, "sha256": digest} if c["audio_ref"] == REF else c
                        for c in report["clips"]
                    ],
                },
                REPORT,
            )
            engine = Takes()
            self.denied(film, run, engine, "wav : .*lisible")
            self.assertEqual(engine.said, [])
            self.assertFalse((film / TRIAL).exists())
            (film / REF).write_bytes(sound)
            self.ecrire(film, report, REPORT)

            class Human(Takes):
                """Une prise humaine entre dans le film pendant que la voix parle."""

                def write(self, target, text, voice=None, seed=None):
                    (film / REF).write_bytes(b"prise humaine")
                    return super().write(target, text, voice, seed)

            # Limite : l'essai est déposé, mais aucun choix ne touche au nouveau fichier.
            self.ask(run, Human(), count=1)
            for choice in (1, "original"):
                self.refused(film, "garder", REF, choice, reason="prise humaine")
            self.done(film, "clore", REF)
            self.assertEqual((film / REF).read_bytes(), b"prise humaine")
            (film / REF).write_bytes(sound)

            class Rival(Takes):
                """Un autre essai arrive sur la même phrase pendant que la voix parle."""

                def write(self, target, text, voice=None, seed=None):
                    (film / TRIAL).mkdir(parents=True)
                    (film / TRIAL / "essai.json").write_text("autre essai")
                    return super().write(target, text, voice, seed)

            with self.no_trace(), self.assertRaises(OSError):
                run(Rival(), takes=(REF, 1))
            self.assertEqual(self.files(film / TRIAL), {"essai.json": b"autre essai"})
            self.assertEqual((film / REF).read_bytes(), sound)

    def test_request_killed_before_any_of_its_writes_changes_nothing(self):
        with self.trio() as (film, run):
            self.ask(run, Takes(), count=2)
            self.done(film, "clore", REF)
            before, deposited, rank = self.outside(film), 0, 0
            while killed(rank := rank + 1, lambda: run(Takes(), takes=(REF, 2))):
                with self.subTest(avant_ecriture=rank):
                    self.assertEqual(self.outside(film), before)
                    if (film / TRIAL).exists():
                        # Tué après le dépôt : l'essai est entier.
                        deposited += 1
                        self.assertIn("Dans le film : original.", self.done(film))
                        self.done(film, "clore", REF)
                    else:
                        self.assertIn("Aucun essai en cours", self.done(film))
            self.assertGreater(rank, 10)
            self.assertGreater(deposited, 0)
            self.assertIn("Prise 2 :", self.done(film))

    def test_second_request_waits_for_the_first_to_be_closed(self):
        with self.trio() as (film, run):
            self.ask(run, Takes(), count=1)
            before, engine = self.files(film), Takes()
            self.denied(film, run, engine, "essai déjà en cours pour voice2.wav")
            self.assertEqual(engine.said, [])
            # Une autre phrase a son propre essai, et un choix ne touche que la sienne.
            self.ask(run, Takes(LONG), target="scene-3", count=1)
            self.done(film, "garder", "scene-3", 1)
            self.assertEqual((film / REF).read_bytes(), before[REF])
            text = self.done(film)
            self.assertIn("Essai en cours sur voice2.wav", text)
            self.assertIn("Essai en cours sur voice3.wav", text)
            self.done(film, "clore", "scene-3")
            self.assertNotIn("voice3.wav", self.done(film))
            self.done(film, "clore", "scene-2")
            self.ask(run, Takes())

    def test_folder_behind_a_link_is_refused(self):
        with self.trio() as (film, run):
            away = film.parent / "ailleurs"
            away.mkdir()
            (film / "local").symlink_to(away)
            self.denied(film, run, Takes(), "passe par un lien")
            self.assertEqual(list(away.iterdir()), [])
            (film / "local").unlink()
            self.ask(run, Takes())
            for name in ("prises-closes", "voix-remplacees"):
                (film / "local" / name).symlink_to(away)
            self.refused(
                film, "garder", REF, 1, reason="voix-remplacees passe par un lien"
            )
            self.refused(film, "clore", REF, reason="prises-closes passe par un lien")
            self.assertEqual(list(away.iterdir()), [])
            # Un essai entier rangé ailleurs n'est pas suivi.
            (film / TRIAL).rename(away / REF)
            (film / TRIAL).symlink_to(away / REF)
            moved = self.files(away / REF)
            for words in (("garder", REF, 1), ("ecouter", REF, 1), ("clore", REF)):
                with self.subTest(commande=words):
                    self.refused(film, *words, reason="passe par un lien")
            self.assertIn("passe par un lien", self.order(film)[1])
            self.assertEqual(self.files(away / REF), moved)


class ChoiceTests(TakesCase):
    """Garder une prise ou revenir à l'original : un geste explicite, et rien d'autre ne bouge."""

    def test_chosen_take_replaces_only_its_clip(self):
        for name in corriger.VOICES:
            with self.trio(name) as (film, run):
                before, engine = self.files(film), Takes()
                old = self.lire(film)
                self.ask(run, engine)
                text = self.done(film, "garder", REF, 2)
                self.assertIn("Dans le film : prise 2, 1,300 s.", text)
                # Le créneau de la fiche d'essai dure 1,2 s.
                self.assertIn("0,100 s de plus que le créneau de la fiche", text)
                for tool in ("place_cues", "build_from_fiche", "check_manifest"):
                    self.assertIn(f"{tool}.py", text)
                self.assertIn("controler_narration.py", text)
                after, new = self.outside(film), self.lire(film)
                self.assertEqual(
                    {n for n in before if after[n] != before[n]}, {REF, REPORT}
                )
                self.assertEqual(set(after), set(before))
                self.assertEqual(
                    after[REF], (film / TRIAL / "prise-2.wav").read_bytes()
                )
                self.assertEqual(
                    {
                        **new,
                        "clips": [new["clips"][0], old["clips"][1], new["clips"][2]],
                    },
                    old,
                )
                self.assertEqual(new["clips"][1]["seed"], engine.seeds[1])
                self.assertEqual(voix.compare(film, self.lire(film, FICHE)), ([], []))
                # L'ancien son et son rapport sont mis de côté par le dépôt existant.
                (aside,) = (film / "local" / "voix-remplacees").iterdir()
                self.assertEqual((aside / REF).read_bytes(), before[REF])
                self.assertEqual((aside / REPORT).read_bytes(), before[REPORT])

    def test_seed_of_the_kept_take_is_to_be_validated_by_the_author(self):
        for name in corriger.VOICES:
            with self.trio(name) as (film, run):
                engine, fiche = Takes(), self.lire(film, FICHE)
                self.ask(run, engine)
                seed = reglages.VALIDES[name]["seed"]
                gap = f"scene-2 : seed attendu {seed}, lu {engine.seeds[0]}"
                self.assertIn(gap, self.done(film, "garder", REF, 1))
                self.assertEqual(self.lire(film, FICHE), fiche)
                self.assertEqual(self.attend(film, "FAIL"), gap)
                # Passer d'une prise à l'autre reste possible sans cet accord.
                self.done(film, "garder", REF, 2)
                fiche["scenes"][1]["narration"]["voice_settings"]["seed"] = (
                    engine.seeds[1]
                )
                self.ecrire(film, fiche)
                self.attend(film, "PASS")
                self.assertIn("lu", self.done(film, "garder", REF, "original"))

    def test_original_comes_back_to_the_byte(self):
        with self.trio() as (film, run):
            before = self.outside(film)
            self.ask(run, Takes())
            for rank in (1, 3, 2):
                self.done(film, "garder", REF, rank)
                self.assertIn(f"Dans le film : prise {rank}.", self.done(film))
                self.assertNotEqual((film / REF).read_bytes(), before[REF])
            self.assertIn(
                "original, 1,000 s", self.done(film, "garder", REF, "original")
            )
            self.assertEqual(self.outside(film), before)
            self.assertIn("Dans le film : original.", self.done(film))
            files = self.files(film)
            self.assertIn(
                "Déjà dans le film", self.done(film, "garder", REF, "original")
            )
            self.assertEqual(self.files(film), files)

    def test_original_that_contradicts_its_description_gives_no_take(self):
        with self.trio() as (film, run):
            report = self.lire(film)
            for case, change in {
                "durée d'un autre son": {"duration_s": 9},
                "durée trop longue de 21 ms": {"duration_s": 1.021},
                "durée négative": {"duration_s": -17},
                "durée sans valeur": {"duration_s": float("nan")},
                "graine fausse": {"seed": False},
                "graine nulle": {"seed": None},
                "niveau sans valeur": {"lufs": float("nan")},
                "niveau nul": {"lufs": None},
                "niveau en texte": {"gain_db": "3"},
                "limiteur en texte": {"peak_limited": "non"},
                "prononciation nulle": {"spoken": None},
                "débit propre à ce clip": {"speed": 1.9},
                "durée absente": {"duration_s": "à retirer"},
            }.items():
                with self.subTest(description=case):
                    changed = copy.deepcopy(report)
                    changed["clips"][1].update(change)
                    if change.get("duration_s") == "à retirer":
                        del changed["clips"][1]["duration_s"]
                    self.ecrire(film, changed, REPORT)
                    engine = Takes()
                    self.denied(film, run, engine, "voice2.wav")
                    self.assertEqual(engine.said, [])
            # Un original sain revient toujours, même décrit à 20 ms près et avec toutes ses mesures.
            report["clips"][1].update(
                duration_s=1.02,
                source_lufs=-31.5,
                gain_db=12.5,
                peak_limited=True,
                lufs=-19.0,
                true_peak_dbtp=-1.5,
            )
            self.ecrire(film, report, REPORT)
            before = self.outside(film)[REF]
            self.ask(run, Takes())
            self.done(film, "garder", REF, 1)
            self.assertIn("1,000 s", self.done(film, "garder", REF, "original"))
            self.assertEqual((film / REF).read_bytes(), before)
            self.assertEqual(self.lire(film), report)

    def test_original_shorter_than_the_tolerance_still_needs_its_length(self):
        # 15 ms : annoncée nulle, cette durée passerait la tolérance de 20 ms.
        with self.trio() as (film, run):
            (film / REF).unlink()
            base.tone(film / REF, "sine=frequency=900:duration=0.015", "6")
            report = self.lire(film)
            digest = hashlib.sha256((film / REF).read_bytes()).hexdigest()
            report["clips"][1].update(sha256=digest, duration_s=0)
            self.ecrire(film, report, REPORT)
            self.denied(film, run, engine := Takes(), "voice2.wav")
            self.assertEqual(engine.said, [])
            report["clips"][1].update(duration_s=0.015)
            self.ecrire(film, report, REPORT)
            self.ask(run, Takes())

    def test_choice_is_always_explicit_and_exists(self):
        with self.trio() as (film, run):
            self.ask(run, Takes(), count=2)
            before = self.files(film)
            text = self.done(film)
            self.assertIn("Dans le film : original.", text)
            self.refused(film, "garder", REF, 3, reason="prise 3 inconnue")
            self.refused(film, "ecouter", REF, 3, reason="prise 3 inconnue")
            for words in (
                ["garder"],
                ["garder", REF],
                *(["garder", REF, n] for n in "04x"),
            ):
                with (
                    self.subTest(commande=words),
                    contextlib.redirect_stderr(io.StringIO()),
                    self.assertRaises(SystemExit) as seen,
                ):
                    self.order(film, *words)
                self.assertEqual(seen.exception.code, 2)
            self.assertEqual(self.files(film), before)
            self.refused(film, "garder", "scene-1", 1, reason="aucun essai en cours")
            self.refused(film, "clore", "scene-1", reason="aucun essai en cours")

    def repaired(self, film, original):
        """Choix coupé, puis essai ou fiche qui refuse tout : clore ne range rien sans dire comment réparer."""
        asked = film.parent / "coupé"
        for case, change in {
            "essai illisible": lambda f: (f / TRIAL / "essai.json").write_text("{"),
            "film approuvé": lambda f: self.approve(f),
            "clip mis de côté": lambda f: [
                (f / TRIAL / "essai.json").write_text("{"),
                (f / REF).unlink(),
            ],
        }.items():
            with self.subTest(apres_la_coupure=case):
                shutil.rmtree(asked, ignore_errors=True)
                shutil.copytree(film, asked)
                change(asked)
                self.refused(asked, "garder", REF, "original")
                self.refused(asked, "clore", REF, reason="recopier sur le clip")
                # Le geste annoncé suffit : le son que décrit le rapport, puis clore.
                digest = self.entry(asked)["sha256"]
                (found, *_) = (
                    path
                    for path in sorted((asked / "local").rglob("*.wav"))
                    if path.is_file()
                    and hashlib.sha256(path.read_bytes()).hexdigest() == digest
                )
                shutil.copyfile(found, asked / REF)
                self.assertEqual((asked / REF).read_bytes(), original)
                self.done(asked, "clore", REF)

    def approve(self, film):
        fiche = self.lire(film, FICHE)
        fiche["film"]["approval"]["status"] = "REVIEWED"
        self.ecrire(film, fiche)

    def test_choice_killed_between_two_writes_never_loses_the_original(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            old = self.outside(film)
            self.done(film, "garder", REF, 2)
            new = self.outside(film)
            self.done(film, "garder", REF, "original")
            torn = {**old, REF: new[REF]}
            seen, rank = [], 0
            while killed(rank := rank + 1, lambda: self.order(film, "garder", REF, 2)):
                with self.subTest(avant_ecriture=rank):
                    now = self.outside(film)
                    self.assertIn(now, (old, torn, new))
                    self.assertEqual(
                        (film / TRIAL / "original.wav").read_bytes(), old[REF]
                    )
                    seen.append((old, torn, new).index(now))
                    if now == torn:
                        # Le clip est changé, pas le rapport : la recette le voit, clore le refuse.
                        problems, _ = voix.compare(film, self.lire(film, FICHE))
                        self.assertEqual(
                            problems, [f"{REF} : clip remplacé depuis la voix"]
                        )
                        self.assertIn("Aucun son sûr dans le film", self.done(film))
                        self.refused(film, "clore", REF, reason="relancer garder")
                        self.repaired(film, old[REF])
                    # Relancer le choix l'achève ; choisir l'original l'annule.
                    for choice, wanted in ((2, new), ("original", old)):
                        self.done(film, "garder", REF, choice)
                        self.assertEqual(self.outside(film), wanted)
                    # Et l'original revient aussi sans passer par la prise.
                    if now == torn:
                        (film / REF).write_bytes(new[REF])
                        self.done(film, "garder", REF, "original")
                        self.assertEqual(self.outside(film), old)
            # Les trois états ont été rencontrés, dans cet ordre.
            self.assertEqual(seen, sorted(seen))
            self.assertEqual(set(seen), {0, 1, 2})

    def test_choice_that_fails_or_is_interrupted_is_undone(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            old = self.outside(film)
            self.done(film, "garder", REF, 2)
            new = self.outside(film)
            for failure, details in (
                (OSError, (28, "No space left", "voice2.wav")),
                (KeyboardInterrupt, ()),
            ):

                def stop(failure=failure, details=details):
                    raise failure(*details)

                undone = 0
                for rank in range(1, 100):
                    self.done(film, "garder", REF, "original")
                    with Cut.at(rank, stop):
                        code, text = self.order(film, "garder", REF, 2)
                        reached = not Cut.left
                    if not reached:
                        break
                    with self.subTest(panne=failure, ecriture=rank):
                        now = self.outside(film)
                        self.assertIn(now, (old, new))
                        undone += now == old
                        if failure is OSError:
                            # Un refus annoncé est un film inchangé ; un succès, un choix fait.
                            self.assertEqual(now, new if code == 0 else old, text)
                        else:
                            self.assertEqual((code, text[:10]), (1, "Interrompu"))
                        if now == old:
                            aside = film / "local" / "voix-remplacees"
                            self.assertNotIn(
                                [], [list(each.iterdir()) for each in aside.iterdir()]
                            )
                self.assertGreater(undone, 5)

    def test_disk_failure_that_lasts_is_told_and_repaired_by_a_new_choice(self):
        replace = os.replace

        def full(source, target):
            if Path(target).parent == film.resolve() and Path(target).name == REPORT:
                raise OSError(28, "No space left", str(target))
            replace(source, target)

        with self.trio() as (film, run):
            self.ask(run, Takes())
            before = self.outside(film)
            with mock.patch.object(os, "replace", full):
                code, text = self.order(film, "garder", REF, 1)
            self.assertEqual(code, 1, text)
            self.assertIn("disque plein", text)
            # Limite : la panne a aussi empêché de remettre l'ancien clip.
            self.assertNotEqual(self.outside(film), before)
            self.assertIn("Aucun son sûr dans le film", self.done(film))
            self.refused(film, "clore", REF, reason="relancer garder")
            self.done(film, "garder", REF, "original")
            self.assertEqual(self.outside(film), before)

    def test_wrong_state_between_the_request_and_the_choice_is_refused(self):
        def fiche(change):
            def apply(film):
                data = self.lire(film, FICHE)
                change(data)
                self.ecrire(film, data)

            return apply

        def report(change):
            def apply(film):
                data = self.lire(film)
                change(data)
                self.ecrire(film, data, REPORT)

            return apply

        def text(name, old, new):
            def apply(film):
                content = (film / name).read_text()
                assert old in content, old
                (film / name).write_text(content.replace(old, new, 1))

            return apply

        def status(value):
            return fiche(lambda f: f["film"]["approval"].update(status=value))

        def validated(**change):
            return fiche(
                lambda f: f["scenes"][1]["narration"]["voice_settings"].update(change)
            )

        def link(film):
            (film / REF).rename(film / "autre.wav")
            (film / REF).symlink_to("autre.wav")

        def both(*changes):
            return lambda film: [change(film) for change in changes]

        def neighbour(make):
            def apply(film):
                (film / "voice1.wav").unlink()
                make(film / "voice1.wav")
                # Le rapport décrit bien ce que l'on lit sous ce nom : seul le lien est en cause.
                content = (film / REF).read_bytes()
                digest = hashlib.sha256(content).hexdigest()
                report(lambda r: r["clips"][0].update(sha256=digest))(film)

            return apply

        def aside(film):
            (film / REF).rename(film / "a-part.wav")

        def another(film):
            shutil.copyfile(film / TRIAL / "prise-3.wav", film / REF)

        human = validated(voice="enregistrement humain")
        twin = "voice[12].wav est un lien, ou le fichier d'une autre phrase"

        cases = {
            "film rendu": (
                fiche(lambda f: f["film"].update(output_sha256="a" * 64)),
                "film_deja_rendu",
            ),
            "film relu": (status("REVIEWED"), "film_deja_approuve"),
            "film approuvé": (status("APPROVED_FOR_RELEASE"), "film_deja_approuve"),
            "film retiré": (status("REVOKED"), "film_deja_approuve"),
            "accord cité sans statut": (
                fiche(lambda f: f["film"].update(approval={"ref": "accord.md"})),
                "sans statut",
            ),
            "statut écrit deux fois": (
                text(FICHE, '"status": ', '"status": "REVIEWED", "status": '),
                "clé répétée",
            ),
            "film sans forme": (fiche(lambda f: f.update(film=[])), "forme inattendue"),
            "fiche tronquée": (text(FICHE, "}]}", ""), "illisible"),
            "fiche absente": (lambda film: (film / FICHE).unlink(), "absent"),
            "texte changé": (
                fiche(lambda f: f["scenes"][1]["narration"].update(text="Autre.")),
                "texte ou prononciation changés",
            ),
            "lexique changé": (
                lambda film: (film / "prononciation.json").write_text(
                    '{"numéro": "x"}'
                ),
                "texte ou prononciation changés",
            ),
            "lexique illisible": (
                lambda film: (film / "prononciation.json").write_text("{"),
                "lexique_illisible",
            ),
            "prise humaine annoncée": (
                fiche(
                    lambda f: f["scenes"][1]["narration"].update(
                        voice_settings=reglages.HUMAIN
                    )
                ),
                'voice attendu "enregistrement humain"',
            ),
            "autre voix validée": (
                validated(voice="am_adam"),
                'voice attendu "am_adam"',
            ),
            "autre débit validé": (validated(speed=1.3), "speed attendu 1.3"),
            "même voix écrite autrement": (
                validated(voice="FF_Siwis"),
                'voice attendu "FF_Siwis"',
            ),
            "réglage que le rapport ne donne pas": (
                validated(engine="kokoro"),
                'engine attendu "kokoro"',
            ),
            "voix validée sans forme": (
                fiche(
                    lambda f: f["scenes"][1]["narration"].update(voice_settings=None)
                ),
                "forme inattendue",
            ),
            "prise humaine posée à la main": (
                lambda film: (film / REF).write_bytes(b"prise humaine"),
                "humaine",
            ),
            "clip remplacé par un lien": (link, f"{REF} est un lien"),
            "voisin qui est un lien vers le clip": (
                neighbour(lambda path: path.symlink_to(REF)),
                twin,
            ),
            "voisin qui est un lien sans cible": (
                neighbour(lambda path: path.symlink_to("absent.wav")),
                twin,
            ),
            "voisin qui est le même fichier": (
                neighbour(lambda path: os.link(path.parent / REF, path)),
                twin,
            ),
            "autre voix dans le rapport": (
                report(lambda r: r.update(voice="am_adam")),
                "autre_voix_ou_reglage:voice",
            ),
            "réglage propre au clip": (
                report(lambda r: r["clips"][1].update(voice="am_adam")),
                "description|propres réglages",
            ),
            "clip décrit deux fois": (
                report(lambda r: r["clips"].append(dict(r["clips"][1]))),
                "rapport de voix abîmé",
            ),
            "clip non décrit": (
                report(lambda r: r["clips"].pop(1)),
                "rapport de voix abîmé",
            ),
            "entrée sans nom ailleurs": (
                report(lambda r: r["clips"][0].update(audio_ref=3)),
                "rapport de voix abîmé",
            ),
            "entrée nulle ailleurs": (
                report(lambda r: r["clips"].append(None)),
                "forme inattendue",
            ),
            "liste des clips nulle": (
                report(lambda r: r.update(clips=None)),
                "forme inattendue",
            ),
            "empreinte écrite deux fois": (
                text(REPORT, '"sha256": ', '"sha256": "", "sha256": '),
                "clé répétée",
            ),
            "rapport absent": (lambda film: (film / REPORT).unlink(), "absent"),
        }
        later = {
            "description changée": (
                report(lambda r: r["clips"][1].update(duration_s=9)),
                "la description de voice2.wav a changé",
            ),
            "phrase retirée": (fiche(lambda f: f["scenes"].pop(1)), "cible inconnue"),
            "prise humaine annoncée, clip mis de côté": (
                both(human, aside),
                'voice attendu "enregistrement humain"',
            ),
            "prise humaine annoncée, autre son de l'essai": (
                both(human, another),
                'voice attendu "enregistrement humain"',
            ),
            "autre voix validée, clip mis de côté": (
                both(validated(voice="am_adam"), aside),
                'voice attendu "am_adam"',
            ),
            "autre débit validé, autre son de l'essai": (
                both(validated(speed=1.9), another),
                "speed attendu 1.9",
            ),
        }
        with self.trio() as (film, run):
            bare = film.parent / "avant"
            shutil.copytree(film, bare)
            self.ask(run, Takes())
            asked = film.parent / "demandé"
            shutil.copytree(film, asked)
            self.done(asked, "garder", REF, 1)
            for case, (change, reason) in {**cases, **later}.items():
                with self.subTest(entre_la_demande_et_le_choix=case):
                    shutil.rmtree(film)
                    shutil.copytree(asked, film)
                    change(film)
                    self.refused(film, "garder", REF, 2, reason=reason)
                    self.refused(film, "garder", REF, "original", reason=reason)
            for case, (change, reason) in cases.items():
                with self.subTest(avant_la_demande=case):
                    shutil.rmtree(film)
                    shutil.copytree(bare, film)
                    change(film)
                    engine = Takes()
                    self.denied(film, run, engine, reason)
                    self.assertEqual(engine.said, [])

    def test_agreement_without_a_status_does_not_stop_a_correction(self):
        with self.trio() as (film, run):
            fiche = self.lire(film, FICHE)
            fiche["film"]["approval"] = {"ref": "accord.md"}
            self.ecrire(film, fiche)
            self.rewrite(film, 1, "Seconde autre.")
            run(voice := corriger.Voice(), redo=True)
            self.assertEqual(voice.said, ["Seconde autre."])

    def test_report_without_the_fingerprint_of_the_clip_gives_no_take(self):
        with self.trio() as (film, run):
            report = self.lire(film)
            for digest in (None, "", "abc", "0" * 64):
                with self.subTest(empreinte=digest):
                    changed = copy.deepcopy(report)
                    changed["clips"][1]["sha256"] = digest
                    self.ecrire(film, changed, REPORT)
                    self.denied(film, run, Takes(), "n'est pas le son que décrit")
            (film / REF).unlink()
            self.ecrire(film, report, REPORT)
            self.denied(film, run, Takes(), "n'est pas le son que décrit")
            # Les mêmes chiffres en majuscules sont la même empreinte.
            shutil.copyfile(film / "voice1.wav", film / REF)
            digest = hashlib.sha256((film / REF).read_bytes()).hexdigest()
            report["clips"][1]["sha256"] = digest.upper()
            self.ecrire(film, report, REPORT)
            before = self.outside(film)
            self.ask(run, Takes())
            self.done(film, "garder", REF, 1)
            self.done(film, "garder", REF, "original")
            self.assertEqual((film / REF).read_bytes(), before[REF])
            self.assertEqual(self.lire(film), report)

    def test_sound_set_aside_by_hand_leaves_room_for_the_original(self):
        with self.trio() as (film, run):
            before = self.outside(film)
            self.ask(run, Takes())
            self.done(film, "garder", REF, 1)
            (film / REF).write_bytes(b"prise humaine")
            self.refused(film, "garder", REF, "original", reason="le sortir du film")
            (film / REF).rename(film / "ma-prise.wav")
            self.assertIn("Aucun son sûr dans le film", self.done(film))
            self.refused(film, "clore", REF, reason="relancer garder")
            self.done(film, "garder", REF, "original")
            self.assertEqual((film / "ma-prise.wav").read_bytes(), b"prise humaine")
            (film / "ma-prise.wav").unlink()
            self.assertEqual(self.outside(film), before)

    def test_contradictory_trial_is_refused_as_a_whole(self):
        def sounds(rank, **change):
            return lambda trial: trial["sounds"][rank].update(change)

        def drop(rank, key):
            return lambda trial: trial["sounds"][rank].pop(key)

        cases = {
            "clé inconnue": lambda t: t.update(note="x"),
            "réglages absents": lambda t: t.pop("settings"),
            "réglages sans forme": lambda t: t.update(settings=["x"]),
            "autre voix": lambda t: t["settings"].update(voice="am_adam"),
            "original seul": lambda t: t.update(sounds=t["sounds"][:1]),
            "aucun son": lambda t: t.update(sounds=[]),
            "quatre prises": lambda t: t["sounds"].append(t["sounds"][1]),
            "sons sans forme": lambda t: t.update(sounds={"a": 1, "b": 2}),
            "son nul": lambda t: t["sounds"].__setitem__(2, None),
            "prise d'un autre clip": sounds(3, audio_ref="voice1.wav"),
            "essai d'un autre clip": lambda t: [
                s.update(audio_ref="voice1.wav") for s in t["sounds"]
            ],
            "prise d'un autre texte": sounds(3, text="Autre."),
            "prise prononcée autrement": sounds(3, spoken="Autre."),
            "original d'un autre texte": sounds(0, text="Autre."),
            "voix propre à une prise": sounds(3, voice="am_adam"),
            "voix propre à l'original": sounds(0, voice="am_adam"),
            "empreinte tronquée": sounds(3, sha256="abc"),
            "empreinte nulle de l'original": sounds(0, sha256=None),
            "prononciation nulle": sounds(3, spoken=None),
            "prononciation nulle partout": lambda t: [
                s.update(spoken=None) for s in t["sounds"]
            ],
            "graine négative": sounds(3, seed=-7),
            "graine nulle": sounds(3, seed=0),
            "graine au-delà du tirage": sounds(3, seed=1_000_000),
            "graine répétée": lambda t: t["sounds"][3].update(
                seed=t["sounds"][2]["seed"]
            ),
            "graine de l'original répétée": lambda t: t["sounds"][0].update(
                seed=t["sounds"][2]["seed"]
            ),
            "graine fausse de l'original": sounds(0, seed=False),
            "durée négative de l'original": sounds(0, duration_s=-17),
            "durée sans valeur de l'original": sounds(0, duration_s=float("nan")),
            "niveau sans valeur de l'original": sounds(0, lufs=float("-inf")),
            "niveau en texte d'une prise": sounds(3, gain_db="3"),
            "limiteur en nombre": sounds(3, peak_limited=1),
            "débit propre à une prise": sounds(3, speed=1.9),
            "texte absent partout": lambda t: [s.pop("text") for s in t["sounds"]],
            "texte en liste partout": lambda t: [
                s.update(text=["x"]) for s in t["sounds"]
            ],
            "autre clip, original seul": sounds(0, audio_ref="voice1.wav"),
            "clip non nommé partout": lambda t: [
                s.pop("audio_ref") for s in t["sounds"]
            ],
            "graine absente, original tiré lui aussi": lambda t: [
                t["sounds"][0].update(seed=7),
                t["sounds"][3].pop("seed"),
            ],
            "graine absente": drop(3, "seed"),
            "graine vraie": sounds(3, seed=True),
            "graine en texte": sounds(3, seed="7"),
            "graine à virgule": sounds(3, seed=7.5),
            "durée absente": drop(3, "duration_s"),
            "durée en texte": sounds(3, duration_s="1.0"),
            "durée vraie": sounds(3, duration_s=True),
            "durée nulle": sounds(3, duration_s=0),
            "durée sans valeur": sounds(3, duration_s=float("nan")),
            "durée infinie": sounds(3, duration_s=float("inf")),
            "durée démesurée": sounds(3, duration_s=10**400),
        }

        def raw(old, new):
            def apply(film):
                path = film / TRIAL / "essai.json"
                content = path.read_text()
                assert old in content, old
                path.write_text(content.replace(old, new, 1))

            return apply

        changes = {
            case: lambda film, change=change: self.trial(film, change)
            for case, change in cases.items()
        }
        changes |= {
            "clé écrite deux fois": raw('"sounds":', '"sounds": [], "sounds":'),
            "graine écrite deux fois": raw('"seed":', '"seed": 1, "seed":'),
            "essai tronqué": raw("]\n}", ""),
            "essai imbriqué sans fin": lambda film: (
                film / TRIAL / "essai.json"
            ).write_text("[" * 200_000),
            "essai sans forme": lambda film: (film / TRIAL / "essai.json").write_text(
                "[]"
            ),
            "essai absent": lambda film: (film / TRIAL / "essai.json").unlink(),
        }
        with self.trio() as (film, run):
            self.ask(run, Takes())
            self.done(film, "garder", REF, 1)
            asked = film.parent / "demandé"
            shutil.copytree(film, asked)
            for case, change in changes.items():
                with self.subTest(essai=case):
                    shutil.rmtree(film)
                    shutil.copytree(asked, film)
                    change(film)
                    for choice in (2, "original"):
                        # Seule la voix du film n'est pas comparée à l'écoute : les sons sont intacts.
                        if case != "autre voix":
                            self.refused(
                                film, "ecouter", REF, choice, reason="essai.json"
                            )
                        text = self.refused(film, "garder", REF, choice)
                        self.assertRegex(
                            text, "essai.json|description|autre_voix_ou_reglage:voice"
                        )
                    before = self.outside(film)
                    self.assertNotIn("Dans le film", self.order(film)[1])
                    self.done(film, "clore", REF)
                    self.assertEqual(self.outside(film), before)
                    self.assertFalse((film / TRIAL).exists())

    def test_damaged_trial_does_not_hide_the_others(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            self.ask(run, Takes(), target="scene-3")
            (film / TRIAL / "essai.json").write_text("{")
            code, text = self.order(film)
            self.assertEqual(code, 1)
            self.assertIn("Essai illisible sur voice2.wav", text)
            self.assertIn("Essai en cours sur voice3.wav", text)

    def test_take_changed_on_the_disk_is_refused_alone(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            folder, before = film / TRIAL, self.outside(film)
            (folder / "prise-2.wav").write_bytes((folder / "prise-3.wav").read_bytes())
            (folder / "prise-3.wav").unlink()
            text = self.done(film)
            for rank in (2, 3):
                self.assertRegex(text, f"Prise {rank} : .*ne peut pas être gardé")
                self.refused(film, "garder", REF, rank, reason=f"prise-{rank}.wav")
                self.refused(film, "ecouter", REF, rank, reason=f"prise-{rank}.wav")
            self.done(film, "garder", REF, 1)
            (folder / "original.wav").write_bytes(b"autre")
            self.refused(film, "garder", REF, "original", reason="original.wav")
            # L'original reste dans les sons remplacés, avec son rapport.
            (aside,) = (film / "local" / "voix-remplacees").iterdir()
            self.assertEqual((aside / REF).read_bytes(), before[REF])

    def test_take_that_is_not_a_sound_is_refused_when_the_trial_is_opened(self):
        with self.trio() as (film, run):
            self.ask(run, Takes(EQUAL, LONG), count=2)
            for empty_track in (False, True):
                with self.subTest(piste_audio_vide=empty_track):
                    content = video(film.parent, empty_track)
                    (film / TRIAL / "prise-1.wav").write_bytes(content)
                    digest = hashlib.sha256(content).hexdigest()
                    self.trial(
                        film,
                        lambda t, digest=digest: t["sounds"][1].update(sha256=digest),
                    )
                    self.assertRegex(
                        self.done(film),
                        "Prise 1 : .*ne peut pas être gardé.*aucun son lisible",
                    )
                    for command in ("ecouter", "garder"):
                        self.refused(film, command, REF, 1, reason="aucun son lisible")
            self.done(film, "garder", REF, 2)
            self.done(film, "garder", REF, "original")

    def test_trial_damaged_while_it_is_written_is_never_deposited(self):
        self.possible()
        prises = importlib.import_module("prises")
        for case, change in {
            "prononciation nulle partout": {"spoken": None},
            "essai d'un autre clip": {"audio_ref": "voice1.wav"},
        }.items():
            with self.subTest(essai=case), self.trio() as (film, run):
                written = SimpleNamespace(**vars(json))

                def damaged(data, change=change, **options):
                    for made in data["sounds"]:
                        made.update(change)
                    return json.dumps(data, **options)

                written.dumps = damaged
                with mock.patch.object(prises, "json", written):
                    self.denied(film, run, Takes(), "essai.json de voice2.wav")

    def test_sound_changed_while_it_is_copied_is_never_deposited(self):
        copied = shutil.copyfile

        def damaged(source, target):
            copied(source, target)
            copied(other, target)

        with self.trio() as (film, run):
            other = self.stranger(film.parent / "autre.wav")
            self.possible(lambda: run(Takes(), redo=True))
            with mock.patch.object(shutil, "copyfile", damaged):
                self.denied(film, run, engine := Takes(), "original.wav|a changé")
            self.assertEqual(engine.said, [])
            self.ask(run, Takes())
            for choice, name in ((3, "prise-3.wav"), ("original", "original.wav")):
                with mock.patch.object(shutil, "copyfile", damaged):
                    self.refused(film, "garder", REF, choice, reason=name)

    def test_unknown_sound_described_by_a_changed_trial_is_protected(self):
        # Une prise humaine est dans le film ; son empreinte n'est recopiée que dans essai.json.
        with self.trio() as (film, run):
            self.ask(run, Takes())
            self.stranger(film / REF)
            digest = hashlib.sha256((film / REF).read_bytes()).hexdigest()
            self.trial(film, lambda t: t["sounds"][3].update(sha256=digest))
            for choice in (1, "original"):
                self.refused(film, "garder", REF, choice, reason="prise humaine")
            self.assertRegex(self.done(film), "Aucun choix possible : .*prise humaine")

    def test_sound_is_never_given_the_name_of_another(self):
        # Prise 1 dans le film ; chaque changement décale les entrées par rapport aux fichiers.
        with self.trio() as (film, run):
            original = (film / REF).read_bytes()
            self.ask(run, Takes())
            self.done(film, "garder", REF, 1)
            model = film.parent / "modele-de-film"
            shutil.copytree(film, model)
            for case, change, back in (
                ("original retiré", lambda s: s.pop(0), False),
                (
                    "prise 1 citée deux fois",
                    lambda s: s.insert(2, s.pop(3) and s[1]),
                    False,
                ),
                (
                    "original cité deux fois",
                    lambda s: s.insert(0, s.pop(3) and s[0]),
                    False,
                ),
                ("prises échangées", lambda s: s.insert(1, s.pop(2)), False),
                ("prises 2 et 3 échangées", lambda s: s.insert(2, s.pop(3)), True),
                (
                    "original à la fin",
                    lambda s: s.append({**s.pop(0), "seed": 1}),
                    False,
                ),
            ):
                with self.subTest(entrees=case):
                    shutil.rmtree(film)
                    shutil.copytree(model, film)
                    self.trial(film, lambda t, change=change: change(t["sounds"]))
                    for line in self.order(film)[1].splitlines():
                        if (
                            line.startswith("Dans le film : ")
                            and "impossible" not in line
                        ):
                            self.assertEqual(line, "Dans le film : prise 1.")
                    if back:
                        self.done(film, "garder", REF, "original")
                        self.assertEqual((film / REF).read_bytes(), original)
                    else:
                        self.refused(film, "garder", REF, "original")
            # La copie de la prise en place a disparu : ce son est peut-être le dernier, il est protégé.
            shutil.rmtree(film)
            shutil.copytree(model, film)
            (film / TRIAL / "prise-1.wav").unlink()
            self.assertRegex(self.done(film), "Prise 1 : .*ne peut pas être gardé")
            self.refused(film, "garder", REF, 1)
            for choice in (2, "original"):
                self.refused(film, "garder", REF, choice, reason="le sortir du film")
            (film / REF).rename(film / "a-part.wav")
            self.done(film, "garder", REF, "original")
            self.assertEqual((film / REF).read_bytes(), original)

    def test_slot_without_sense_does_not_turn_a_choice_into_a_failure(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            fiche = self.lire(film, FICHE)
            for rank, slot in enumerate((10**400, float("nan"), "x", None, 0, True)):
                with self.subTest(creneau=str(slot)[:8]):
                    fiche["scenes"][1]["narration"]["duration_s"] = slot
                    self.ecrire(film, fiche)
                    text = self.done(film, "garder", REF, 1 + rank % 2)
                    self.assertNotIn("créneau", text)

    def test_take_that_lies_about_its_length_is_refused(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            for told, kept in (
                (1.321, False),
                (1.279, False),
                (1.319, True),
                (1.32, True),
                (1.28, True),
            ):
                with self.subTest(duree=told):
                    self.trial(
                        film,
                        lambda t, told=told: t["sounds"][2].update(duration_s=told),
                    )
                    if kept:
                        self.done(film, "garder", REF, 2)
                        self.done(film, "garder", REF, "original")
                    else:
                        self.refused(film, "garder", REF, 2, reason="durée")

    def test_correction_and_kept_take_live_together(self):
        with self.trio() as (film, run):
            engine = Takes()
            self.ask(run, engine)
            self.done(film, "garder", REF, 1)
            kept, described = (film / REF).read_bytes(), self.entry(film)
            # Une autre phrase corrigée laisse la prise gardée, sa graine et son essai.
            self.rewrite(film, 0, "Première autre.")
            run(corriger.Voice(), redo=True)
            self.assertEqual((film / REF).read_bytes(), kept)
            self.assertEqual(self.entry(film), described)
            self.assertIn("Dans le film : prise 1.", self.done(film))
            # Limite : la phrase reprise, corrigée à son tour, revient à la graine du film.
            fiche = self.lire(film, FICHE)
            fiche["scenes"][1]["narration"]["voice_settings"]["seed"] = engine.seeds[0]
            self.ecrire(film, fiche)
            self.attend(film, "PASS")
            self.rewrite(film, 1, "Seconde autre.")
            self.refused(film, "garder", REF, 2, reason="utiliser --corriger")
            run(corriger.Voice(), redo=True)
            self.assertNotIn("seed", self.entry(film))
            self.attend(film, "FAIL", f"scene-2 : seed attendu {engine.seeds[0]}")
            self.refused(film, "garder", REF, "original", reason="clore cet essai")

    def test_unusual_clip_name_goes_through_the_whole_path(self):
        name = "%d %s Été {2} 'x' " + "n" * 200 + ".wav"
        with self.trio() as (film, run):
            fiche, report = self.lire(film, FICHE), self.lire(film)
            fiche["scenes"][1]["narration"]["audio_ref"] = name
            report["clips"][1]["audio_ref"] = name
            self.ecrire(film, fiche)
            self.ecrire(film, report, REPORT)
            (film / REF).rename(film / name)
            before = self.outside(film)
            self.ask(run, Takes(), target=name)
            self.done(film, "garder", name, 2)
            self.assertIn("Dans le film : prise 2.", self.done(film))
            self.done(film, "garder", name, "original")
            self.assertEqual(
                {**self.outside(film), REPORT: self.lire(film)},
                {**before, REPORT: report},
            )
            self.done(film, "clore", name)
            self.assertIn("Aucun essai en cours", self.done(film))

    def test_terminal_without_accents_does_not_turn_a_choice_into_a_failure(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            done = subprocess.run(
                [sys.executable, "-B", "prises.py", str(film), "garder", REF, "1"],
                cwd=CHAIN,
                env={**os.environ, "PYTHONIOENCODING": "ascii"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual((done.returncode, done.stderr), (0, ""))
            self.assertIn("Dans le film : prise 1", done.stdout)
            self.assertIn("Dans le film : prise 1.", self.done(film))

    def test_limits_that_are_written_in_the_readme(self):
        with self.trio() as (film, run):
            # Un MP4 présent dont la fiche ne porte pas l'empreinte ne protège pas le brouillon.
            (film / "film.mp4").write_bytes(b"film")
            # Une prise humaine que le rapport décrit comme une synthèse passe pour elle.
            (film / REF).write_bytes((film / "voice1.wav").read_bytes())
            report = self.lire(film)
            digest = hashlib.sha256((film / REF).read_bytes()).hexdigest()
            report["clips"][1]["sha256"] = digest
            self.ecrire(film, report, REPORT)
            before = self.outside(film)
            self.ask(run, Takes())
            # Une graine récrite à la main est crue : rien, dans un son, ne la dit.
            self.trial(film, lambda t: t["sounds"][1].update(seed=42))
            self.assertIn("graine 42", self.done(film))
            self.done(film, "garder", REF, 1)
            self.assertEqual(self.entry(film)["seed"], 42)
            self.assertEqual((film / "film.mp4").read_bytes(), b"film")
            self.done(film, "garder", REF, "original")
            self.assertEqual((film / REF).read_bytes(), before[REF])

    def test_trial_of_a_sentence_that_left_the_fiche_is_told(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            self.ask(run, Takes(), target="scene-3", count=1)
            fiche = self.lire(film, FICHE)
            removed = fiche["scenes"].pop(1)
            self.ecrire(film, fiche)
            text = self.done(film)
            self.assertIn(f"Essai orphelin : la fiche ne cite plus {REF}", text)
            self.assertIn(TRIAL, text)
            self.assertIn("Essai en cours sur voice3.wav", text)
            self.assertEqual(text.count("orphelin"), 1)
            self.refused(film, "clore", REF, reason="cible inconnue")
            # Les deux gestes annoncés : remettre la phrase, ou ranger le dossier à la main.
            fiche["scenes"].insert(1, removed)
            self.ecrire(film, fiche)
            self.assertNotIn("orphelin", self.done(film))
            fiche["scenes"].pop(1)
            self.ecrire(film, fiche)
            (film / TRIAL).rename(film.parent / "rangé")
            self.assertNotIn("orphelin", self.done(film))


class CloseTests(TakesCase):
    """Abandonner ou finir : l'essai est rangé entier, le film garde le son en place."""

    def test_closing_changes_nothing_in_the_film_and_erases_nothing(self):
        with self.trio() as (film, run):
            prises, draws = importlib.import_module("prises"), mock.Mock()
            draws.return_value.sample.side_effect = [[42, 43, 44], [42, 45, 46]]
            self.enterContext(mock.patch.object(prises, "SystemRandom", draws))
            first = Takes()
            self.ask(run, first)
            before = self.files(film)
            self.assertIn(
                "Dans le film : original.", self.done(film, "clore", "scene-2")
            )
            (shelf,) = (film / "local" / "prises-closes").iterdir()
            moved = f"local/prises-closes/{shelf.name}/{REF}"
            self.assertEqual(
                self.files(film),
                {
                    name.replace(TRIAL, moved): content
                    for name, content in before.items()
                },
            )
            self.assertIn("Aucun essai en cours", self.done(film))
            self.refused(film, "garder", REF, 1, reason="aucun essai en cours")
            # Un nouvel essai tire de nouveau, sans relire l'essai clos : 42 peut revenir.
            second = Takes()
            self.ask(run, second)
            self.assertEqual(first.seeds, [42, 43, 44])
            self.assertEqual(second.seeds, [42, 45, 46])

    def test_closing_after_a_choice_keeps_the_chosen_take(self):
        with self.trio() as (film, run):
            old = self.outside(film)
            self.ask(run, Takes())
            self.done(film, "garder", REF, 2)
            new = self.outside(film)
            self.assertIn("Dans le film : prise 2.", self.done(film, "clore", REF))
            self.assertEqual(self.outside(film), new)
            # Un essai remis à sa place est de nouveau ouvert : l'original revient encore.
            (shelf,) = (film / "local" / "prises-closes").iterdir()
            (shelf / REF).rename(film / TRIAL)
            self.done(film, "garder", REF, "original")
            self.assertEqual(self.outside(film), old)

    def test_new_request_starts_from_the_take_kept_before(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            self.done(film, "garder", REF, 2)
            self.done(film, "clore", REF)
            kept = self.outside(film)
            self.ask(run, Takes(SHORT), count=1)
            self.done(film, "garder", REF, 1)
            self.done(film, "garder", REF, "original")
            self.assertEqual(self.outside(film), kept)

    def test_closing_is_allowed_when_the_choice_is_not(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            (film / REF).write_bytes(b"prise humaine")
            fiche = self.lire(film, FICHE)
            fiche["film"]["output_sha256"] = "a" * 64
            self.ecrire(film, fiche)
            self.assertIn("Aucun choix possible : film_deja_rendu", self.done(film))
            before = self.outside(film)
            self.assertIn("ce qui s'y trouvait", self.done(film, "clore", REF))
            self.assertEqual(self.outside(film), before)

    def test_unreadable_trial_closes_only_if_the_clip_is_the_reported_one(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            sound = (film / REF).read_bytes()
            (film / TRIAL / "essai.json").write_text("{")
            (film / REF).write_bytes(b"prise humaine")
            self.refused(film, "clore", REF, reason="recopier sur le clip")
            (film / REF).write_bytes(sound)
            report = self.lire(film)
            for case, change in (
                ("sans empreinte", lambda clips: clips[1].pop("sha256")),
                ("décrit deux fois", lambda clips: clips.append(clips[1])),
                ("non décrit", lambda clips: clips.pop(1)),
            ):
                with self.subTest(rapport=case):
                    changed = copy.deepcopy(report)
                    change(changed["clips"])
                    self.ecrire(film, changed, REPORT)
                    self.refused(film, "clore", REF, reason="recopier sur le clip")
            # Ni empreinte ni clip : deux manques ne font pas un accord.
            changed = copy.deepcopy(report)
            del changed["clips"][1]["sha256"]
            self.ecrire(film, changed, REPORT)
            (film / REF).unlink()
            self.refused(film, "clore", REF, reason="recopier sur le clip")
            (film / REF).write_bytes(sound)
            (film / REPORT).unlink()
            self.refused(film, "clore", REF, reason=f"{REPORT} absent")
            self.ecrire(film, report, REPORT)
            before = self.outside(film)
            self.assertIn("ce qui s'y trouvait", self.done(film, "clore", REF))
            self.assertEqual(self.outside(film), before)

    def test_closing_killed_before_any_of_its_writes_keeps_the_trial(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            before, trial, rank = self.outside(film), self.files(film / TRIAL), 0
            while killed(rank := rank + 1, lambda: self.order(film, "clore", REF)):
                with self.subTest(avant_ecriture=rank):
                    self.assertEqual(self.outside(film), before)
                    self.assertEqual(self.files(film / TRIAL), trial)
            self.assertGreater(rank, 2)
            self.assertFalse((film / TRIAL).exists())


class ListenTests(TakesCase):
    """Écouter : l'ordre des sons confiés à afplay. Rien n'est joué ici."""

    def played(self, film, *words, codes=()):
        real, heard, left = subprocess.run, [], [*codes, 0, 0, 0]

        def player(command, **options):
            if command[0] != "afplay":
                return real(command, **options)
            heard.append(str(Path(command[1]).relative_to(film.resolve())))
            return SimpleNamespace(returncode=left.pop(0))

        with mock.patch("subprocess.run", player):
            code, text = self.order(film, "ecouter", *words)
        return code, text, heard

    def test_take_is_heard_alone_then_between_its_neighbours(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            for target in ("scene-1", "scene-3"):
                self.ask(run, Takes(), target=target, count=1)
            before = self.files(film)
            first, last = "voice1.wav", "voice3.wav"
            for words, wanted in (
                ((REF, 2), [f"{TRIAL}/prise-2.wav"]),
                ((REF, "original"), [f"{TRIAL}/original.wav"]),
                ((REF, 3, "--voisines"), [first, f"{TRIAL}/prise-3.wav", last]),
                (
                    ("scene-1", 1, "--voisines"),
                    ["local/prises/voice1.wav/prise-1.wav", REF],
                ),
                (
                    ("scene-3", 1, "--voisines"),
                    [REF, "local/prises/voice3.wav/prise-1.wav"],
                ),
            ):
                with self.subTest(commande=words):
                    code, text, names = self.played(film, *words)
                    self.assertEqual((code, names), (0, wanted), text)
            self.assertIn("Joué : voice2.wav, prise 1.", text)
            self.assertEqual(self.files(film), before)

    def test_sound_that_cannot_be_heard_is_told(self):
        with self.trio() as (film, run):
            self.ask(run, Takes())
            code, text, names = self.played(film, REF, 1, "--voisines", codes=(0, 1))
            self.assertEqual((code, len(names)), (1, 2))
            self.assertIn("lecture de prise-1.wav non terminée", text)
            (film / "voice3.wav").unlink()
            code, text, names = self.played(film, REF, 1, "--voisines")
            self.assertEqual((code, names), (1, []))
            self.assertIn("voice3.wav absent, rien n'est joué", text)
            self.assertEqual(self.played(film, REF, 1)[0], 0)
            real = subprocess.run

            def missing(command, **options):
                if command[0] == "afplay":
                    raise FileNotFoundError(2, "x", "afplay")
                return real(command, **options)

            with mock.patch("subprocess.run", missing):
                self.refused(film, "ecouter", REF, 1, reason="afplay")


class CueTests(TakesCase):
    """Après le choix, les outils existants reposent les repères et signalent ce qui est à arbitrer."""

    def checks(self, film):
        rows = check.check_data(self.lire(film, FICHE), film)
        return {row["check"]: (row["status"], row["detail"]) for row in rows}

    def tool(self, module, film):
        with (
            mock.patch.object(sys, "argv", ["x", str(film / FICHE)]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(module.main(), 0)

    def test_longer_take_moves_the_cues_and_names_the_gesture_left_behind(self):
        with self.trio() as (film, run):
            fiche = self.lire(film, FICHE)
            fiche["capture"]["events_ref"] = "capture-events.json"
            self.ecrire(film, fiche)
            # Repères posés avec les réglages par défaut : phrases à 1,8, 4,0 et 6,2 s.
            dates = {"clic": (2.0, 4.2, 6.4), "resultat": (2.5, 4.7, 6.9)}
            events = [
                {"name": f"{name}_{rank}", "script_s": at}
                for name, times in dates.items()
                for rank, at in enumerate(times, 1)
            ]
            seen = {f"cle_{rank}": True for rank in (1, 2, 3)}
            self.ecrire(
                film, {"events": events, "observed": seen}, "capture-events.json"
            )
            generated = (
                "timeline",
                "texts",
                "captions",
                "composition",
                "measured_audio",
            )
            self.tool(cues, film)
            self.tool(build, film)
            sound, before = self.checks(film), self.outside(film)
            for name in (*generated, "gestures"):
                self.assertEqual(sound[name][0], "PASS", sound[name])
            self.ask(run, Takes((2.0, 300)), count=1)
            self.done(film, "garder", REF, 1)
            # Sans reposer les repères, la fiche est en échec : rien ne passe en silence.
            self.assertEqual(
                self.checks(film)["measured_audio"],
                ("FAIL", f"{REF} : durée réelle 2.000 s, créneau 1.0 s"),
            )
            self.tool(cues, film)
            self.tool(build, film)
            after = self.checks(film)
            for name in generated:
                self.assertEqual(after[name][0], "PASS", after[name])
            starts = [
                s["narration"]["start_s"] for s in self.lire(film, FICHE)["scenes"]
            ]
            self.assertEqual(starts, [1.8, 4.0, 7.2])
            # La capture, elle, n'a pas bougé : à l'auteur de la refaire ou de choisir une autre prise.
            self.assertEqual(
                after["gestures"],
                (
                    "FAIL",
                    "scene-3 : résultat à 6.9 s, hors du sous-titre qui l'annonce",
                ),
            )
            self.done(film, "garder", REF, "original")
            self.tool(cues, film)
            self.tool(build, film)
            self.assertEqual(self.outside(film), before)


if __name__ == "__main__":
    unittest.main()
