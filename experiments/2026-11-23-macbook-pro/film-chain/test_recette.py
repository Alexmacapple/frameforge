"""Recette du film livré : un film sain passe, chaque défaut volontaire est nommé.

Les films d'essai sont fabriqués par FFmpeg : quatre secondes, deux gestes, deux phrases. Le
résultat du premier geste apparaît à 1 s, celui du second à 3 s. Aucun rendu HyperFrames.
"""

import contextlib
import hashlib
import importlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
recette = importlib.import_module("recette")
build = importlib.import_module("build_from_fiche")

FOND = "color=c=0x336699:size=640x360:rate=30:duration=4"
PREMIER = r"drawbox=x=100:y=40:w=120:h=60:color=white:t=fill:enable='gte(t,1)'"
SECOND = r"drawbox=x=400:y=40:w=120:h=60:color=white:t=fill:enable='gte(t,3)'"
VOIX = r"between(t\,0.7\,1.4)+between(t\,2.7\,3.4)"


def ffmpeg(*arguments):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *arguments], check=True)


def video(cible, image, voix=None, *options):
    son = (
        ["-f", "lavfi", "-i", f"aevalsrc=0.3*sin(2*PI*220*t)*({voix}):d=4:s=48000"]
        if voix
        else []
    )
    ffmpeg(
        "-f", "lavfi", "-i", image, *son, "-c:v", "libx264", "-preset", "ultrafast",
        "-pix_fmt", "yuv420p", "-c:a", "aac", *options, str(cible),
    )  # fmt: skip


def scene(rang, debut):
    return {
        "scene_id": f"scene-{rang}",
        "shot_type": "continuous_action",
        "gesture_events": [f"clic_{rang}", f"resultat_{rang}"],
        "result": {
            "event": f"resultat_{rang}",
            "observed_key": f"cle_{rang}",
            "expected": True,
        },
        "narration": {
            "text": f"Phrase numéro {rang}.",
            "audio_ref": f"voice{rang}.wav",
            "start_s": debut,
            "duration_s": 1.2,
        },
        "caption": {"start_s": debut, "end_s": debut + 1.3},
        "evidence_status": "observed",
    }


class RecetteTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.film = Path(dossier.name) / "film"
        self.film.mkdir()
        self.rapport = Path(dossier.name) / "recette.json"
        (self.film / "page.html").write_text("page")
        video(self.film / "capture.mp4", f"{FOND},{PREMIER},{SECOND}")
        for rang in (1, 2):
            ffmpeg(
                "-f", "lavfi", "-i", "sine=220:d=1.2", str(self.film / f"voice{rang}.wav")
            )  # fmt: skip
        (self.film / "capture-events.json").write_text(
            json.dumps(
                {
                    "events": [
                        {"name": nom, "script_s": instant}
                        for nom, instant in (
                            ("clic_1", 0.95), ("resultat_1", 1.0),
                            ("clic_2", 2.95), ("resultat_2", 3.0),
                        )
                    ],
                    "observed": {"cle_1": True, "cle_2": True},
                }
            )
        )  # fmt: skip
        self.fiche = {
            "manifest_version": 1,
            "pins_ref": "input-pins.json",
            "film": {
                "id": "essai",
                "duration_s": 4,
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
                "sha256": hashlib.sha256(b"page").hexdigest(),
                "authorization": "Page d'essai.",
                "captured_on": "2026-12-26",
            },
            "capture": {
                "media_ref": "capture.mp4",
                "events_ref": "capture-events.json",
            },
            "scenes": [scene(1, 0.5), scene(2, 2.5)],
        }
        for nom, texte in build.render(self.fiche).items():
            (self.film / nom).write_text(texte)
        self.figer()
        self.livrer()

    def figer(self):
        (self.film / "provenance-manifest.json").write_text(json.dumps(self.fiche))
        noms = ("capture.mp4", "voice1.wav", "voice2.wav", "transcript.txt",
                "captions.srt", "captions.vtt")  # fmt: skip
        pins = {
            nom: hashlib.sha256((self.film / nom).read_bytes()).hexdigest()
            for nom in noms
            if (self.film / nom).exists()
        }
        (self.film / "input-pins.json").write_text(json.dumps(pins))

    def livrer(self, image=f"{FOND},{PREMIER},{SECOND}", voix=VOIX, *options):
        video(self.film / "film.mp4", image, voix, *options)

    def lancer(self, **options):
        self.rapport.unlink(missing_ok=True)
        rapport = recette.recetter(self.film, self.rapport, **options)
        return rapport, {c["controle"]: c for c in rapport["controles"]}

    def refuse(self, controle, extrait=""):
        rapport, controles = self.lancer()
        self.assertEqual(controles[controle]["statut"], "FAIL", controles[controle])
        self.assertIn(extrait, controles[controle]["detail"])
        self.assertEqual(rapport["statut"], "FAIL")

    def test_healthy_film_has_no_failure(self):
        rapport, controles = self.lancer()
        echecs = [c for c in rapport["controles"] if c["statut"] == "FAIL"]
        self.assertEqual(echecs, [])
        for nom in ("sorties", "decodage", "duree", "voix", "gestes", "metadonnees"):
            self.assertEqual(controles[nom]["statut"], "PASS", controles[nom])
        # Personne n'a regardé ni écouté : la recette ne vaut pas une validation.
        self.assertEqual(rapport["statut"], "UNVERIFIED")
        self.assertEqual(controles["revue_humaine"]["statut"], "UNVERIFIED")
        self.assertEqual(controles["inserts"]["statut"], "NOT_APPLICABLE")
        empreinte = hashlib.sha256((self.film / "film.mp4").read_bytes()).hexdigest()
        self.assertEqual(rapport["film_sha256"], empreinte)
        self.assertEqual(json.loads(self.rapport.read_text()), rapport)

    def test_each_missing_or_empty_output_fails(self):
        for nom in ("film.mp4", "captions.srt", "captions.vtt", "transcript.txt"):
            contenu = (self.film / nom).read_bytes()
            for etat in ("absent", "vide"):
                with self.subTest(nom=nom, etat=etat):
                    (self.film / nom).unlink()
                    if etat == "vide":
                        (self.film / nom).touch()
                    self.refuse("sorties", nom)
                    (self.film / nom).write_bytes(contenu)

    def test_vtt_not_declared_fails(self):
        self.fiche["film"]["caption_refs"] = ["captions.srt"]
        self.figer()
        self.refuse("sorties", ".vtt")

    def test_damaged_film_fails(self):
        chemin = self.film / "film.mp4"
        octets = bytearray(chemin.read_bytes())
        debut = octets.index(b"mdat") + 200
        octets[debut : debut + 4000] = b"\x00" * 4000
        chemin.write_bytes(octets)
        self.refuse("decodage")

    def test_short_film_fails(self):
        self.livrer(f"{FOND},{PREMIER},{SECOND}", VOIX, "-t", "3.5")
        self.refuse("duree")

    def test_word_cut_at_the_end_of_its_slot_fails(self):
        self.livrer(voix=r"between(t\,0.7\,1.7)+between(t\,2.7\,3.4)")
        self.refuse("voix", "voix_coupee:1")

    def test_brief_click_at_the_end_of_a_slot_is_accepted(self):
        self.livrer(voix=VOIX + r"+between(t\,1.67\,1.69)")
        self.assertEqual(self.lancer()[1]["voix"]["statut"], "PASS")

    def test_voice_made_from_an_older_text_fails(self):
        clips = [
            {
                "audio_ref": s["narration"]["audio_ref"],
                "text": s["narration"]["text"],
                "sha256": hashlib.sha256(
                    (self.film / s["narration"]["audio_ref"]).read_bytes()
                ).hexdigest(),
            }
            for s in self.fiche["scenes"]
        ]
        rapport = self.film / "narration-synthesis.json"
        rapport.write_text(json.dumps({"clips": clips}))
        self.assertEqual(self.lancer()[1]["synthese"]["statut"], "PASS")
        clips[1]["text"] = "Ancienne phrase."
        rapport.write_text(json.dumps({"clips": clips}))
        self.refuse("synthese", "voice2.wav : texte changé")
        rapport.write_text("[]")
        self.assertEqual(self.lancer()[1]["synthese"]["statut"], "UNVERIFIED")

    def test_missing_sentence_fails(self):
        self.livrer(voix=r"between(t\,0.7\,1.4)")
        self.refuse("voix", "voix_absente:2")

    def test_shifted_sound_fails(self):
        self.livrer(voix=r"between(t\,1.7\,2.4)+between(t\,2.7\,3.4)")
        self.refuse("voix", "son_hors_creneau")

    def test_long_silence_inside_a_sentence_is_to_be_heard(self):
        self.fiche["scenes"] = [scene(1, 0.5)]
        self.fiche["scenes"][0]["narration"]["duration_s"] = 3.0
        self.livrer(voix=r"between(t\,0.7\,1.2)+between(t\,2.9\,3.3)")
        mesures = recette.content_check.measure(self.film / "film.mp4")
        echecs, alertes = recette.voix(mesures, self.fiche["scenes"])
        self.assertEqual(echecs, [])
        self.assertIn("silence_interne:1", " ".join(alertes))

    def test_sentence_cut_long_before_its_end_is_to_be_heard(self):
        self.fiche["scenes"] = [scene(1, 0.5)]
        self.fiche["scenes"][0]["narration"]["duration_s"] = 3.0
        self.livrer(voix=r"between(t\,0.7\,1.7)")
        mesures = recette.content_check.measure(self.film / "film.mp4")
        echecs, alertes = recette.voix(mesures, self.fiche["scenes"])
        self.assertEqual(echecs, [])
        self.assertIn("silence_interne:1", " ".join(alertes))

    def test_sound_track_ending_after_the_last_sentence_is_accepted(self):
        self.livrer(f"{FOND},{PREMIER},{SECOND}", VOIX, "-af", "atrim=0:3.75")
        self.assertEqual(self.lancer()[1]["voix"]["statut"], "PASS")

    def test_final_silence_is_counted_once(self):
        for silences, attendu in (
            ([(0, 1), (3, 3.5)], [(0, 1), (3, 4)]),
            ([(0, 1), (3, 4)], [(0, 1), (3, 4)]),
            ([(0, 1)], [(0, 1), (3.5, 4)]),
        ):
            mesures = {"silences": silences, "duration_s": 4}
            self.assertEqual(recette.silences_du_film(mesures, 3.5), attendu)

    def test_film_without_picture_is_reported(self):
        ffmpeg("-f", "lavfi", "-i", "sine=220:d=4", "-c:a", "aac",
               str(self.film / "film.mp4"))  # fmt: skip
        self.refuse("duree", "piste vidéo absente")
        self.assertTrue(self.rapport.is_file())

    def test_unreadable_transcript_is_reported(self):
        (self.film / "transcript.txt").write_bytes(b"\xff\xfe\xe9")
        self.figer()
        self.refuse("fiche")
        self.assertTrue(self.rapport.is_file())

    def test_result_erased_before_the_end_of_its_subtitle_fails(self):
        bref = SECOND.replace("gte(t,3)", "between(t,3,3.45)")
        self.livrer(f"{FOND},{PREMIER},{bref}")
        self.refuse("gestes", "scene-2 : résultat effacé")

    def test_pictures_are_kept_and_never_mixed_with_another_film(self):
        images = self.film.parent / "images"
        self.lancer(images=images)
        self.assertEqual(
            sorted(p.name for p in images.iterdir()),
            [f"scene-{n}-{m}.png" for n in (1, 2) for m in ("apres", "avant")],
        )
        with self.assertRaisesRegex(ValueError, "dossier_images_non_vide"):
            self.lancer(images=images)

    def test_ordinary_class_or_link_is_not_private(self):
        for texte in (
            "task-list-item-checkbox-container-large",
            "https://exemple.fr/home/accueil",
        ):
            for motif in recette.PRIVE.values():
                self.assertIsNone(recette.re.search(motif, texte.encode()), texte)
        for texte in (
            "file:///Users/quelquun/film",
            "=/home/quelquun",
            "sk-" + "a" * 24,
        ):
            self.assertTrue(
                any(
                    recette.re.search(m, texte.encode()) for m in recette.PRIVE.values()
                ),
                texte,
            )

    def test_frozen_picture_during_a_result_fails(self):
        self.livrer(f"{FOND},{PREMIER}")
        self.refuse("gestes", "scene-2")

    def test_late_result_fails(self):
        tardif = SECOND.replace("gte(t,3)", "gte(t,3.6)")
        self.livrer(f"{FOND},{PREMIER},{tardif}")
        self.refuse("gestes", "scene-2")

    def test_result_hidden_by_a_box_fails(self):
        cache = "drawbox=x=380:y=20:w=160:h=100:color=black:t=fill"
        self.livrer(f"{FOND},{PREMIER},{SECOND},{cache}")
        self.refuse("gestes", "scene-2 : résultat masqué")

    def test_still_picture_between_gestures_is_a_pause(self):
        # Deux secondes immobiles entre les gestes : voulu, la capture est immobile aussi.
        self.assertEqual(self.lancer()[1]["gestes"]["statut"], "PASS")

    def test_gesture_without_visible_change_is_unverified(self):
        video(self.film / "capture.mp4", f"{FOND},{PREMIER}")
        self.figer()
        self.livrer(f"{FOND},{PREMIER}")
        controle = self.lancer()[1]["gestes"]
        self.assertEqual(controle["statut"], "UNVERIFIED")
        self.assertIn("scene-2", controle["detail"])

    def test_result_that_only_changes_colour_is_measured(self):
        # Même gris, couleur différente : le message d'attente devient message de succès.
        attente = "drawbox=x=400:y=40:w=120:h=60:color=0xB06030:t=fill"
        succes = "drawbox=x=400:y=40:w=120:h=60:color=0x30966B:t=fill:enable='gte(t,3)'"
        video(self.film / "capture.mp4", f"{FOND},{PREMIER},{attente},{succes}")
        self.figer()
        self.livrer(f"{FOND},{PREMIER},{attente},{succes}")
        self.assertEqual(self.lancer()[1]["gestes"]["statut"], "PASS")
        self.livrer(f"{FOND},{PREMIER},{attente}")
        self.refuse("gestes", "scene-2")

    def test_wait_shortened_without_notice_fails(self):
        # Le film coupe une seconde d'attente que la capture garde : le raccord muet se voit.
        self.livrer(
            f"{FOND},{PREMIER},{SECOND},select='not(between(t,1.5,2.5))',"
            "setpts=N/30/TB,tpad=stop_mode=clone:stop_duration=1.1,trim=0:4"
        )
        self.refuse("gestes", "scene-2 : résultat montré trop tôt")

    def test_black_passage_is_to_be_confirmed(self):
        noir = "drawbox=color=black:t=fill:enable='between(t,2,2.3)'"
        self.livrer(f"{FOND},{PREMIER},{SECOND},{noir}")
        self.assertEqual(self.lancer()[1]["image"]["statut"], "UNVERIFIED")

    def test_shifted_subtitle_fails(self):
        chemin = self.film / "captions.vtt"
        chemin.write_text(chemin.read_text().replace("00:00:00.500", "00:00:00.900"))
        self.figer()
        self.refuse("fiche", "captions")

    def test_one_changed_expectation_fails(self):
        # Même film : seule une attente de la fiche change, le contrôle qui la lit doit réagir.
        for chemin, valeur, controle in (
            (("film", "duration_s"), 5, "duree"),
            (("scenes", 1, "result", "expected"), False, "fiche"),
            (("scenes", 1, "narration", "text"), "Autre phrase.", "fiche"),
        ):
            with self.subTest(chemin=chemin):
                cible = self.fiche
                for cle in chemin[:-1]:
                    cible = cible[cle]
                avant, cible[chemin[-1]] = cible[chemin[-1]], valeur
                self.figer()
                self.refuse(controle)
                cible[chemin[-1]] = avant

    def test_private_path_or_token_fails(self):
        self.livrer(f"{FOND},{PREMIER},{SECOND}", VOIX, "-metadata",
                    "comment=/Users/quelquun/film")  # fmt: skip
        self.refuse("metadonnees", "chemin")
        self.livrer()
        jeton = "ghp_" + "a" * 36
        journal = self.film / "capture-events.json"
        journal.write_text(
            journal.read_text().replace('"events"', f'"note": "{jeton}", "events"')
        )
        self.figer()
        rapport, controles = self.lancer()
        self.assertEqual(controles["metadonnees"]["statut"], "FAIL")
        # Le rapport nomme le fichier, jamais le secret.
        self.assertNotIn(jeton, json.dumps(rapport))

    def test_narration_is_heard_in_the_delivered_film(self):
        entendus = {}

        def ecouter(_moteur, audio, _modele, _ecoutes):
            entendus[audio.name] = audio.stat().st_size
            texte = ["Phrase", "numéro", "un" if audio.name == "1.wav" else "sept"]
            return [{"text": mot, "start": 0.2} for mot in texte]

        with mock.patch.object(recette.controler_narration, "ecouter", ecouter):
            controle = self.lancer(moteur="http://127.0.0.1:1")[1]["parole"]
        self.assertEqual(set(entendus), {"1.wav", "2.wav"})
        self.assertEqual(controle["statut"], "UNVERIFIED")
        self.assertIn("sept", controle["detail"])
        self.assertNotIn("scene-1", controle["detail"])

    def test_absent_listening_engine_is_unverified(self):
        controle = self.lancer(moteur="http://127.0.0.1:1")[1]["parole"]
        self.assertEqual(controle["statut"], "UNVERIFIED")
        self.assertIn("moteur_injoignable", controle["detail"])

    def test_existing_report_is_kept(self):
        self.rapport.write_text("ancien")
        with self.assertRaisesRegex(ValueError, "rapport_deja_present"):
            recette.recetter(self.film, self.rapport)
        self.assertEqual(self.rapport.read_text(), "ancien")

    def test_each_length_defect_is_named(self):
        # Quatre secondes livrées pour cinq annoncées : la durée et le nombre d'images.
        self.assertEqual(
            recette.duree(self.film / "film.mp4", 5),
            ["4.000 s au lieu de 5 s", "120 images décodées au lieu de 150"],
        )

    def test_unreadable_picture_or_extract_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "image illisible à 99.00 s"):
            recette.image(self.film / "film.mp4", 99)
        images = self.film.parent / "dossier-absent"
        with self.assertRaisesRegex(ValueError, "image non gardée : scene-1-avant.png"):
            recette.gestes(self.fiche, self.film, images)
        self.livrer(voix=None)
        with self.assertRaisesRegex(ValueError, "extrait illisible : scene-1"):
            recette.parole(self.fiche, self.film, "http://127.0.0.1:1")

    def test_undated_result_is_to_be_confirmed(self):
        self.fiche["scenes"][1]["result"]["event"] = "inconnu"
        problemes, alertes, vus = recette.gestes(self.fiche, self.film)
        self.assertEqual(
            (problemes, alertes, vus), ([], ["scene-2 : résultat non daté"], 1)
        )

    def test_mail_address_is_to_be_confirmed(self):
        (self.film / "transcript.txt").write_text("Écrire à quelquun@exemple.fr")
        self.assertEqual(
            recette.metadonnees(self.fiche, self.film),
            ([], ["transcript.txt : adresse électronique à confirmer"]),
        )

    def test_malformed_fiche_is_refused(self):
        del self.fiche["film"]["duration_s"]
        self.figer()
        with self.assertRaisesRegex(ValueError, "fiche_illisible : "):
            self.lancer()

    def test_absent_cited_file_is_reported(self):
        absent = FileNotFoundError(2, "absent", "/ailleurs/page.html")
        with mock.patch.object(
            recette.check_manifest, "check_data", side_effect=absent
        ):
            self.refuse("fiche", "fichier cité absent : page.html")

    def test_film_without_sound_fails_for_voice_and_picture(self):
        self.livrer(voix=None)
        self.refuse("voix")
        self.refuse("image")

    def test_film_with_a_second_track_fails(self):
        # Seconde image jouée par défaut, ou second son : la recette n'en juge qu'un.
        film, sain = self.film / "film.mp4", self.film / "sain.mp4"
        film.rename(sain)
        autre = "testsrc=size=640x360:rate=30:duration=4"
        for entree, options in (
            (autre, ("-map", "0:v", "-map", "1:v", "-map", "0:a", "-c", "copy",
                    "-c:v:1", "libx264", "-disposition:v:0", "0",
                    "-disposition:v:1", "default")),
            ("sine=660:d=4", ("-map", "0", "-map", "1", "-c:v", "copy", "-c:a", "aac",
                              "-disposition:a:1", "descriptions")),
        ):  # fmt: skip
            with self.subTest(entree=entree):
                ffmpeg(
                    "-i", str(sain), "-f", "lavfi", "-i", entree, *options, str(film)
                )
                self.refuse("voix", "pistes_en_trop")
                self.refuse("image", "pistes_en_trop")

    def test_unheard_narration_is_unverified(self):
        controle = self.lancer()[1]["parole"]
        self.assertEqual(controle["statut"], "UNVERIFIED")
        self.assertIn("non demandée", controle["detail"])

    def test_approval_is_only_worth_for_the_approved_file(self):
        film = self.film / "film.mp4"
        self.fiche["film"]["approval"] = {"status": "REVIEWED", "ref": "accord.md"}
        for approuve, statut in (
            (hashlib.sha256(film.read_bytes()).hexdigest(), "PASS"),
            ("0" * 64, "UNVERIFIED"),
        ):
            with self.subTest(statut=statut):
                self.fiche["film"]["output_sha256"] = approuve
                self.figer()
                self.assertEqual(self.lancer()[1]["revue_humaine"]["statut"], statut)

    def test_exit_codes(self):
        def code():
            self.rapport.unlink(missing_ok=True)
            arguments = ["recette.py", str(self.film), "--rapport", str(self.rapport)]
            with (
                mock.patch.object(sys, "argv", arguments),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                return recette.main()

        self.assertEqual(code(), 2)
        tout_passe = {"statut": "PASS", "controles": []}
        with mock.patch.object(recette, "recetter", return_value=tout_passe):
            self.assertEqual(code(), 0)
        (self.film / "film.mp4").unlink()
        self.assertEqual(code(), 1)
        (self.film / "provenance-manifest.json").write_text("{")
        self.assertEqual(code(), 1)


if __name__ == "__main__":
    unittest.main()
