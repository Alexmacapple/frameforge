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
import os
import subprocess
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
                        # Tu des deux côtés : la synthèse l'écrit toujours, il reste exigé. Un
                        # moteur sans nom ne dispense pas du débit.
                        self.ecrire(film, reste, REPORT)
                        tu = "speed" if cle == "engine" else cle
                        self.attend(film, "UNVERIFIED", f"ni annoncés : {tu}")
                        attendu = nom != "kokoro" and cle != "engine"
                        vu = "debit_voix" in self.juger(film)
                        self.assertEqual(vu, attendu)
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
            self.attend(film, "UNVERIFIED", "scene-2 : empreinte du clip absente ou")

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
            double = {**premier, "voice": "am_adam", "text": "Autre."}
            for clips, lu in (([premier, double], "FAIL"), ([double, premier], "PASS")):
                self.ecrire(
                    film, {**rapport, "clips": [*clips, rapport["clips"][1]]}, REPORT
                )
                self.attend(film, "UNVERIFIED", "scene-1 : clip décrit 2 fois")
                # `synthese` garde sa règle : la dernière description compte.
                self.assertEqual(self.juger(film)["synthese"][0], lu)

    def test_absent_or_malformed_report_is_unverified(self):
        with self.dit("kokoro") as (film, _):
            for contenu in (
                "", "[]", "null", "3", '"clips"', "{}",
            ):  # fmt: skip
                with self.subTest(contenu=contenu):
                    (film / REPORT).write_text(contenu)
                    self.attend(film, "UNVERIFIED", "mesure impossible")
            (film / REPORT).unlink()
            self.attend(film, "UNVERIFIED", "rapport de voix absent")

    def test_same_value_written_otherwise_is_neither_accepted_nor_refused(self):
        voix = {"voice": "zoé", "lang": "f", "speed": 1, "seed": 0}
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
            # Sur l'entrée du second clip, seule description de ce clip.
            avant, apres = texte.split('"audio_ref": "voice2.wav",')
            for voix, statut in (
                (("am_adam", "ff_siwis"), "PASS"),
                (("ff_siwis", "am_adam"), "FAIL"),
            ):
                double = "".join(f'"voice": "{v}",' for v in voix)
                (film / REPORT).write_text(
                    f'{avant}"audio_ref": "voice2.wav",{double}{apres}'
                )
                self.attend(film, statut)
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


class RepriseTests(ReglagesCase):
    """Constats des vérifications de ce contrôle, et leurs voisins."""

    ECART = 'scene-2 : voice attendu "ff_siwis", lu "am_adam"'
    EN_TROP = "entrées du rapport de voix que la fiche ne cite pas : "

    @staticmethod
    def brut(film, contenu, nom=REPORT):
        """Écrit en ASCII : un substitut isolé y tient, comme dans un fichier fait à la main."""
        (film / nom).write_text(json.dumps(contenu))

    def second(self, film, rapport, **change):
        """Le second clip, et lui seul, annonce ces réglages."""
        premier, second = rapport["clips"]
        self.brut(film, {**rapport, "clips": [premier, {**second, **change}]})

    def demander(self, film, *reglages):
        self.brut(film, fiche(*reglages), "provenance-manifest.json")

    def test_setting_the_synthesis_does_not_send_is_never_validated(self):
        etrangers = {
            "engine": "kokoro", "code_commit": "0" * 40, "model": "Autre/Modele",
            "model_revision": "0" * 40, "voice_sha256": "0" * 64, "speed": 1.1,
            "target_lufs": -23.0, "final_silence_s": 0.2, "style": "calme", "pace": 2,
        }  # fmt: skip
        for nom in corriger.VOICES:
            valide = VALIDES[nom]
            with self.dit(nom) as (film, _):
                rapport = self.lire(film)
                for cle in sorted(etrangers.keys() - valide.keys()):
                    valeur = etrangers[cle]
                    autre = f"{valeur}x" if isinstance(valeur, str) else valeur + 1
                    with self.subTest(reglage=cle):
                        self.demander(film, valide, {**valide, cle: valeur})
                        for annonce, statut, extrait in (
                            ({}, "UNVERIFIED", f"absents du rapport de voix : {cle}"),
                            # Le débit fictif : demandé, puis ajouté à la main au rapport.
                            (
                                {cle: valeur},
                                "UNVERIFIED",
                                f"scene-2 : réglages inconnus de cette synthèse : {cle}",
                            ),
                            ({cle: autre}, "FAIL", f"scene-2 : {cle} attendu"),
                            # Un nombre et un texte : peut-être la même valeur, mal écrite.
                            (
                                {cle: 5 if isinstance(valeur, str) else str(valeur)},
                                "UNVERIFIED",
                                f"scene-2 : {cle} attendu",
                            ),
                        ):
                            self.second(film, rapport, **annonce)
                            detail = self.attend(film, statut, extrait)
                            self.assertNotIn("scene-1", detail)
                            if cle == "speed":
                                self.assertNotIn("debit_voix", self.juger(film))
                        self.demander(film, valide, valide)
                        self.attend(film, "UNVERIFIED", f"non validés : {cle}")
                        # Annoncé pour tout le film, et non sur un clip.
                        self.brut(film, {**rapport, cle: valeur})
                        self.attend(
                            film,
                            "UNVERIFIED",
                            f"scene-1 : réglages du rapport de voix non validés : {cle}",
                            f"scene-2 : réglages du rapport de voix non validés : {cle}",
                        )

    def test_unknown_engine_validates_nothing(self):
        for moteur in ("autre", "Libra-TTS", 3):
            with self.subTest(moteur=moteur), self.dit("libra") as (film, _):
                change = {"engine": moteur, "speed": 1.1}
                demande = {**VALIDES["libra"], **change}
                self.demander(film, demande, demande)
                self.brut(film, {**self.lire(film), **change})
                self.attend(film, "UNVERIFIED", "inconnus de cette synthèse : code_")
                # Sans débit d'aucun côté, rien ne dit que ce moteur n'en reçoit pas.
                demande = {**VALIDES["libra"], "engine": moteur}
                self.demander(film, demande, demande)
                rapport = self.lire(film)
                del rapport["speed"]
                self.brut(film, rapport)
                self.attend(film, "UNVERIFIED", "inconnus de cette synthèse : code_")
                self.assertNotIn("debit_voix", self.juger(film))

    def en_trop(self, film, rapport, entree, *extraits):
        """Ajoutée au rapport : nommée par son rang, sans cacher ni créer d'écart sur les scènes."""
        premier, second = rapport["clips"]
        self.brut(film, {**rapport, "clips": [premier, second, entree]})
        self.assertEqual(self.attend(film, "UNVERIFIED"), self.EN_TROP + "3")
        self.brut(film, {**rapport, "clips": [entree, premier, second, entree]})
        self.assertEqual(self.attend(film, "UNVERIFIED"), self.EN_TROP + "1, 4")
        faux = {**second, "voice": "am_adam"}
        self.brut(film, {**rapport, "clips": [premier, entree, faux]})
        detail = self.attend(film, "FAIL", 'lu "am_adam"', self.EN_TROP + "2")
        self.assertNotIn("scene-1", detail)

    def test_copy_of_a_clip_described_with_another_voice_is_unverified(self):
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            second = rapport["clips"][1]
            (film / "copie.wav").write_bytes((film / "voice2.wav").read_bytes())
            son = second["sha256"]
            for empreinte in (son, son.upper(), son + " ", " " + son, "0" * 64, None):
                copie = {**second, "audio_ref": "copie.wav", "voice": "am_adam"}
                with self.subTest(empreinte=empreinte):
                    self.en_trop(film, rapport, {**copie, "sha256": empreinte})
            with self.subTest(empreinte="absente"):
                autre = {"audio_ref": "copie.wav", "voice": "am_adam"}
                self.en_trop(film, rapport, autre)
            # Les mêmes réglages que le clip cité : l'entrée reste de trop.
            with self.subTest(voix="la même"):
                self.en_trop(film, rapport, {**second, "audio_ref": "copie.wav"})

    def test_hard_link_described_with_a_boolean_is_unverified(self):
        for nom, cle, valide, lus in (
            ("kokoro", "speed", 1, (True, False, "1", 1.0, 1.3)),
            ("qwen", "seed", 0, (False, True, "0", 0.0, 3)),
        ):
            voulu = {**VALIDES[nom], cle: valide}
            with self.dit(nom) as (film, _):
                self.demander(film, voulu, voulu)
                rapport = {**self.lire(film), cle: valide}
                second = rapport["clips"][1]
                os.link(film / "voice2.wav", film / "jumeau.wav")
                for lu in lus:
                    for entree in (
                        {"audio_ref": "jumeau.wav", cle: lu},
                        {**second, "audio_ref": "jumeau.wav", cle: lu},
                    ):
                        with self.subTest(lu=lu, champs=len(entree)):
                            self.en_trop(film, rapport, entree)

    def test_files_with_almost_the_same_name_stay_distinct(self):
        droite, courbe = "l'été.wav", "l’été.wav"
        kokoro, autre = VALIDES["kokoro"], {**VALIDES["kokoro"], "voice": "am_adam"}
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier, second = rapport["clips"]
            (film / "voice2.wav").rename(film / droite)
            (film / courbe).write_bytes((film / "voice1.wav").read_bytes())
            self.assertFalse((film / droite).samefile(film / courbe))
            voisin = {**premier, "audio_ref": courbe}
            rapport["clips"][1] = second = {**second, "audio_ref": droite}
            demande = fiche(kokoro, kokoro)
            demande["scenes"][1]["narration"]["audio_ref"] = droite
            self.brut(film, demande, "provenance-manifest.json")
            # Décrire aussi le voisin ne cache pas la mauvaise voix du clip cité.
            clips = [premier, {**second, "voice": "am_adam"}, voisin]
            self.brut(film, {**rapport, "clips": clips})
            self.attend(film, "FAIL", self.ECART)
            self.en_trop(film, rapport, voisin)
            # Le seul voisin décrit, avec l'empreinte du clip cité : ce n'est pas lui.
            seul = {**second, "audio_ref": courbe}
            self.brut(film, {**rapport, "clips": [premier, seul]})
            self.attend(film, "UNVERIFIED", "scene-2 : clip absent", self.EN_TROP + "2")
            # Les deux fichiers cités, chacun avec sa voix : film sain, puis deux écarts nommés.
            demande = fiche(autre, kokoro)
            for rang, ref in enumerate((courbe, droite)):
                demande["scenes"][rang]["narration"]["audio_ref"] = ref
            self.brut(film, demande, "provenance-manifest.json")
            clips = [{**voisin, "voice": "am_adam"}, second]
            self.brut(film, {**rapport, "clips": clips})
            self.attend(film, "PASS")
            clips = [voisin, {**second, "voice": "am_adam"}]
            self.brut(film, {**rapport, "clips": clips})
            self.attend(film, "FAIL", "scene-1 : voice attendu", self.ECART)

    def test_incomplete_entry_never_hides_its_own_gap(self):
        """Contrôle `synthese` : chaque champ présent est comparé, chaque champ absent est nommé."""
        texte, dit, son = (
            f"voice2.wav : {ecart} depuis la voix"
            for ecart in ("texte changé", "prononciation changée", "clip remplacé")
        )
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier, second = rapport["clips"]

            def juge(absents, ecart, **change):
                entree = {**second, **change}
                entree = {k: v for k, v in entree.items() if k not in absents}
                self.brut(film, {**rapport, "clips": [premier, entree]})
                manque = "voice2.wav : entrée incomplète dans le rapport de voix, sans "
                manques = [manque + ", ".join(absents)] if absents else []
                with self.subTest(absents=absents, change=change):
                    self.assertEqual(
                        self.juger(film)["synthese"],
                        (
                            "FAIL" if ecart else "UNVERIFIED",
                            " ; ".join([*([ecart] if ecart else []), *manques]),
                        ),
                    )

            for valeur in ("Autre.", None):
                juge(["sha256"], texte, text=valeur)
                juge(["sha256"], dit, spoken=valeur)
                juge(["text"], dit, spoken=valeur)
                juge(["sha256", "text"], dit, spoken=valeur)
            juge(["text"], son, sha256="0" * 64)
            for absents in (["sha256"], ["text"], ["sha256", "text"]):
                juge(absents, None)
            # Le lexique change après la voix : sans texte ni prononciation, l'entrée n'en dit rien.
            (film / "prononciation.json").write_text('{"cochée": "co-chée"}')
            juge(["sha256"], dit)
            juge(["text"], None)
            juge(["text"], None, spoken="L'option vidéoprojecteur est co-chée.")
            (film / "prononciation.json").unlink()
            # Clip que le disque refuse de lire : le texte changé reste un échec.
            change = {**second, "text": "Autre."}
            self.brut(film, {**rapport, "clips": [premier, change]})
            for geste in ("is_file", "read_bytes"):
                vrai = getattr(Path, geste)

                def refuser(chemin, vrai=vrai):
                    if chemin.name == "voice2.wav":
                        raise PermissionError(13, "Permission denied", str(chemin))
                    return vrai(chemin)

                with self.subTest(geste=geste), mock.patch.object(Path, geste, refuser):
                    self.assertEqual(
                        self.juger(film)["synthese"],
                        ("FAIL", texte + " ; voice2.wav : clip illisible en local"),
                    )
            # Clip absent : il n'y a plus rien à comparer, comme avant ce correctif.
            (film / "voice2.wav").unlink()
            self.assertEqual(
                self.juger(film)["synthese"],
                ("UNVERIFIED", "voice2.wav : clip absent en local"),
            )

    def test_fingerprint_is_read_whatever_its_case_or_proves_nothing(self):
        """64 chiffres hexadécimaux, en majuscules ou non ; rien d'autre n'est une empreinte."""
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            son = rapport["clips"][1]["sha256"]
            for lue in (son.upper(), son[:32] + son[32:].upper()):
                with self.subTest(lue=lue):
                    self.second(film, rapport, sha256=lue)
                    self.assertEqual(self.juger(film)["synthese"], ("PASS", ""))
                    self.attend(film, "PASS")
                    self.second(film, rapport, sha256=lue, voice="am_adam")
                    self.assertEqual(self.attend(film, "FAIL"), self.ECART)
            for autre in ("0" * 64, "aB" * 32):
                with self.subTest(autre=autre):
                    self.second(film, rapport, sha256=autre)
                    self.assertEqual(
                        self.juger(film)["synthese"],
                        ("FAIL", "voice2.wav : clip remplacé depuis la voix"),
                    )
                    self.assertEqual(
                        self.attend(film, "UNVERIFIED"),
                        "scene-2 : le clip présent n'est pas celui du rapport",
                    )
            manque = "voice2.wav : empreinte illisible dans le rapport de voix"
            for valeur in (
                None, "", "Autre.", son[:-1], son + "0", son + "\n", " " + son, "g" * 64,
                "０" * 64, "sha256:" + son, 0, 10**63, True, [son], {"sha256": son}, "\ud800",
            ):  # fmt: skip
                with self.subTest(valeur=valeur):
                    self.second(film, rapport, sha256=valeur, voice="am_adam")
                    self.assertEqual(
                        self.juger(film)["synthese"], ("UNVERIFIED", manque)
                    )
                    self.assertEqual(
                        self.attend(film, "UNVERIFIED"),
                        "scene-2 : empreinte du clip absente ou illisible dans le rapport",
                    )
                    # Le texte changé reste un échec, et le manque reste nommé.
                    self.second(film, rapport, sha256=valeur, text="Autre.")
                    self.assertEqual(
                        self.juger(film)["synthese"],
                        (
                            "FAIL",
                            f"voice2.wav : texte changé depuis la voix ; {manque}",
                        ),
                    )

    def test_name_that_ends_like_a_folder_is_not_a_clip(self):
        """Path retire cette fin de nom et lirait voice2.wav ; le disque, lui, ne trouve aucun fichier."""
        kokoro = VALIDES["kokoro"]
        with self.dit("kokoro") as (film, _):
            rapport, demande = self.lire(film), fiche(kokoro, kokoro)

            def nommer(nom, **change):
                demande["scenes"][1]["narration"]["audio_ref"] = nom
                self.brut(film, demande, "provenance-manifest.json")
                self.second(film, rapport, audio_ref=nom, **change)
                return self.juger(film)["synthese"]

            for fin in ("/", "/.", "//", "/./", "/./."):
                nom = "voice2.wav" + fin
                with self.subTest(nom=nom):
                    self.assertFalse(os.path.isfile(f"{film}/{nom}"))
                    manque = "nom qui ne désigne pas un fichier"
                    self.assertEqual(nommer(nom), ("UNVERIFIED", f"{nom} : {manque}"))
                    self.assertEqual(
                        self.attend(film, "UNVERIFIED"), f"scene-2 : {manque}"
                    )
                    self.assertEqual(
                        nommer(nom, text="Autre."),
                        (
                            "FAIL",
                            f"{nom} : texte changé depuis la voix ; {nom} : {manque}",
                        ),
                    )
            for nom in ("./voice2.wav", ".//voice2.wav", "././voice2.wav"):
                with self.subTest(nom=nom):
                    self.assertTrue(os.path.isfile(f"{film}/{nom}"))
                    self.assertEqual(nommer(nom), ("PASS", ""))
                    self.attend(film, "PASS")

    def test_two_scenes_under_one_name_are_told_apart_by_their_clip(self):
        kokoro = VALIDES["kokoro"]
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            for rang, clip in enumerate(("voice1.wav", "voice2.wav")):
                demande = fiche(kokoro, kokoro)
                demande["scenes"][1]["scene_id"] = "scene-1"
                self.brut(film, demande, "provenance-manifest.json")
                clips = [dict(entree) for entree in rapport["clips"]]
                clips[rang]["voice"] = "am_adam"
                self.brut(film, {**rapport, "clips": clips})
                ecart = self.ECART.replace("scene-2", f"scene-1 ({clip})")
                with self.subTest(clip=clip):
                    self.assertEqual(self.attend(film, "FAIL"), ecart)
                    del demande["scenes"][rang]["narration"]["voice_settings"]
                    self.brut(film, demande, "provenance-manifest.json")
                    self.assertEqual(
                        self.attend(film, "UNVERIFIED"),
                        f"aucune voix validée dans la fiche : scene-1 ({clip})",
                    )

    def test_entry_name_that_names_no_file_is_unverified(self):
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            for nom in ("\ud800", "\udc80", "\udcff", "a\udcffb.wav", "", "  ", "a\0b"):
                with self.subTest(nom=nom):
                    self.en_trop(film, rapport, {"audio_ref": nom})
                    self.en_trop(
                        film, rapport, {**rapport["clips"][1], "audio_ref": nom}
                    )

    def test_clip_is_described_under_the_exact_name_the_film_cites(self):
        """Aucune écriture n'est rapprochée d'une autre, même si elle mène au même fichier."""
        with self.dit("kokoro") as (film, _):
            (film / "voice2.wav").rename(film / "zoé.wav")
            (film / "lien.wav").symlink_to("zoé.wav")
            demande = fiche(VALIDES["kokoro"], VALIDES["kokoro"])
            demande["scenes"][1]["narration"]["audio_ref"] = "zoé.wav"
            self.brut(film, demande, "provenance-manifest.json")
            rapport = self.lire(film)
            premier, second = rapport["clips"]
            second["audio_ref"] = "zoé.wav"
            self.brut(film, rapport)
            self.attend(film, "PASS")
            for chemin in (
                "./zoé.wav", "zoé.wav/", "a/../zoé.wav", "ZOÉ.wav", "zoé.wav ", "lien.wav",
                unicodedata.normalize("NFD", "zoé.wav"), str(film / "zoé.wav"),
                "/ailleurs/v.wav",
            ):  # fmt: skip
                with self.subTest(chemin=chemin):
                    alias = {**second, "audio_ref": chemin}
                    self.en_trop(film, rapport, {**alias, "voice": "am_adam"})
                    self.en_trop(film, rapport, alias)
                    self.brut(film, {**rapport, "clips": [premier, alias]})
                    detail = self.attend(film, "UNVERIFIED", self.EN_TROP + "2")
                    self.assertIn("scene-2 : clip absent du rapport de voix", detail)

    def test_sentence_removed_after_the_voice_leaves_an_entry_to_remove(self):
        """Film sain rendu UNVERIFIED, écrit dans le README, avec les deux façons d'en sortir."""
        with self.dit("kokoro") as (film, run):
            demande, rapport = fiche(VALIDES["kokoro"]), self.lire(film)
            self.brut(film, demande, "provenance-manifest.json")
            self.assertEqual(self.attend(film, "UNVERIFIED"), self.EN_TROP + "2")
            self.assertEqual(self.juger(film)["synthese"][0], "PASS")
            with self.assertRaisesRegex(ValueError, "rien_a_corriger"):
                run(corriger.Voice(), redo=True)
            self.brut(film, {**rapport, "clips": rapport["clips"][:1]})
            self.attend(film, "PASS")
            # Une autre phrase à refaire : la correction récrit un rapport sans l'entrée en trop.
            self.brut(film, rapport)
            self.rewrite(film, 0, "Une autre phrase.")
            self.assertEqual(len(run(corriger.Voice(), redo=True)["clips"]), 1)
            self.attend(film, "PASS")

    def test_same_sound_cannot_have_two_validated_voices(self):
        kokoro, autre = VALIDES["kokoro"], {**VALIDES["kokoro"], "voice": "am_adam"}
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier = rapport["clips"][0]
            (film / "voice2.wav").unlink()

            def decrire(nom, *voix):
                demande = fiche(kokoro, voix[0])
                demande["scenes"][1]["narration"]["audio_ref"] = nom
                self.brut(film, demande, "provenance-manifest.json")
                son = {**premier, "audio_ref": nom, "voice": voix[1]["voice"]}
                self.brut(film, {**rapport, "clips": [premier, son]})

            copies = {
                "copie.wav": lambda chemin: chemin.write_bytes(
                    (film / "voice1.wav").read_bytes()
                ),
                "dur.wav": lambda chemin: os.link(film / "voice1.wav", chemin),
                "lien.wav": lambda chemin: chemin.symlink_to("voice1.wav"),
                "./voice1.wav": lambda chemin: None,
            }
            for nom, poser in copies.items():
                with self.subTest(nom=nom):
                    poser(film / nom)
                    # Chaque entrée est conforme à sa phrase ; l'une des deux voix est fausse.
                    decrire(nom, autre, autre)
                    meme = "scene-2 : même empreinte, autres réglages que scene-1"
                    self.assertEqual(self.attend(film, "UNVERIFIED"), meme)
                    decrire(nom, kokoro, autre)
                    self.attend(film, "FAIL", self.ECART, meme)
                    decrire(nom, kokoro, kokoro)
                    self.attend(film, "PASS")
            # Le même nom cité deux fois : une seule description, comparée à chaque phrase.
            demande = fiche(kokoro, kokoro)
            demande["scenes"][1]["narration"]["audio_ref"] = "voice1.wav"
            self.brut(film, demande, "provenance-manifest.json")
            self.brut(film, {**rapport, "clips": [premier]})
            self.attend(film, "PASS")
            demande["scenes"][1]["narration"]["voice_settings"] = autre
            self.brut(film, demande, "provenance-manifest.json")
            detail = self.attend(film, "FAIL", 'scene-2 : voice attendu "am_adam", lu')
            self.assertNotIn("scene-1", detail)

    def test_same_sound_is_compared_on_every_setting_and_between_all_scenes(self):
        """Le même son en scènes 1 et 3, séparées par un autre clip ; un seul réglage diffère."""
        kokoro = VALIDES["kokoro"]
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            (film / "voice3.wav").write_bytes((film / "voice1.wav").read_bytes())
            son = {**rapport["clips"][0], "audio_ref": "voice3.wav"}
            demande = fiche(kokoro, kokoro)
            demande["scenes"].append(scene(3, 9.0))
            for change in (
                {"seed": 7},
                {"speed": 1.3},
                {"lang": "a"},
                {"voice": "B"},
                {},
            ):
                with self.subTest(change=change):
                    reglages = {"voice_settings": {**kokoro, **change}}
                    demande["scenes"][2]["narration"].update(reglages)
                    self.brut(film, demande, "provenance-manifest.json")
                    clips = [*rapport["clips"], {**son, **change}]
                    self.brut(film, {**rapport, "clips": clips})
                    detail = self.attend(film, "UNVERIFIED" if change else "PASS")
                    if change:
                        meme = "scene-3 : même empreinte, autres réglages que scene-1"
                        self.assertEqual(detail, meme)

    def test_private_setting_name_common_to_both_documents_is_not_copied(self):
        cle = "dossier/PRIVE.wav"
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            self.demander(film, VALIDES["kokoro"], {**VALIDES["kokoro"], cle: "a"})
            for lu, statut in (
                ("b", "FAIL"),
                (None, "UNVERIFIED"),
                ("a", "UNVERIFIED"),
            ):
                with self.subTest(lu=lu):
                    self.second(film, rapport, **{cle: lu})
                    extrait = "un nom non recopié"
                    if lu != "a":
                        extrait = f"scene-2 : {extrait} attendu une valeur non recopiée"
                    self.attend(film, statut, extrait)
                    self.assertNotIn("PRIVE", json.dumps(self.juger(film)))

    def test_speed_without_object_says_nothing_of_the_voice(self):
        for nom in ("libra", "qwen"):
            graine = {"seed": 0}
            with self.dit(nom, graine, graine) as (film, _):
                # Aucune voix validée : le débit est sans objet, les réglages restent à prouver.
                self.attend(film, "UNVERIFIED", "scene-1 : réglages du rapport de voix")
                self.assertEqual(self.juger(film)["debit_voix"][0], "NOT_APPLICABLE")
                # Un débit écrit sur une entrée en trop ne concerne aucune phrase de la fiche.
                rapport = self.lire(film)
                autre = {"audio_ref": "voice3.wav", "speed": 1.3}
                clips = [*rapport["clips"], autre]
                self.brut(film, {**rapport, "clips": clips})
                self.attend(film, "UNVERIFIED", self.EN_TROP + "3")
                self.assertEqual(self.juger(film)["debit_voix"][0], "NOT_APPLICABLE")
                self.demander(film, graine, None)
                self.assertNotIn("debit_voix", self.juger(film))

    def test_malformed_entry_never_hides_a_proven_gap(self):
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier, second = rapport["clips"]
            faux = {**second, "voice": "am_adam"}
            sans_nom = {k: v for k, v in premier.items() if k != "audio_ref"}
            entrees = [None, 3, True, "voice1.wav", [], ["audio_ref"], {}, sans_nom]
            noms = (None, 3, [], {"audio_ref": "voice1.wav"})
            entrees += [{**premier, "audio_ref": nom} for nom in noms]
            for entree in entrees:
                with self.subTest(entree=entree):
                    self.brut(film, {**rapport, "clips": [entree, faux]})
                    illisible = "entrées illisibles du rapport de voix : "
                    absent = "scene-1 : clip absent du rapport de voix"
                    self.attend(film, "FAIL", self.ECART, illisible + "1", absent)
                    self.brut(film, {**rapport, "clips": [entree, second]})
                    detail = self.attend(film, "UNVERIFIED", illisible + "1", absent)
                    self.assertNotIn("scene-2", detail)
                    # En trop : les deux scènes sont décrites, le rapport reste abîmé.
                    clips = [premier, entree, second, entree]
                    self.brut(film, {**rapport, "clips": clips})
                    self.assertEqual(
                        self.attend(film, "UNVERIFIED"), illisible + "2, 4"
                    )
            for liste in (None, 3, True, "voice1.wav", {}, premier):
                with self.subTest(liste=liste):
                    self.brut(film, {**rapport, "clips": liste})
                    self.attend(
                        film,
                        "UNVERIFIED",
                        "liste des clips du rapport de voix illisible",
                        "scene-1 : clip absent du rapport de voix",
                    )
            # Une valeur ou une empreinte abîmée sur la première scène seulement.
            for abime in (
                {"sha256": None},
                {"sha256": [premier["sha256"]]},
                {"engine": []},
                {"engine": {"nom": "libra-tts"}},
                {"voice": None},
            ):
                with self.subTest(abime=abime):
                    clips = [{**premier, **abime}, faux]
                    self.brut(film, {**rapport, "clips": clips})
                    self.attend(film, "FAIL", self.ECART, "scene-1 : ")
            # Un clip que le disque refuse de lire.
            self.brut(film, {**rapport, "clips": [premier, faux]})
            for geste in ("is_file", "read_bytes"):
                vrai = getattr(Path, geste)

                def refuser(chemin, vrai=vrai):
                    if chemin.name == "voice1.wav":
                        raise PermissionError(13, "Permission denied", str(chemin))
                    return vrai(chemin)

                with self.subTest(geste=geste), mock.patch.object(Path, geste, refuser):
                    self.attend(film, "FAIL", self.ECART, "scene-1 : clip illisible")

    def test_malformed_entry_never_hides_a_changed_sentence_or_clip(self):
        """Le contrôle `synthese` lit le même rapport : chaque entrée y est aussi lue seule."""
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier, second = rapport["clips"]
            ecarts = (
                ({"text": "Autre."}, "voice2.wav : texte changé depuis la voix"),
                ({"spoken": "Autre."}, "voice2.wav : prononciation changée depuis"),
                ({"sha256": "0" * 64}, "voice2.wav : clip remplacé depuis la voix"),
            )
            sans = [
                {k: v for k, v in premier.items() if k != cle}
                for cle in ("text", "sha256", "audio_ref")
            ]
            illisible = "entrées illisibles du rapport de voix : 1"
            incomplete = "voice1.wav : entrée incomplète dans le rapport de voix"
            for entree, manque in (
                (None, illisible),
                (["audio_ref"], illisible),
                ({**premier, "audio_ref": []}, illisible),
                (sans[2], illisible),
                (sans[0], incomplete),
                (sans[1], incomplete),
            ):
                for change, ecart in ecarts:
                    with self.subTest(entree=entree, change=change):
                        clips = [entree, {**second, **change}]
                        self.brut(film, {**rapport, "clips": clips})
                        statut, detail = self.juger(film)["synthese"]
                        self.assertEqual(statut, "FAIL", detail)
                        self.assertIn(ecart, detail)
                        self.assertIn(manque, detail)
                with self.subTest(entree=entree, seule=True):
                    self.brut(film, {**rapport, "clips": [entree, second]})
                    statut, detail = self.juger(film)["synthese"]
                    self.assertEqual(statut, "UNVERIFIED", detail)
                    self.assertIn(manque, detail)
                    self.assertNotIn("voice2.wav", detail)
            self.brut(film, {**rapport, "clips": {}})
            self.assertEqual(
                self.juger(film)["synthese"],
                (
                    "UNVERIFIED",
                    "liste des clips du rapport de voix illisible ; "
                    "voice1.wav : absent du rapport de voix ; "
                    "voice2.wav : absent du rapport de voix",
                ),
            )
            # Un clip que le disque refuse de lire : ni écart perdu, ni chemin du poste recopié.
            self.second(film, rapport, sha256="0" * 64)
            lire = Path.read_bytes

            def refuser(chemin):
                if chemin.name == "voice1.wav":
                    raise PermissionError(13, "Permission denied", str(chemin))
                return lire(chemin)

            with mock.patch.object(Path, "read_bytes", refuser):
                self.assertEqual(
                    self.juger(film)["synthese"],
                    (
                        "FAIL",
                        "voice2.wav : clip remplacé depuis la voix ; "
                        "voice1.wav : clip illisible en local",
                    ),
                )

    def test_value_that_says_nothing_is_not_a_certain_gap(self):
        infini = float("inf")
        douteuses = {
            "voice": [
                "", "   ", "\t\n", "\u00a0", "\u200b", "-", "\ud800", "ff_siwis\u200b",
                "am_adam\ud800", None, [], ["am_adam"], {}, True, 3,
            ],
            "lang": ["", "   ", None, 1],
            "speed": [
                None, [], [1.3], {}, True, "", "1.3", infini, -infini, float("nan"),
            ],
            "seed": ["", "0", None, False, infini],
        }  # fmt: skip
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            for cle, valeurs in douteuses.items():
                for valeur in valeurs:
                    with self.subTest(cle=cle, valeur=valeur):
                        self.second(film, rapport, **{cle: valeur})
                        detail = self.attend(
                            film, "UNVERIFIED", f"scene-2 : {cle} attendu", "autrement"
                        )
                        self.assertNotIn("scene-1", detail)
            # Un autre mot reste un écart, même suivi d'un blanc.
            for valeur in (" am_adam", "am_adam\n", "am_adam\u00a0"):
                with self.subTest(autre_mot=valeur):
                    self.second(film, rapport, voice=valeur)
                    self.attend(film, "FAIL", "scene-2 : voice attendu")
            # Deux nombres différents, même démesurés, sont un écart ; le détail reste court.
            self.second(film, rapport, speed=10**400)
            detail = self.attend(film, "FAIL", "scene-2 : speed attendu 1.2, lu une")
            self.assertLess(len(detail), 100)
        with self.dit("qwen") as (film, _):
            self.second(film, self.lire(film), voice_sha256="")
            self.attend(film, "UNVERIFIED", "scene-2 : voice_sha256 attendu")

    def test_same_value_of_the_wrong_nature_on_both_sides_is_unverified(self):
        # Écrites à l'identique : elles ne prouvent rien de plus que d'un seul côté.
        fausses = {
            "voice": [3, "-", "ff_siwis\u200b", "ff_siwis\ud800"],
            "lang": [1],
            "speed": ["1.2", float("inf"), float("nan")],
            "seed": ["20261123"],
        }
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            for cle, valeurs in fausses.items():
                for valeur in valeurs:
                    with self.subTest(cle=cle, valeur=valeur):
                        demande = {**VALIDES["kokoro"], cle: valeur}
                        self.demander(film, VALIDES["kokoro"], demande)
                        self.second(film, rapport, **{cle: valeur})
                        self.attend(film, "UNVERIFIED", f"scene-2 : {cle} attendu")
                        # Dans la fiche seule : l'auteur n'a rien demandé de lisible.
                        self.second(film, rapport)
                        self.attend(film, "UNVERIFIED", f"scene-2 : {cle} attendu")
            # Deux textes différents là où un nombre est attendu : 1.2 et 1.20 sont égaux.
            demande = {**VALIDES["kokoro"], "speed": "1.2"}
            self.demander(film, VALIDES["kokoro"], demande)
            self.second(film, rapport, speed="1.20")
            self.attend(film, "UNVERIFIED", "scene-2 : speed attendu", "autrement")

    def test_human_recording_with_synthesis_settings_is_unverified(self):
        for nom in corriger.VOICES:
            with self.dit(nom) as (film, _):
                rapport = self.lire(film)
                for voix in (HUMAIN["voice"], "Enregistrement Humain", "voix humaine"):
                    with self.subTest(marqueur=voix):
                        demande = {**VALIDES[nom], "voice": voix}
                        self.demander(film, VALIDES[nom], demande)
                        self.second(film, rapport, voice=voix)
                        detail = self.attend(
                            film, "UNVERIFIED", "scene-2 : prise humaine non prouvée"
                        )
                        self.assertNotIn("scene-1", detail)

    def test_broken_unicode_never_prevents_the_report(self):
        casse = "\ud800"
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            for change, extrait in (
                ({"voice": casse}, "scene-2 : voice attendu"),
                ({"voice": [casse]}, "scene-2 : voice attendu"),
                ({casse: 1}, "scene-2 : réglages du rapport de voix non validés"),
                (
                    {"engine": casse},
                    "scene-2 : réglages du rapport de voix non validés",
                ),
                ({"audio_ref": casse}, "scene-2 : clip absent du rapport de voix"),
                ({"sha256": casse}, "scene-2 : empreinte du clip absente ou illisible"),
            ):
                with self.subTest(change=change):
                    self.second(film, rapport, **change)
                    self.attend(film, "UNVERIFIED", extrait)
                    ecrit = self.lire(film.parent, "recette.json")
                    self.assertEqual(ecrit["controles"][3]["controle"], "reglages_voix")
                    self.assertIn(extrait, ecrit["controles"][3]["detail"])
            # Le même réglage au nom illisible, des deux côtés ; puis un nom de scène illisible.
            self.demander(film, VALIDES["kokoro"], {**VALIDES["kokoro"], casse: 1})
            self.second(film, rapport, **{casse: 1})
            self.attend(film, "UNVERIFIED", "scene-2 : réglages inconnus de cette")
            demande = fiche(None, VALIDES["kokoro"])
            demande["scenes"][0]["scene_id"] = casse
            self.brut(film, demande, "provenance-manifest.json")
            self.brut(film, rapport)
            self.attend(film, "UNVERIFIED", "aucune voix validée dans la fiche : ")
            # La commande affiche aussi ce nom : un terminal UTF-8 refuserait le caractère brut.
            affiche = subprocess.run(
                [sys.executable, "-B", CHAIN / "recette.py", film]
                + ["--rapport", film.parent / "affiche.json"],
                env={**os.environ, "PYTHONIOENCODING": "utf-8:strict"},
                capture_output=True,
                encoding="utf-8",
                check=False,
            )
            self.assertNotIn("Traceback", affiche.stderr)
            self.assertIn("aucune voix validée dans la fiche : \\ud800", affiche.stdout)
            # Nom du clip et nom du film : la recette écrit son rapport, et il se relit.
            demande = fiche(VALIDES["kokoro"], VALIDES["kokoro"])
            demande["scenes"][0]["narration"]["audio_ref"] = casse
            demande["film"]["id"] = casse
            self.brut(film, demande, "provenance-manifest.json")
            self.attend(film, "UNVERIFIED", "scene-1 : clip absent du rapport de voix")
            ecrit = self.lire(film.parent, "recette.json")
            self.assertEqual(ecrit["film"], casse)

    def test_unexpected_value_is_named_without_being_copied(self):
        prives = (
            {"ref_text": "PRIVE fictif", "path": "/dossier/PRIVE/voix.wav"},
            ["PRIVE"],
            "/dossier/PRIVE/voix.wav",
            "~/PRIVE.wav",
            "dossier/PRIVE/voix.wav",
            "dossier/PRIVE.wav",
            "C:\\PRIVE",
            "file:PRIVE",
            "Une phrase PRIVE de référence.",
            "PRIVE@exemple",
            "PRIVE" * 4000,
        )
        with self.dit("qwen") as (film, _):
            valide, rapport = VALIDES["qwen"], self.lire(film)
            for prive in prives:
                statut = "FAIL" if isinstance(prive, str) else "UNVERIFIED"
                for cle in ("voice", "lang", "voice_sha256", "ref_text"):
                    with self.subTest(prive=str(prive)[:30], cle=cle):
                        demande = {"ref_text": "public", **valide}
                        self.demander(film, valide, demande)
                        self.second(film, rapport, **{cle: prive})
                        detail = self.attend(film, statut, f"scene-2 : {cle} attendu")
                        self.assertIn("valeur non recopiée", detail)
                        self.assertNotIn("PRIVE", json.dumps(self.juger(film)))
            self.demander(film, valide, valide)
            for prive in prives[2:]:
                with self.subTest(nom_de_reglage=prive[:30]):
                    self.second(film, rapport, **{prive: 1})
                    self.attend(film, "UNVERIFIED", "non validés : un nom non recopié")
                    self.assertNotIn("PRIVE", json.dumps(self.juger(film)))
            # La valeur d'un réglage inconnu n'est jamais recopiée, même en un mot.
            self.demander(film, valide, {**valide, "ref_text": "PRIVE"})
            self.second(film, rapport, ref_text="PRIVE2")
            self.attend(film, "FAIL", "scene-2 : ref_text attendu une valeur non")
            self.assertNotIn("PRIVE", json.dumps(self.juger(film)))
            # La nature d'une valeur tue est dite, et les bornes sont exactes.
            self.demander(film, valide, valide)
            for valeur, dite in (
                ({"a": 1}, "(objet)"),
                (["a"], "(liste)"),
                (True, "(vrai ou faux)"),
                (None, "(null)"),
                (float("inf"), "(nombre)"),
                ("x" * 64, f'lu "{"x" * 64}"'),
                ("x" * 65, "(texte, longueur 65)"),
                ("l'eau.2-b_c", 'lu "l\'eau.2-b_c"'),
                ("l’eau", 'lu "l’eau"'),
                (".cache", "(texte, longueur 6)"),
                ("zoé", 'lu "zoé"'),
            ):
                with self.subTest(valeur=valeur):
                    self.second(film, rapport, voice=valeur)
                    self.assertIn(dite, self.juger(film)["reglages_voix"][1])
            for cle, dit in (
                ("Style2", "Style2"),
                ("k" * 40, "k" * 40),
                ("k" * 41, "un nom non recopié"),
                ("réglé", "un nom non recopié"),
            ):
                with self.subTest(nom=cle):
                    self.second(film, rapport, **{cle: 1})
                    detail = self.attend(film, "UNVERIFIED")
                    self.assertTrue(detail.endswith(f"non validés : {dit}"), detail)
            # Un modèle s'écrit en deux parties ; un chemin n'en est pas un.
            self.demander(film, valide, valide)
            self.second(film, rapport, model="Autre/Modele")
            self.attend(film, "FAIL", 'lu "Autre/Modele"')
            self.second(film, rapport, model="dossier/PRIVE/modele")
            self.attend(film, "FAIL", "model attendu", "lu une valeur non recopiée")
            self.assertNotIn("PRIVE", json.dumps(self.juger(film)))
            # Limite écrite : un chemin en deux parties a la forme d'un modèle.
            self.second(film, rapport, model="dossier/prise.wav")
            self.attend(film, "FAIL", 'lu "dossier/prise.wav"')

    def test_model_and_revision_missing_on_both_sides_are_unverified(self):
        for nom in ("libra", "qwen"):
            with self.dit(nom) as (film, _):
                tus = ("model", "model_revision")
                demande = {k: v for k, v in VALIDES[nom].items() if k not in tus}
                self.demander(film, demande, demande)
                rapport = self.lire(film)
                self.brut(film, {k: v for k, v in rapport.items() if k not in tus})
                self.attend(
                    film,
                    "UNVERIFIED",
                    "scene-1 : réglages ni validés ni annoncés : model, model_revision",
                    "scene-2 : réglages ni validés ni annoncés : model, model_revision",
                )

    def test_speed_has_no_tolerance(self):
        with self.dit("kokoro") as (film, _):
            texte = (film / REPORT).read_text()
            for lu in ("1.200001", "1.20000000000001", "1.2000000000000002", "1.19999"):
                with self.subTest(lu=lu):
                    (film / REPORT).write_text(texte.replace(": 1.2,", f": {lu},"))
                    self.attend(film, "FAIL", f"scene-1 : speed attendu 1.2, lu {lu}")
            # Limite écrite : au-delà de 15 chiffres, deux décimaux peuvent se lire pareil.
            for lu in ("1.20000000000000001", "1.20", "12e-1"):
                with self.subTest(lu=lu):
                    (film / REPORT).write_text(texte.replace(": 1.2,", f": {lu},"))
                    self.assertIn(lu, (film / REPORT).read_text())
                    self.attend(film, "PASS")

    def test_other_apostrophe_is_neither_accepted_nor_refused(self):
        droite, courbe = (
            {**VALIDES["kokoro"], "voice": voix} for voix in ("d'où", "d’où")
        )
        with self.dit("kokoro", droite, courbe) as (film, _):
            rapport = self.lire(film)
            for lu, scene_ok, autre in (("d'où", 1, 2), ("d’où", 2, 1)):
                with self.subTest(lu=lu):
                    self.brut(film, {**rapport, "voice": lu})
                    detail = self.attend(
                        film,
                        "UNVERIFIED",
                        f"scene-{autre} : voice attendu",
                        "autrement",
                    )
                    self.assertNotIn(f"scene-{scene_ok}", detail)

    def test_sound_films_with_unusual_names_or_engines_pass(self):
        kokoro, libra = VALIDES["kokoro"], VALIDES["libra"]
        with self.dit("kokoro", kokoro, libra) as (film, _):
            # Deux moteurs dans un film : chaque clip porte ses réglages.
            premier, second = self.lire(film)["clips"]
            clips = [{**premier, **kokoro}, {**second, **libra}]
            self.brut(film, {"clips": clips})
            self.attend(film, "PASS")
            self.assertNotIn("debit_voix", self.juger(film))
            # Le clip est un lien vers un autre dossier, sous un nom inhabituel.
            nom = "l’été %d {2}.wav"
            (film / "voice2.wav").rename(film.parent / "son.wav")
            (film / nom).symlink_to(film.parent / "son.wav")
            demande = fiche(kokoro, libra)
            demande["scenes"][1]["narration"]["audio_ref"] = nom
            self.brut(film, demande, "provenance-manifest.json")
            clips[1]["audio_ref"] = nom
            self.brut(film, {"clips": clips})
            self.attend(film, "PASS")
            # Une voix enregistrée porte le nom que l'auteur a donné à son dossier.
            voix = {"voice": "Voix d’essai (n° 2)"}
            demande["scenes"][0]["narration"]["voice_settings"].update(voix)
            self.brut(film, demande, "provenance-manifest.json")
            clips[0].update(voix)
            self.brut(film, {"clips": clips})
            self.attend(film, "PASS")

    def test_limits_that_still_pass_or_stay_unverified(self):
        """Écrites dans le README et le rapport."""
        with self.dit("kokoro") as (film, _):
            rapport = self.lire(film)
            premier, second = rapport["clips"]
            # La vraisemblance n'est pas jugée : débit nul et voix inventée, des deux côtés.
            invente = {**VALIDES["kokoro"], "voice": "inexistante", "speed": 0}
            self.demander(film, VALIDES["kokoro"], invente)
            self.second(film, rapport, voice="inexistante", speed=0)
            self.attend(film, "PASS")
            self.demander(film, VALIDES["kokoro"], VALIDES["kokoro"])
            # Sans empreinte sur son entrée, rien ne relie le clip au rapport : l'autre voix n'est
            # pas un écart prouvé.
            faux = {**second, "voice": "am_adam"}
            sans = {k: v for k, v in faux.items() if k != "sha256"}
            self.brut(film, {**rapport, "clips": [premier, sans]})
            detail = self.attend(film, "UNVERIFIED", "scene-2 : empreinte du clip")
            self.assertNotIn("am_adam", detail)
            # Un clip décrit deux fois n'est pas comparé, même si les deux descriptions s'écartent.
            self.brut(film, {**rapport, "clips": [premier, faux, faux]})
            self.attend(film, "UNVERIFIED", "scene-2 : clip décrit 2 fois")
            # Un mot simple est recopié, quel que soit son sens.
            self.second(film, rapport, voice="prenom_fictif")
            self.attend(film, "FAIL", 'lu "prenom_fictif"')
            # Un nombre trop petit pour un flottant se lit 0.
            nulle = {**VALIDES["kokoro"], "seed": 0}
            self.demander(film, nulle, nulle)
            texte = json.dumps({**rapport, "seed": 0})
            for lu, statut in (("1e-500", "PASS"), ("1e-300", "FAIL")):
                with self.subTest(graine=lu):
                    (film / REPORT).write_text(
                        texte.replace('"seed": 0', f'"seed": {lu}')
                    )
                    self.assertIn(lu, (film / REPORT).read_text())
                    self.attend(film, statut)
            # Une voix de synthèse dont le nom contient « humain » passe pour une prise humaine.
            demande = {**VALIDES["kokoro"], "voice": "surhumain"}
            self.demander(film, VALIDES["kokoro"], demande)
            self.second(film, rapport, voice="surhumain")
            self.attend(film, "UNVERIFIED", "scene-2 : prise humaine non prouvée")
            # Un marqueur qui ne le contient pas passe pour une voix de synthèse.
            demande = {**VALIDES["kokoro"], "voice": "prise au micro"}
            self.demander(film, VALIDES["kokoro"], demande)
            self.second(film, rapport, voice="prise au micro")
            self.attend(film, "PASS")


if __name__ == "__main__":
    unittest.main()
