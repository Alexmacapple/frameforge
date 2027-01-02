"""Vérifie les bornes d’une retouche avec de vrais MP4."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import retouche_locale


class RetoucheLocaleTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.original = root / "source.mp4"
        self.patch = root / "scene.mp4"
        self.output = root / "brouillon.mp4"
        self.receipt = root / "brouillon.mp4.retouche.json"
        self.render("black", self.original, 12, audio=True)
        self.render("white", self.patch, 3)

    def render(self, color, path, count, audio=False):
        inputs = ["-f", "lavfi", "-i", f"color={color}:s=64x48:r=30"]
        tracks = ["-map", "0:v"]
        if audio:
            inputs += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=0.4"]
            tracks += ["-map", "1:a", "-c:a", "aac"]
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", *inputs, *tracks, "-frames:v", str(count),
             "-c:v", "libx264", "-qp", "0", "-pix_fmt", "yuv420p", str(path)],
            check=True,
        )

    def test_remplace_exactement_trois_images_et_conserve_la_piste_audio(self):
        original_sha = retouche_locale.digest(self.original)
        result = retouche_locale.assemble(self.original, self.patch, self.output, 4, 7)
        self.assertEqual(result["statut"], "DRAFT")
        self.assertEqual(result["images_total"], 12)
        self.assertEqual(result["images_modifiees_dans_scene"], 3)
        self.assertEqual(result["images_modifiees_hors_scene"], 0)
        self.assertEqual(json.loads(self.receipt.read_text()), result)

        before = retouche_locale.frames(self.original)
        after = retouche_locale.frames(self.output)
        self.assertEqual([i for i in range(len(before)) if before[i] != after[i]], [4, 5, 6])
        self.assertEqual(retouche_locale.audio_pcm(self.original), retouche_locale.audio_pcm(self.output))
        self.assertEqual(retouche_locale.digest(self.original), original_sha)

        with self.assertRaisesRegex(ValueError, "existe déjà"):
            retouche_locale.assemble(self.original, self.patch, self.output, 4, 7)
        self.assertEqual(retouche_locale.digest(self.output), result["sortie_sha256"])

    def test_refuse_une_scene_identique(self):
        identical = self.patch.with_name("scene-identique.mp4")
        self.render("black", identical, 3)
        with self.assertRaisesRegex(ValueError, "aucune image"):
            retouche_locale.assemble(self.original, identical, self.output, 4, 7)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.receipt.exists())

    def test_refuse_une_scene_trop_courte(self):
        with self.assertRaisesRegex(ValueError, "exactement la fenêtre"):
            retouche_locale.assemble(self.original, self.patch, self.output, 4, 8)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.receipt.exists())

    def refused_with(self, change_command, message, after=None):
        """L’assemblage FFmpeg est altéré par change_command ; rien ne doit être écrit."""
        run = subprocess.run

        def altered(command, *args, **kwargs):
            if "-filter_complex" in command:
                command = change_command(command.copy())
            result = run(command, *args, **kwargs)
            if after:
                after()
            return result

        with (
            patch.object(subprocess, "run", side_effect=altered),
            self.assertRaisesRegex(ValueError, message),
        ):
            retouche_locale.assemble(self.original, self.patch, self.output, 4, 7)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.receipt.exists())

    def test_refuse_un_montage_qui_ignore_la_scene(self):
        def disable_overlay(command):
            index = command.index("-filter_complex") + 1
            command[index] = command[index].split("enable=")[0] + "enable=0[video]"
            return command

        self.refused_with(disable_overlay, "image ou horodatage inattendu à l’index 4")

    def test_refuse_un_audio_reencode(self):
        def reencode(command):
            index = command.index("-c:a") + 1
            command[index:index + 1] = ["aac", "-b:a", "48k"]
            return command

        self.refused_with(reencode, "piste audio altérée")

    def test_refuse_un_format_d_image_altere_sans_changer_les_pixels(self):
        # Seule l’étiquette de plage change : les images décodées restent identiques.
        def full_range(command):
            return command[:-1] + ["-bsf:v", "h264_metadata=video_full_range_flag=1", command[-1]]

        self.refused_with(full_range, "format d’image altéré")

    def test_refuse_une_entree_modifiee_pendant_l_assemblage(self):
        def touch_patch():
            with self.patch.open("ab") as stream:
                stream.write(b"\0")

        self.refused_with(lambda command: command, "une entrée a changé", after=touch_patch)

    def refuse(self, message, original=None, scene=None, output=None, window=(4, 7)):
        with self.assertRaisesRegex(ValueError, message):
            retouche_locale.assemble(
                original or self.original, scene or self.patch, output or self.output, *window
            )
        self.assertFalse(self.output.exists())
        self.assertFalse(self.receipt.exists())

    def test_refuse_des_entrees_d_une_autre_nature(self):
        silent = self.patch.with_name("sans-son.mp4")
        self.render("black", silent, 12)
        loud = self.patch.with_name("scene-sonore.mp4")
        self.render("white", loud, 3, audio=True)
        wide = self.patch.with_name("scene-large.mp4")
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-i", str(self.patch), "-vf", "scale=128:96",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(wide)],
            check=True,
        )
        # Issue 131 : une seconde piste son, une audiodescription par exemple, serait perdue.
        described = self.patch.with_name("deux-sons.mp4")
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-i", str(self.original), "-map", "0", "-map", "0:a",
             "-c", "copy", "-disposition:a:1", "descriptions", str(described)],
            check=True,
        )
        self.refuse("la source doit porter", original=silent)
        self.refuse("la source doit porter", original=described)
        self.refuse("seulement la vidéo", scene=loud)
        self.refuse("format d’image de la retouche", scene=wide)
        self.refuse("un fichier MP4", output=self.output.with_suffix(".mkv"))
        self.refuse("en dehors de la source", window=(10, 13))

    def test_refuse_des_images_illisibles_ou_irregulieres(self):
        for report, message in (("", "base de temps"), ("#tb 0: 1/30\n", "aucune image")):
            with (
                self.subTest(message),
                patch.object(subprocess, "check_output", return_value=report),
                self.assertRaisesRegex(ValueError, message),
            ):
                retouche_locale.frames(self.original)
        decoded = retouche_locale.frames(self.original)
        self.assertEqual(retouche_locale.cadence(decoded), decoded[0].duration)
        with self.assertRaisesRegex(ValueError, "cadence constante"):
            retouche_locale.cadence(decoded[:2] + decoded[3:])

    def test_pas_de_film_sans_son_recu(self):
        link = retouche_locale.os.link

        def full_disk(source, target):
            if target == self.receipt:
                raise OSError("disque plein")
            link(source, target)

        with (
            patch.object(retouche_locale.os, "link", side_effect=full_disk),
            self.assertRaisesRegex(OSError, "disque plein"),
        ):
            retouche_locale.assemble(self.original, self.patch, self.output, 4, 7)
        self.assertFalse(self.output.exists())

    def test_un_refus_est_un_echec_de_la_commande(self):
        done = subprocess.run(
            [sys.executable, "-B", retouche_locale.__file__, self.original, self.patch, self.output,
             "--debut-image", "10", "--fin-image-exclue", "13"],
            capture_output=True, text=True,
        )
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn("en dehors de la source", done.stderr)

    def test_le_recu_nomme_la_version_de_ffmpeg(self):
        version = subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]
        result = retouche_locale.assemble(self.original, self.patch, self.output, 4, 7)
        self.assertEqual(result["ffmpeg"], version)


if __name__ == "__main__":
    unittest.main()
