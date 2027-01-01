"""Comparaison de deux rendus : mêmes scènes, une seule scène changée, défauts signalés."""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import comparer_rendus

FOND = "color=c=0x336699:size=640x360:rate=30:duration=4"
CARRE = "drawbox=x=100:y=40:w=20:h=20:color=white:t=fill"


class ComparerTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.racine = Path(dossier.name)
        self.avant = self.film("avant")

    def film(self, nom, image=FOND, volume="0.3", options=(), texte="Deux."):
        film = self.racine / nom
        film.mkdir()
        scenes = [
            {
                "scene_id": f"scene-{rang}",
                "narration": {"text": mots, "start_s": debut, "duration_s": 1},
                "caption": {"start_s": debut, "end_s": debut + 1.2},
            }
            for rang, debut, mots in ((1, 0.5, "Un."), (2, 2.5, texte))
        ]
        fiche = {
            "film": {
                "output_ref": "film.mp4",
                "transcript_ref": "transcript.txt",
                "caption_refs": ["captions.srt"],
            },
            "scenes": scenes,
        }
        (film / "provenance-manifest.json").write_text(json.dumps(fiche))
        (film / "transcript.txt").write_text(f"Un.\n{texte}\n")
        (film / "captions.srt").write_text(
            "1\n00:00:00,500 --> 00:00:01,700\nUn.\n\n"
            f"2\n00:00:02,500 --> 00:00:03,700\n{texte}\n"
        )
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", image, "-f", "lavfi", "-i",
             f"aevalsrc=({volume})*sin(2*PI*220*t):d=4:s=48000", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-c:a", "aac", *options, str(film / "film.mp4")],
            check=True,
        )  # fmt: skip
        return film

    def comparer(self, apres, changees=()):
        rapport = comparer_rendus.comparer(self.avant, apres, changees)
        return rapport["statut"], " ; ".join(rapport["ecarts"])

    def sans_preuve_de_synchronisation(self, apres):
        """Changement accepté, mais ces films ne déclarent rien pour dater leur son (#126)."""
        rapport = comparer_rendus.comparer(self.avant, apres, ["scene-2"])
        self.assertEqual((rapport["statut"], rapport["ecarts"]), ("UNVERIFIED", []))
        self.assertIn("absent", rapport["synchronisation"]["non_verifie"][0])

    def test_same_film_encoded_differently_is_accepted(self):
        autre = self.film("autre", options=("-crf", "30", "-preset", "ultrafast"))
        self.assertNotEqual(
            (autre / "film.mp4").read_bytes(), (self.avant / "film.mp4").read_bytes()
        )
        self.assertEqual(self.comparer(autre), ("PASS", ""))

    def test_small_local_change_names_its_scene(self):
        autre = self.film("autre", f"{FOND},{CARRE}:enable='between(t,3,3.1)'")
        statut, ecarts = self.comparer(autre)
        self.assertEqual(statut, "FAIL")
        self.assertIn("scene-2 : image", ecarts)
        self.assertNotIn("scene-1", ecarts)

    def test_changed_sound_names_its_scene(self):
        autre = self.film("autre", volume=r"0.3-0.2*between(t\,1\,1.5)")
        statut, ecarts = self.comparer(autre)
        self.assertEqual(statut, "FAIL")
        self.assertIn("scene-1 : son", ecarts)
        self.assertNotIn("scene-2", ecarts)

    def test_announced_change_is_accepted_elsewhere_is_refused(self):
        image = f"{FOND},{CARRE}:enable='between(t,3,3.5)'"
        autre = self.film("autre", image, texte="Trois.")
        self.sans_preuve_de_synchronisation(autre)
        self.assertIn("scene-2 : texte", self.comparer(autre, ["scene-1"])[1])

    def test_announced_change_without_any_effect_is_refused(self):
        # Un ancien rendu présenté comme neuf : la scène annoncée changée est restée la même.
        statut, ecarts = self.comparer(self.film("autre"), ["scene-2"])
        self.assertEqual(statut, "FAIL")
        self.assertIn("scene-2 : annoncée changée, aucun changement", ecarts)

    def test_old_film_with_a_new_fiche_is_refused(self):
        # Le texte de la fiche a changé, pas le MP4 : le rendu n'a pas été refait.
        statut, ecarts = self.comparer(self.film("autre", texte="Trois."), ["scene-2"])
        self.assertEqual(statut, "FAIL")
        self.assertIn("scene-2 : annoncée changée, aucun changement", ecarts)

    def test_sound_track_cut_before_the_end_is_refused(self):
        court = self.racine / "court"
        shutil.copytree(self.avant, court)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(self.avant / "film.mp4"),
             "-c:v", "copy", "-af", "atrim=0:3", str(court / "film.mp4")],
            check=True,
        )  # fmt: skip
        self.assertIn("scene-2 : son", self.comparer(court)[1])
        self.avant, court = court, self.avant
        self.assertIn("scene-2 : son", self.comparer(court)[1])

    def test_other_scene_texts_stay_checked_with_an_announced_change(self):
        image = f"{FOND},{CARRE}:enable='between(t,3,3.5)'"
        autre = self.film("autre", image, texte="Trois.")
        for nom in ("captions.srt", "transcript.txt"):
            with self.subTest(nom=nom):
                contenu = (autre / nom).read_text()
                (autre / nom).write_text(contenu.replace("Un.", "Zéro."))
                self.assertIn(nom, self.comparer(autre, ["scene-2"])[1])
                (autre / nom).unlink()
                with self.assertRaisesRegex(Exception, "texte_absent") as refus:
                    self.comparer(autre, ["scene-2"])
                self.assertIsInstance(refus.exception, ValueError)
                (autre / nom).write_text(contenu)
        self.sans_preuve_de_synchronisation(autre)

    def test_pale_colour_change_is_seen(self):
        blanc = "drawbox=x=100:y=40:w=200:h=100:color={}:t=fill"
        self.avant = self.film("blanc", f"{FOND},{blanc.format('0xFFFFFF')}")
        jaune = self.film("jaune", f"{FOND},{blanc.format('0xFFFFA8')}")
        self.assertIn("image", self.comparer(jaune)[1])

    def test_film_without_picture_is_refused(self):
        autre = self.film("autre")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(self.avant / "film.mp4"),
             "-vn", str(autre / "film.mp4")],
            check=True,
        )  # fmt: skip
        with self.assertRaisesRegex(Exception, "piste_video_absente") as refus:
            self.comparer(autre)
        self.assertIsInstance(refus.exception, ValueError)

    def test_unannounced_subtitle_file_change_is_refused(self):
        autre = self.film("autre")
        sous_titres = autre / "captions.srt"
        sous_titres.write_text(sous_titres.read_text().replace("Deux", "Autre"))
        self.assertIn("captions.srt", self.comparer(autre)[1])

    def test_other_duration_is_refused(self):
        autre = self.film("autre", options=("-t", "3.5"))
        self.assertIn("durée", self.comparer(autre)[1])

    def test_moved_scene_or_other_subtitle_list_is_named(self):
        autre = self.film("autre")
        chemin = autre / "provenance-manifest.json"
        fiche = json.loads(chemin.read_text())
        fiche["scenes"][1]["narration"]["start_s"] = 2.6
        fiche["film"]["caption_refs"] = []
        chemin.write_text(json.dumps(fiche))
        ecarts = self.comparer(autre)[1]
        self.assertIn("scènes : liste ou débuts différents", ecarts)
        self.assertIn("sous-titres ou transcription : liste différente", ecarts)

    def test_unreadable_film_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "film_illisible"):
            comparer_rendus.ffmpeg("-i", str(self.racine / "absent.mp4"))

    def test_exit_code_follows_the_verdict(self):
        rapport = self.racine / "rapport.json"

        def code(apres):
            arguments = ["comparer", str(self.avant), str(apres), "--rapport"]
            with (
                mock.patch.object(sys, "argv", [*arguments, str(rapport)]),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                return comparer_rendus.main()

        self.assertEqual(code(self.avant), 0)
        garde = rapport.read_bytes()
        self.assertEqual(code(self.avant), 1)
        self.assertEqual(rapport.read_bytes(), garde)
        rapport.unlink()
        self.assertEqual(code(self.film("autre", volume="0.1")), 1)
        self.assertEqual(json.loads(rapport.read_text())["statut"], "FAIL")

    def test_missing_film_or_unknown_scene_is_refused(self):
        with self.assertRaisesRegex(ValueError, "scene_inconnue"):
            comparer_rendus.comparer(self.avant, self.avant, ["scene-9"])
        autre = self.film("autre")
        (autre / "film.mp4").unlink()
        with self.assertRaisesRegex(Exception, "film_absent") as refus:
            comparer_rendus.comparer(self.avant, autre)
        self.assertIsInstance(refus.exception, ValueError)


if __name__ == "__main__":
    unittest.main()
