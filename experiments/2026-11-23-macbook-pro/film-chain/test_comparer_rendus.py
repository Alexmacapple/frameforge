"""Comparaison de deux rendus : mêmes scènes, une seule scène changée, défauts signalés."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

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
        (film / "transcript.txt").write_text(f"Un. {texte}")
        (film / "captions.srt").write_text(f"Un. {texte}")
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
        self.assertEqual(self.comparer(autre, ["scene-2"]), ("PASS", ""))
        self.assertIn("scene-2 : texte", self.comparer(autre, ["scene-1"])[1])

    def test_announced_change_without_any_effect_is_refused(self):
        # Un ancien rendu présenté comme neuf : la scène annoncée changée est restée la même.
        statut, ecarts = self.comparer(self.film("autre"), ["scene-2"])
        self.assertEqual(statut, "FAIL")
        self.assertIn("scene-2 : annoncée changée, aucun changement", ecarts)

    def test_unannounced_subtitle_file_change_is_refused(self):
        autre = self.film("autre")
        (autre / "captions.srt").write_text("Un. Autre.")
        self.assertIn("captions.srt", self.comparer(autre)[1])

    def test_other_duration_is_refused(self):
        autre = self.film("autre", options=("-t", "3.5"))
        self.assertIn("durée", self.comparer(autre)[1])

    def test_missing_film_or_unknown_scene_is_refused(self):
        with self.assertRaisesRegex(ValueError, "scene_inconnue"):
            comparer_rendus.comparer(self.avant, self.avant, ["scene-9"])
        autre = self.film("autre")
        (autre / "film.mp4").unlink()
        with self.assertRaisesRegex(ValueError, "film_absent"):
            comparer_rendus.comparer(self.avant, autre)


if __name__ == "__main__":
    unittest.main()
