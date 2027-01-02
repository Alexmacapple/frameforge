"""Voix et réglages validés par l'auteur : la recette nomme chaque scène qui s'en écarte (issue 134).

Les clips et leur rapport sortent des trois synthèses, avec de faux moteurs. Il n'y a pas de MP4 : la
recette joue ses contrôles de fiche et de voix, et rend les autres UNVERIFIED.

Aucune tolérance : un réglage est un texte ou un nombre écrit, pas une mesure. 1 et 1.0 sont le même
nombre. Un mot écrit autrement (majuscules, espaces, accents décomposés) n'est ni accepté ni refusé.
"""

import contextlib
import hashlib
import importlib
import json
import sys
import unicodedata
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
recette = importlib.import_module("recette")
corriger = importlib.import_module("test_corriger_narration")
scene = importlib.import_module("test_recette").scene
base = corriger.base
REPORT = corriger.REPORT
# Écrits ici en toutes lettres, comme le ferait un auteur, et non lus dans les outils de synthèse.
VALIDES = {
    "kokoro": {"voice": "ff_siwis", "lang": "f", "speed": 1.2, "seed": 20261123},
    "libra": {
        "engine": "libra-tts",
        "code_commit": "2642632179db91866041ba1a90d0988705217a09",
        "model": "Ekam/Libra-TTS",
        "model_revision": "a29b9e64155bffd08966f180502ca412cb358c92",
        "voice": "nina",
        "lang": "fr",
        "seed": 0,
        "target_lufs": -23.0,
    },
    "qwen": {
        "engine": "qwen3-tts",
        "model": "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
        "model_revision": "fd4b254389122332181a7c3db7f27e918eec64e3",
        "voice": "moi",
        "voice_sha256": hashlib.sha256(b"voix").hexdigest(),
        "lang": "french",
        "seed": 0,
        "target_lufs": -23.0,
        "final_silence_s": 0.2,
    },
}
HUMAIN = {"voice": "enregistrement humain"}


def fiche(*reglages):
    """Fiche de brouillon complète, une scène par jeu de réglages ; None : aucune voix validée."""
    scenes = []
    for rang, (texte, voix) in enumerate(zip(base.SENTENCES, reglages), 1):
        scenes.append(scene(rang, 3.0 * rang))
        scenes[-1]["narration"]["text"] = texte
        if voix is not None:
            scenes[-1]["narration"]["voice_settings"] = dict(voix)
    return {
        "manifest_version": 1,
        "pins_ref": "input-pins.json",
        "film": {
            "id": "essai",
            "duration_s": 9,
            "composition_ref": "index.html",
            "transcript_ref": "transcript.txt",
            "caption_refs": ["captions.srt", "captions.vtt"],
            "output_ref": "film.mp4",
            "output_sha256": None,
            "inputs_sha256": None,
            "approval": {"status": "DRAFT", "ref": None},
            "open_checks": [],
        },
        "source": {
            "ref": "page.html",
            "sha256": "0" * 64,
            "authorization": "Page d'essai.",
            "captured_on": "2027-01-01",
        },
        "capture": {"media_ref": "capture.mp4", "events_ref": None},
        "scenes": scenes,
    }


class ReglagesCase(corriger.Case):
    @contextlib.contextmanager
    def dit(self, nom, *reglages):
        """Film dont la fiche porte la voix validée, puis dont les phrases sont synthétisées."""
        with self.film(nom) as (film, run):
            self.ecrire(film, fiche(*(reglages or [VALIDES[nom]] * 2)))
            run(corriger.Voice())
            yield film, run

    @staticmethod
    def ecrire(film, contenu, nom="provenance-manifest.json"):
        (film / nom).write_text(json.dumps(contenu, ensure_ascii=False))

    @staticmethod
    def lire(film, nom=REPORT):
        return json.loads((film / nom).read_text())

    def juger(self, film):
        """Joue la recette ; rend {contrôle: (statut, détail)}."""
        sortie = film.parent / "recette.json"
        sortie.unlink(missing_ok=True)
        demandee = self.lire(film, "provenance-manifest.json")
        refus = recette.check_manifest.schema_problems(demandee)
        if refus:
            # Sans place pour la voix validée, il ne reste que la comparaison de la narration.
            vu = "une erreur"
            with contextlib.suppress(LookupError, TypeError, ValueError):
                vu = corriger.narration_paths.compare(film, demandee)
            self.fail(f"compare rend {vu} ; {refus[0]}")
        try:
            lu = recette.recetter(film, sortie)
        except Exception as plantage:
            self.fail(f"la recette plante au lieu de juger : {plantage!r}")
        return {c["controle"]: (c["statut"], c["detail"]) for c in lu["controles"]}

    def attend(self, film, statut, *extraits):
        controles = self.juger(film)
        lu, detail = controles.get("reglages_voix", ("rien signalé", ""))
        self.assertEqual(lu, statut, detail)
        for extrait in extraits:
            self.assertIn(extrait, detail)
        return detail


class EcartTests(ReglagesCase):
    """Un réglage annoncé par le rapport n'est pas celui que l'auteur a validé."""

    def test_report_of_another_voice_or_speed_fails_scene_by_scene(self):
        # L'essai de l'issue : mêmes clips, seules les métadonnées du rapport changent.
        voix = 'voice attendu "ff_siwis", lu "am_adam"'
        debit = "speed attendu 1.2, lu 1.3"
        with self.dit("kokoro") as (film, _):
            rapport, sons = self.lire(film), self.files(film)
            for change, ecarts in (
                ({"voice": "am_adam"}, [voix]),
                ({"speed": 1.3}, [debit]),
                ({"voice": "am_adam", "speed": 1.3}, [debit, voix]),
            ):
                with self.subTest(change=change):
                    self.ecrire(film, {**rapport, **change}, REPORT)
                    self.assertEqual(
                        self.attend(film, "FAIL"),
                        " ; ".join(
                            f"scene-{n} : {ecart}" for n in (1, 2) for ecart in ecarts
                        ),
                    )
                    # Le texte, la prononciation et l'empreinte des clips restent conformes.
                    self.assertEqual(self.juger(film)["synthese"][0], "PASS")
            for nom in ("voice1.wav", "voice2.wav"):
                self.assertEqual((film / nom).read_bytes(), sons[nom])

    def test_every_setting_of_every_engine_is_compared(self):
        for nom in corriger.VOICES:
            with self.dit(nom) as (film, _):
                rapport = self.lire(film)
                for cle, valide in VALIDES[nom].items():
                    with self.subTest(reglage=cle):
                        autre = "autre" if isinstance(valide, str) else valide + 1
                        self.ecrire(film, {**rapport, cle: autre}, REPORT)
                        self.attend(
                            film,
                            "FAIL",
                            f"scene-1 : {cle} attendu {json.dumps(valide)}, lu",
                            f"scene-2 : {cle} attendu",
                        )
                        # Absent d'un seul côté : rien ne prouve un écart, rien ne prouve l'accord.
                        reste = {k: v for k, v in rapport.items() if k != cle}
                        self.ecrire(film, reste, REPORT)
                        self.attend(
                            film, "UNVERIFIED", f"absents du rapport de voix : {cle}"
                        )
                        self.ecrire(film, rapport, REPORT)
                        demande = {
                            k: v for k, v in VALIDES[nom].items() if k != cle
                        } or HUMAIN
                        self.ecrire(film, fiche(demande, demande))
                        self.attend(film, "UNVERIFIED", f"non validés : {cle}")
                        # Tu des deux côtés : voix, langue et débit restent exigés, et un
                        # moteur sans nom ne dispense pas du débit.
                        self.ecrire(film, reste, REPORT)
                        tu = "speed" if cle == "engine" else cle
                        if tu in ("voice", "lang", "speed"):
                            self.attend(film, "UNVERIFIED", f"ni annoncés : {tu}")
                            attendu = nom != "kokoro" and cle != "engine"
                            vu = "debit_voix" in self.juger(film)
                            self.assertEqual(vu, attendu)
                        else:
                            self.attend(film, "PASS")
                        self.ecrire(film, rapport, REPORT)
                        self.ecrire(film, fiche(VALIDES[nom], VALIDES[nom]))
                self.attend(film, "PASS")

    def test_setting_changed_for_one_scene_names_only_that_scene(self):
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            rapport["clips"][1]["speed"] = 1.3
            self.ecrire(film, rapport, REPORT)
            detail = self.attend(film, "FAIL", "scene-2 : speed attendu 1.2, lu 1.3")
            self.assertNotIn("scene-1", detail)

    def test_line_said_with_the_voice_of_another_character_fails(self):
        nina, sam = VALIDES["libra"], {**VALIDES["libra"], "voice": "sam"}
        with self.dit("libra", nina, sam) as (film, _):
            # La synthèse ne connaît qu'une voix par film : elle a donné nina à sam.
            detail = self.attend(film, "FAIL", 'scene-2 : voice attendu "sam", lu')
            self.assertNotIn("scene-1", detail)
            rapport = self.lire(film)
            rapport["clips"][1]["voice"] = "sam"
            self.ecrire(film, rapport, REPORT)
            self.attend(film, "PASS")
            # Même film, chaque voix écrite sur son clip.
            del rapport["voice"]
            rapport["clips"][0]["voice"] = "nina"
            self.ecrire(film, rapport, REPORT)
            self.attend(film, "PASS")
            rapport["clips"][0]["voice"], rapport["clips"][1]["voice"] = "sam", "nina"
            self.ecrire(film, rapport, REPORT)
            self.attend(
                film,
                "FAIL",
                'scene-1 : voice attendu "nina", lu "sam"',
                'scene-2 : voice attendu "sam", lu "nina"',
            )

    def test_speed_changed_in_the_code_is_seen_until_it_is_validated(self):
        with self.dit("kokoro") as (film, run):
            for nom in ("voice1.wav", "voice2.wav", REPORT):
                (film / nom).unlink()
            with mock.patch.object(corriger.kokoro, "SPEED", 1.0):
                run(corriger.Voice())
            self.attend(film, "FAIL", "scene-1 : speed attendu 1.2, lu 1.0")
            # Changement voulu : l'auteur valide la nouvelle vitesse dans la fiche.
            voulu = {**VALIDES["kokoro"], "speed": 1}
            self.ecrire(film, fiche(voulu, voulu))
            self.attend(film, "PASS")


class PreuveAbsenteTests(ReglagesCase):
    """Ce qui n'est pas prouvé n'est ni accepté ni refusé."""

    def test_film_without_a_validated_voice_is_unverified(self):
        for nom in corriger.VOICES:
            with self.dit(nom, None, None) as (film, _):
                self.assertEqual(
                    self.attend(film, "UNVERIFIED"),
                    "aucune voix validée dans la fiche : scene-1, scene-2",
                )
                self.assertEqual(self.juger(film)["synthese"][0], "PASS")

    def test_scene_without_a_validated_voice_is_the_only_one_named(self):
        with self.dit("kokoro", VALIDES["kokoro"], None) as (film, _):
            detail = self.attend(film, "UNVERIFIED", "dans la fiche : scene-2")
            self.assertNotIn("scene-1", detail)
            # Un écart prouvé ailleurs reste un échec, et la scène sans référence reste nommée.
            self.ecrire(film, {**self.lire(film), "voice": "am_adam"}, REPORT)
            self.attend(film, "FAIL", "scene-1 : voice", "dans la fiche : scene-2")

    def test_scene_added_after_the_voice_is_unverified(self):
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            rapport["clips"].pop()
            self.ecrire(film, rapport, REPORT)
            detail = self.attend(film, "UNVERIFIED", "scene-2 : clip absent du rapport")
            self.assertNotIn("scene-1", detail)

    def test_other_engine_under_the_same_voice_name_is_unverified(self):
        # Le rapport de Kokoro ne nomme pas son moteur : la fiche ne peut pas l'avoir validé.
        with self.dit("kokoro") as (film, _):
            self.ecrire(film, {**self.lire(film), "engine": "autre"}, REPORT)
            self.attend(film, "UNVERIFIED", "non validés : engine")

    def test_clip_and_report_that_do_not_match_prove_nothing(self):
        with self.dit("kokoro") as (film, _):
            garde = (film / "voice2.wav").read_bytes()
            (film / "voice2.wav").write_bytes(b"autre son")
            detail = self.attend(film, "UNVERIFIED", "scene-2 : le clip présent n'est")
            self.assertNotIn("scene-1", detail)
            self.assertEqual(
                self.juger(film)["synthese"],
                ("FAIL", "voice2.wav : clip remplacé depuis la voix"),
            )
            (film / "voice2.wav").unlink()
            self.attend(film, "UNVERIFIED", "scene-2 : clip absent en local")
            (film / "voice2.wav").write_bytes(garde)
            rapport = self.lire(film)
            del rapport["clips"][1]["sha256"]
            self.ecrire(film, rapport, REPORT)
            self.attend(film, "UNVERIFIED", "scene-2 : le clip présent n'est")

    def test_report_of_another_film_is_not_accepted(self):
        with self.dit("kokoro") as (film, _), self.film("kokoro") as (autre, run):
            self.rewrite(autre, 0, "Une tout autre phrase.")
            self.rewrite(autre, 1, "Et sa suite.")
            run(corriger.Voice())
            self.ecrire(film, self.lire(autre), REPORT)
            self.attend(film, "UNVERIFIED", "scene-1 : le clip", "scene-2 : le clip")
            self.assertEqual(self.juger(film)["synthese"][0], "FAIL")

    def test_clip_described_twice_is_unverified(self):
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier = rapport["clips"][0]
            double = {**premier, "voice": "am_adam"}
            for clips in ([premier, double], [double, premier]):
                self.ecrire(
                    film, {**rapport, "clips": [*clips, rapport["clips"][1]]}, REPORT
                )
                self.attend(film, "UNVERIFIED", "scene-1 : clip décrit 2 fois")

    def test_absent_or_malformed_report_is_unverified(self):
        with self.dit("kokoro") as (film, _):
            for contenu in (
                "", "[]", "null", "3", '"clips"', "{}", '{"clips": null}',
                '{"clips": 3}', '{"clips": ["clips"]}', '{"clips": [["a"]]}',
                '{"clips": [{}]}',
            ):  # fmt: skip
                with self.subTest(contenu=contenu):
                    (film / REPORT).write_text(contenu)
                    self.attend(film, "UNVERIFIED", "mesure impossible")
            (film / REPORT).unlink()
            self.attend(film, "UNVERIFIED", "rapport de voix absent")

    def test_same_value_written_otherwise_is_neither_accepted_nor_refused(self):
        voix = {"voice": "zoé", "lang": "f", "speed": 1}
        with self.dit("kokoro", voix, voix) as (film, _):
            clips = self.lire(film)["clips"]
            for cle, lue in (
                ("voice", "Zoé"),
                ("voice", " zoé "),
                ("voice", unicodedata.normalize("NFD", "zoé")),
                ("voice", None),
                ("voice", ["zoé"]),
                ("speed", "1"),
                ("speed", "1.3"),
                ("speed", True),
            ):
                with self.subTest(cle=cle, lue=lue):
                    self.ecrire(film, {**voix, cle: lue, "clips": clips}, REPORT)
                    self.attend(
                        film, "UNVERIFIED", f"scene-1 : {cle} attendu", "autrement"
                    )
            # Le même nombre, lui, est le même réglage.
            self.ecrire(film, {**voix, "speed": 1.0, "clips": clips}, REPORT)
            self.attend(film, "PASS")


class TemoinTests(ReglagesCase):
    """Ce qui est conforme, ou que la recette ne peut pas juger, n'est jamais refusé."""

    def test_conforming_film_is_accepted_for_each_voice(self):
        for nom in corriger.VOICES:
            with self.dit(nom) as (film, _):
                self.attend(film, "PASS", "écoute humaine à faire")
                debit = self.juger(film).get("debit_voix", ("absent", ""))[0]
                # Nos synthèses ne transmettent un débit qu'à Kokoro.
                self.assertEqual(
                    debit, "absent" if nom == "kokoro" else "NOT_APPLICABLE"
                )

    def test_speed_asked_from_an_engine_without_speed_is_not_invented(self):
        demande = {**VALIDES["libra"], "speed": 1.2}
        with self.dit("libra", VALIDES["libra"], demande) as (film, _):
            detail = self.attend(
                film, "UNVERIFIED", "absents du rapport de voix : speed"
            )
            self.assertNotIn("scene-1", detail)
            self.assertNotIn("debit_voix", self.juger(film))
            # Un débit annoncé par le rapport de ce moteur n'est pas non plus passé sous silence.
            self.ecrire(film, fiche(VALIDES["libra"], VALIDES["libra"]))
            self.ecrire(film, {**self.lire(film), "speed": 1.3}, REPORT)
            self.attend(film, "UNVERIFIED", "rapport de voix non validés : speed")
            self.assertNotIn("debit_voix", self.juger(film))

    def test_partial_correction_keeps_the_validated_voice(self):
        for nom in corriger.VOICES:
            with self.dit(nom) as (film, run):
                self.rewrite(film, 1, "L'option écran est cochée.")
                (film / "prononciation.json").write_text('{"cochée": "co-chée"}')
                self.assertEqual(self.juger(film)["synthese"][0], "FAIL")
                clips = run(corriger.Voice(), redo=True)["clips"]
                self.assertEqual(clips[1]["spoken"], "L'option écran est co-chée.")
                self.attend(film, "PASS")
                self.assertEqual(self.juger(film)["synthese"][0], "PASS")

    def test_human_recording_is_not_refused_and_a_synthesis_in_its_place_is(self):
        for nom in corriger.VOICES:
            with self.dit(nom, VALIDES[nom], HUMAIN) as (film, _):
                lu = VALIDES[nom]["voice"]
                detail = self.attend(
                    film,
                    "FAIL",
                    f'scene-2 : voice attendu "enregistrement humain", lu "{lu}"',
                )
                self.assertNotIn("scene-1", detail)
                # La prise humaine remplace le clip ; le rapport de synthèse ne la décrit pas.
                (film / "voice2.wav").write_bytes(b"prise humaine")
                rapport = self.lire(film)
                rapport["clips"].pop()
                self.ecrire(film, rapport, REPORT)
                self.attend(film, "UNVERIFIED", "scene-2 : clip absent du rapport")
                self.assertEqual(self.juger(film)["synthese"][0], "UNVERIFIED")
                # Décrite à la main dans le rapport, elle n'est pas prouvée pour autant.
                prise = {
                    "audio_ref": "voice2.wav",
                    "text": base.SENTENCES[1],
                    "sha256": hashlib.sha256(b"prise humaine").hexdigest(),
                }
                rapport["clips"].append({**prise, **HUMAIN})
                self.ecrire(film, rapport, REPORT)
                self.attend(film, "UNVERIFIED", "scene-2 : réglages du rapport")


class LimiteTests(ReglagesCase):
    """Cas encore acceptés, écrits dans le README et le rapport : rien dans un clip ne dit sa voix."""

    def test_reference_and_report_of_a_draft_rewritten_together_pass(self):
        autre = {**VALIDES["kokoro"], "voice": "am_adam"}
        with self.dit("kokoro") as (film, _):
            self.ecrire(film, {**self.lire(film), "voice": "am_adam"}, REPORT)
            self.ecrire(film, fiche(autre, autre))
            self.attend(film, "PASS")

    def test_clip_replaced_with_its_fingerprint_in_the_report_passes(self):
        with self.dit("kokoro") as (film, _):
            (film / "voice2.wav").write_bytes(b"autre voix")
            rapport = self.lire(film)
            rapport["clips"][1]["sha256"] = hashlib.sha256(b"autre voix").hexdigest()
            self.ecrire(film, rapport, REPORT)
            self.attend(film, "PASS")

    def test_setting_written_twice_in_the_report_counts_for_its_last_value(self):
        with self.dit("kokoro") as (film, _):
            texte = (film / REPORT).read_text()
            for rapport, statut in (
                (texte.replace("{", '{"voice": "am_adam",', 1), "PASS"),
                (texte.rstrip().removesuffix("}") + ', "voice": "am_adam"}', "FAIL"),
            ):
                (film / REPORT).write_text(rapport)
                self.attend(film, statut)


class TransmisTests(ReglagesCase):
    """Le rapport annonce ce que chaque adaptateur donne à son moteur, lu sur un faux moteur."""

    def test_report_tells_what_each_engine_was_given(self):
        recu = {}

        def graine(valeur):
            recu["seed"] = valeur

        def kokoro(lang_code, repo_id):
            def dire(texte, voice, speed, split_pattern):
                recu.update(lang=lang_code, voice=voice, speed=speed)
                return []

            return dire

        class Libra:
            def __init__(self, model, backend):
                pass

            def synthesize(self, texte, **donnes):
                recu.update(donnes)
                return []

            sample_rate = 24000

        def qwen(text, ref_audio, ref_text, lang_code):
            recu.update(lang=lang_code, ref=Path(ref_audio).read_bytes())
            return []

        mlx = SimpleNamespace(random=SimpleNamespace(seed=graine))
        modules = {
            "numpy": SimpleNamespace(),
            "soundfile": SimpleNamespace(),
            "torch": SimpleNamespace(manual_seed=graine),
            "kokoro": SimpleNamespace(KPipeline=kokoro),
            "libra_tts": SimpleNamespace(LibraTTS=Libra),
            "mlx": SimpleNamespace(core=mlx),
            "mlx.core": mlx,
            "mlx_audio": SimpleNamespace(),
            "mlx_audio.tts": SimpleNamespace(),
            "mlx_audio.tts.utils": SimpleNamespace(
                load_model=lambda model: SimpleNamespace(generate=qwen)
            ),
        }
        cible, voix = Path("voice1.wav"), (None, "Bonjour.")
        with (
            mock.patch.dict("sys.modules", modules),
            mock.patch.dict("os.environ"),
        ):
            for nom in corriger.VOICES:
                with self.dit(nom) as (film, _):
                    rapport = self.lire(film)
                    recu.clear()
                    if nom == "kokoro":
                        with self.assertRaisesRegex(ValueError, "aucun_son"):
                            corriger.kokoro.load_engine()(cible, "Un.")
                    elif nom == "libra":
                        corriger.libra.LibraEngine("m").write(cible, "Un.", "nina")
                    else:
                        source = film.parent / "voix" / "moi" / "reference.wav"
                        voix = (source, "Bonjour.")
                        corriger.qwen.QwenEngine("m").write(cible, "Un.", voix)
                        empreinte = hashlib.sha256(recu.pop("ref")).hexdigest()
                        self.assertEqual(empreinte, rapport["voice_sha256"])
                    self.assertEqual(recu, {cle: rapport[cle] for cle in recu})
                    lus = {"kokoro": {"voice", "speed"}, "libra": {"voice"}}
                    self.assertEqual(set(recu), {"lang", "seed", *lus.get(nom, ())})


if __name__ == "__main__":
    unittest.main()
