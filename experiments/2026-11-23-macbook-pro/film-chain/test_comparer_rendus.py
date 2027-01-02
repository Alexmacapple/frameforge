"""Comparaison de deux rendus : mêmes scènes, une seule scène changée, défauts signalés."""

import contextlib
import functools
import io
import json
import os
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
                with self.assertRaisesRegex(ValueError, "texte_absent"):
                    self.comparer(autre, ["scene-2"])
                (autre / nom).write_text(contenu)
        self.assertEqual(self.comparer(autre, ["scene-2"]), ("PASS", ""))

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
        with self.assertRaisesRegex(ValueError, "piste_video_absente"):
            self.comparer(autre)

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
        with self.assertRaisesRegex(ValueError, "film_absent"):
            comparer_rendus.comparer(self.avant, autre)


class PistesTests(unittest.TestCase):
    """Films à plusieurs pistes : aucune ne disparaît ni ne change sans être vue (issue 131).

    Les sons sont des notes : elles identifient les pistes, sans juger une audiodescription.
    Tolérances fixées avant la correction :
    - son : le seuil du comparateur, -34 dBFS par dixième de seconde ; les notes sont à -13 dBFS ;
    - début d'une piste : 0,08 s, l'écart déjà admis pour la durée du film ;
    - instants à l'intérieur d'une piste secondaire : 0,01 s, la moitié d'une trame AAC ;
    - piste jugeable : plus de -28 dBFS, soit 6 dB au-dessus du seuil, pour qu'une piste baissée
      de moitié soit toujours vue.
    """

    film = ComparerTests.film
    IMAGE = "color=c=0x336699:size=96x54:rate=30:duration=4"
    VOIX = r"0.3*between(t\,0.5\,3.4)"
    PASSAGES = r"(between(t\,0.7\,1.4)+between(t\,2.7\,3.4))"
    DESCRIPTION = f"0.3*sin(2*PI*660*t)*{PASSAGES}"
    DEUX = ("-map", "0:v", "-map", "0:a:0", "-map", "1:a", "-c:v", "copy",
            "-c:a:0", "copy", "-c:a:1", "aac", "-disposition:a:0", "default",
            "-disposition:a:1", "descriptions", "-metadata:s:a", "language=fra")  # fmt: skip

    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.racine = Path(dossier.name)
        self.principal = self.film("principal", self.IMAGE, self.VOIX)
        self.avant = self.decrit("avant", self.DESCRIPTION)

    def variante(self, nom, *arguments, depuis=None):
        """Copie d'un film dont seul le MP4 est refait ; fiche et textes ne changent pas."""
        depuis, film = depuis or self.avant, self.racine / nom
        shutil.copytree(depuis, film)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(depuis / "film.mp4"), *arguments,
             str(film / "film.mp4")],
            check=True,
        )  # fmt: skip
        return film

    def decrit(self, nom, formule, *options, depuis=None, duree=4):
        """Le film principal et une seconde piste marquée « descriptions »."""
        son = f"aevalsrc={formule}:d={duree}:s=48000"
        return self.variante(
            nom, "-f", "lavfi", "-i", son, *self.DEUX, *options,
            depuis=depuis or self.principal,
        )  # fmt: skip

    def verdict(self, apres, changees=()):
        rapport = comparer_rendus.comparer(self.avant, apres, changees)
        return (
            rapport["statut"],
            " ; ".join(rapport["ecarts"]),
            " ; ".join(rapport.get("reserves", [])),
        )

    def accepte(self, apres, changees=()):
        self.assertEqual(self.verdict(apres, changees), ("PASS", "", ""))

    def refuse(self, apres, *extraits, changees=()):
        statut, ecarts, _ = self.verdict(apres, changees)
        self.assertEqual(statut, "FAIL")
        for extrait in extraits:
            self.assertIn(extrait, ecarts)
        return ecarts

    def doute(self, apres, *extraits, changees=()):
        statut, ecarts, reserves = self.verdict(apres, changees)
        self.assertEqual((statut, ecarts), ("UNVERIFIED", ""))
        for extrait in extraits:
            self.assertIn(extrait, reserves)

    # Films sains.

    def test_kept_tracks_are_accepted(self):
        for nom, options in (
            ("copie", ("-map", "0", "-c", "copy")),
            ("sons-en-premier", ("-map", "0:a", "-map", "0:v", "-c", "copy")),
            ("reencode", ("-map", "0", "-c:v", "libx264", "-crf", "30", "-c:a", "aac")),
        ):
            with self.subTest(nom=nom):
                self.accepte(self.variante(nom, *options))

    def test_description_shorter_than_the_film_is_judged(self):
        self.avant = self.decrit("court", self.DESCRIPTION, duree=3.5)
        self.accepte(self.variante("reencode", "-map", "0", "-c:v", "copy"))
        coupee = self.decrit("coupee", self.DESCRIPTION, duree=3)
        self.assertNotIn("scene-1", self.refuse(coupee, "scene-2 : son 2"))

    def test_film_with_one_sound_track_is_compared_as_before(self):
        self.avant = self.principal
        for nom, options in (
            ("copie", ("-map", "0", "-c", "copy")),
            ("son-en-premier", ("-map", "0:a", "-map", "0:v", "-c", "copy")),
            ("langue-image", ("-c", "copy", "-metadata:s:v", "language=fra")),
            ("titre", ("-c", "copy", "-metadata:s:a", "title=Voix")),
        ):
            with self.subTest(nom=nom):
                self.accepte(self.variante(nom, *options))
        self.accepte(self.retarde("retard-admis", "0.08", "1:a:0"))

    def test_chapters_inside_the_film_are_kept_or_refused(self):
        # Dans un MP4, des chapitres font une piste de données de plus.
        chapitres = self.racine / "chapitres.txt"
        chapitres.write_text(
            ";FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1\nSTART=0\nEND=2\ntitle=Un\n"
        )
        options = ("-i", str(chapitres), "-map_chapters", "1", "-c", "copy")
        self.avant = self.variante("chapitres", *options, depuis=self.principal)
        self.accepte(self.variante("reencode", "-c:v", "copy"))
        self.refuse(self.principal, "données 1 (")

    # Inventaire : nombre, ordre, langue, rôle et début.

    def test_lost_description_track_is_refused(self):
        perdue = self.variante(
            "perdue", "-map", "0:v:0", "-map", "0:a:0", "-c", "copy"
        )  # fmt: skip
        ecarts = self.refuse(perdue, "son 2 (langue fra, rôle ", "descriptions)")
        attendu, mesure = ecarts.split("mesuré")
        self.assertIn("son 2", attendu)
        self.assertNotIn("son 2", mesure)

    def test_added_track_is_refused(self):
        ajoutee, self.avant = self.avant, self.principal
        attendu, mesure = self.refuse(ajoutee, "descriptions)").split("mesuré")
        self.assertNotIn("son 2", attendu)
        self.assertIn("son 2", mesure)

    def test_lost_or_moved_role_is_refused(self):
        for nom, principale, seconde in (
            ("perdu", "default", "0"),
            ("passe", "default+descriptions", "0"),
            ("defaut", "0", "default+descriptions"),
        ):
            with self.subTest(nom=nom):
                film = self.variante(
                    nom, "-map", "0", "-c", "copy", "-disposition:a:0", principale,
                    "-disposition:a:1", seconde,
                )  # fmt: skip
                self.refuse(film, "son 2 (langue fra, rôle ", "descriptions) : rôle")

    def test_changed_language_is_refused(self):
        options = ("-map", "0", "-c", "copy", "-metadata:s:a:1", "language=eng")
        autre = self.variante("langue", *options)
        self.refuse(autre, "son 2 (langue fra", "langue eng au lieu de fra")
        self.avant = self.variante(
            "seule", "-c", "copy", "-metadata:s:a", "language=fra", depuis=self.principal
        )  # fmt: skip
        self.refuse(self.principal, "son 1 (langue fra", "langue und au lieu de fra")

    def test_exchanged_tracks_are_refused(self):
        echange = ("-map", "0:v", "-map", "0:a:1", "-map", "0:a:0", "-c", "copy")
        self.refuse(self.variante("roles-suivis", *echange), "son 1 (", "son 2 (")
        # Les rôles restent à leur place, les sons changent de piste.
        sur_place = ("-disposition:a:0", "default", "-disposition:a:1", "descriptions")
        ecarts = self.refuse(self.variante("sons-echanges", *echange, *sur_place))
        for piste in ("son 1", "son 2"):
            for scene in ("scene-1", "scene-2"):
                self.assertIn(f"{scene} : {piste} (", ecarts)

    def test_unusual_file_name_changes_nothing(self):
        def renomme(film):
            (film / "film.mp4").rename(film / "film %d {é} [1].mp4")
            fiche = film / "provenance-manifest.json"
            fiche.write_text(
                fiche.read_text().replace("film.mp4", "film %d {\\u00e9} [1].mp4")
            )
            return film

        copie = self.variante("copie", "-map", "0", "-c", "copy")
        self.accepte(renomme(copie))
        self.refuse(renomme(self.decrit("muette", "0")), "scene-1 : son 2 (")

    # Contenu et instants de la seconde piste.

    def test_replaced_or_muted_description_is_refused(self):
        for nom, formule in (
            ("autre-son", f"0.3*sin(2*PI*550*t)*{self.PASSAGES}"),
            ("muette", "0"),
            ("copie-de-la-principale", f"{self.VOIX}*sin(2*PI*220*t)"),
        ):
            with self.subTest(nom=nom):
                film = self.decrit(nom, formule)
                self.refuse(film, "scene-1 : son 2 (", "scene-2 : son 2 (")

    def test_description_muted_in_one_scene_names_it(self):
        bref = r"0.3*sin(2*PI*660*t)*between(t\,0.7\,1.4)"
        ecarts = self.refuse(self.decrit("bref", bref), "scene-2 : son 2 (langue fra")
        self.assertNotIn("scene-1", ecarts)
        self.assertNotIn("son 1", ecarts)

    def retarde(self, nom, secondes, *pistes):
        """Retarde les pistes prises dans l'entrée 1, sans changer un seul échantillon.

        ALAC : un son AAC retardé garde son amorce, et ses échantillons glissent aussi.
        """
        return self.variante(
            nom, "-itsoffset", secondes, "-t", "3.5", "-i", str(self.avant / "film.mp4"),
            "-map", "0:v", *(x for piste in pistes for x in ("-map", piste)),
            "-c:v", "copy", "-c:a", "alac",
        )  # fmt: skip

    def test_late_description_is_refused(self):
        pistes = ("0:a:0", "1:a:1")
        film = self.retarde("retard", "0.5", *pistes)
        self.refuse(film, "son 2 (", "début à 0.500 s au lieu de 0.000 s")
        # Sous la tolérance du début, le son comparé à ses vrais instants le voit encore.
        film = self.retarde("bref-retard", "0.05", *pistes)
        self.refuse(film, "scene-1 : son 2 (")
        tardive = f"0.3*sin(2*PI*660*(t-0.05))*{self.PASSAGES.replace('(t', '(t-0.05')}"
        self.refuse(self.decrit("son-tardif", tardive), "scene-1 : son 2 (")

    def test_gap_inside_the_description_is_refused(self):
        # Les échantillons sont tous là : seuls les instants de la fin ont reculé.
        self.avant = self.decrit("court", self.DESCRIPTION, duree=3.5)
        for millisecondes in (250, 11):
            with self.subTest(millisecondes=millisecondes):
                film = self.troue(millisecondes)
                self.assertNotIn("scene-1", self.refuse(film, "scene-2 : son 2 ("))

    def troue(self, millisecondes):
        """Recule la fin de la seconde piste, à partir de 2 s, par ses seuls instants."""
        decale = f"TS+gte(PTS\\,96000)*{48 * millisecondes}"
        return self.variante(
            f"trou-{millisecondes}", "-map", "0", "-c", "copy",
            "-bsf:a:1", f"setts=pts=P{decale}:dts=D{decale}",
        )  # fmt: skip

    def test_late_single_sound_track_is_refused(self):
        self.avant = self.principal
        film = self.retarde("retard", "0.5", "1:a:0")
        self.refuse(
            self.retarde("juste-au-dessus", "0.081", "1:a:0"), "son 1 (", "début"
        )
        self.refuse(film, "son 1 (", "début à 0.500 s au lieu de 0.000 s")

    def test_each_channel_of_a_description_counts(self):
        gauche = f"{self.DESCRIPTION}|0:c=stereo"
        self.avant = self.decrit("gauche", gauche)
        self.accepte(self.variante("copie", "-map", "0", "-c:v", "copy"))
        echange = ("-map", "0", "-c:v", "copy", "-filter:a:1", "pan=stereo|c0=c1|c1=c0")
        self.refuse(self.variante("droite", *echange), "scene-1 : son 2 (")
        self.avant = self.decrit(
            "deux", f"{self.DESCRIPTION}|{self.DESCRIPTION}:c=stereo"
        )
        muet = ("-map", "0", "-c:v", "copy", "-filter:a:1", "pan=stereo|c0=c0|c1=0*c1")
        self.refuse(self.variante("droite-muette", *muet), "scene-1 : son 2 (")

    def test_description_in_an_announced_scene_is_to_be_heard(self):
        image = f"{self.IMAGE},drawbox=x=40:y=10:w=20:h=20:color=white:t=fill"
        neuve = self.film("neuve", f"{image}:enable='between(t,3,3.5)'", self.VOIX)
        # Seule l'image de la scène annoncée change : les deux pistes sont intactes.
        self.accepte(self.decrit("image", self.DESCRIPTION, depuis=neuve), ["scene-2"])
        bref = r"0.3*sin(2*PI*660*t)*between(t\,0.7\,1.4)"
        muette = self.decrit("muette", bref, depuis=neuve)
        self.doute(muette, "scene-2", "son 2 (", changees=["scene-2"])
        self.doute(self.decrit("seule", bref), "scene-2", changees=["scene-2"])
        self.refuse(muette, "scene-2 : son 2 (", changees=["scene-1"])

    # Ce que la mesure ne sait pas juger : jamais PASS, sauf paquets identiques.

    def test_unreadable_description_is_unverified(self):
        abimee = self.variante("abimee", "-map", "0", "-c", "copy")
        chemin = abimee / "film.mp4"
        paquets = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "a:1", "-show_entries",
                 "packet=pos,size", "-of", "json", str(chemin)]
            )
        )["packets"]  # fmt: skip
        octets = bytearray(chemin.read_bytes())
        for paquet in paquets[40:60]:
            debut, taille = int(paquet["pos"]), int(paquet["size"])
            octets[debut : debut + taille] = b"\xff" * taille
        chemin.write_bytes(octets)
        self.doute(abimee, "son 2 (langue fra", "lecture impossible")
        # Abîmée dans les deux films, elle reste illisible : rien n'est prouvé.
        self.avant = abimee
        self.doute(abimee, "son 2 (langue fra", "lecture impossible")

    def test_channels_the_measure_cannot_judge_are_unverified(self):
        reencode = ("-map", "0", "-c:v", "copy", "-c:a:0", "copy", "-c:a:1", "aac")
        stereo = self.variante("stereo", *reencode, "-ac:a:1", "2")
        self.doute(stereo, "son 2 (", "2 canaux au lieu de 1")
        self.avant = self.variante("six", *reencode, "-ac:a:1", "6")
        self.doute(self.variante("six-bis", *reencode), "son 2 (", "6 canaux")
        copie = self.variante("six-copie", "-map", "0", "-c", "copy")
        self.accepte(copie)
        # Sans la liste des paquets, rien ne dit que la piste est la même.
        panne = subprocess.CalledProcessError(1, "ffmpeg")
        for liste in ({"side_effect": panne}, {"return_value": b""}):
            with (
                self.subTest(liste=liste),
                mock.patch("film_guard.packets_listing", **liste),
            ):
                self.doute(copie, "son 2 (", "6 canaux")

    def test_faint_description_is_unverified(self):
        def note(force):
            return self.decrit(force, self.DESCRIPTION.replace("0.3", force))

        # Notes de -29 dBFS puis de -26,7 dBFS, de part et d'autre de -28, baissées de moitié.
        self.avant = note("0.05")
        self.doute(note("0.025"), "son 2 (", "trop faible")
        self.accepte(self.variante("copie", "-map", "0", "-c", "copy"))
        # Même faible, un écart au-dessus du seuil reste un défaut établi.
        self.refuse(self.decrit("muette", "0"), "scene-1 : son 2 (")
        self.avant = note("0.065")
        self.refuse(note("0.0325"), "scene-1 : son 2 (")

    def test_role_carried_by_a_title_is_unverified(self):
        titre = ("-metadata:s:a:1", "title=Audiodescription")
        self.avant = self.decrit("titree", self.DESCRIPTION, *titre)
        sans_titre = self.decrit("sans-titre", self.DESCRIPTION)
        self.doute(sans_titre, "son 2 (", "Audiodescription")
        # Une simple copie perd elle aussi ce titre.
        copie = self.variante("copie", "-map", "0", "-c", "copy")
        self.doute(copie, "son 2 (", "Audiodescription")

    def test_subtitles_inside_the_film_are_kept_or_unverified(self):
        def sous_titre(nom, texte):
            source = self.racine / f"{nom}.srt"
            source.write_text(f"1\n00:00:00,500 --> 00:00:01,500\n{texte}\n")
            return self.variante(
                nom, "-i", str(source), "-map", "0", "-map", "1", "-c", "copy",
                "-c:s", "mov_text", "-metadata:s:s", "language=fra",
                depuis=self.principal,
            )  # fmt: skip

        self.avant = sous_titre("un", "Un.")
        reencode = ("-map", "0", "-c", "copy", "-c:s", "mov_text")
        self.accepte(self.variante("reencode", *reencode))
        # Une simple copie réécrit l'en-tête de ces sous-titres.
        copie = self.variante("copie", "-map", "0", "-c", "copy")
        self.doute(copie, "sous-titres 1 (langue fra")
        self.doute(sous_titre("autre", "Autre."), "sous-titres 1 (langue fra")
        self.refuse(self.principal, "sous-titres 1 (langue fra")

    def test_second_picture_track_is_kept_or_unverified(self):
        def deux_images(nom, couleur, *options):
            autre = f"color=c={couleur}:size=96x54:rate=30:duration=4"
            return self.variante(
                nom, "-f", "lavfi", "-i", autre, "-map", "0:v", "-map", "1:v",
                "-map", "0:a", "-c:v:0", "copy", "-c:v:1", "libx264", "-pix_fmt:v:1",
                "yuv420p", "-c:a", "copy", *options, depuis=self.principal,
            )  # fmt: skip

        self.avant = deux_images("bleue", "blue")
        self.accepte(self.variante("copie", "-map", "0", "-c", "copy"))
        self.doute(deux_images("noire", "black"), "vidéo 2 (")
        jouee = ("-disposition:v:0", "0", "-disposition:v:1", "default")
        self.refuse(deux_images("jouee", "blue", *jouee), "vidéo 2 (", "rôle")

    def test_film_without_any_sound_track_is_refused(self):
        muet = self.variante("muet", "-an", "-c", "copy")
        self.avant = muet
        with self.assertRaises(ValueError) as refus:
            comparer_rendus.comparer(muet, muet)
        self.assertIn("piste_son_absente", str(refus.exception))

    # Limites écrites dans le README : ces films gardent leur PASS.

    def test_written_limits_are_exact(self):
        presque = self.DESCRIPTION.replace("0.3", "0.28")
        self.accepte(self.decrit("volume", presque))
        coupure = self.DESCRIPTION + r"*(1-between(t\,1\,1.001))"
        self.accepte(self.decrit("coupure", coupure))
        discret = r"+0.02*sin(2*PI*660*t)*between(t\,2\,2.4)"
        self.avant = self.decrit("discret", self.DESCRIPTION + discret)
        self.accepte(self.decrit("sans-passage-discret", self.DESCRIPTION))
        self.avant = self.decrit("court", self.DESCRIPTION, duree=3.5)
        self.accepte(self.troue(9))

        # Seul son du film, la même piste n'est pas comparée à part.
        def seule(film):
            pistes = ("-map", "0:v", "-map", "0:a:1", "-c", "copy")
            return self.variante(f"{film.name}-seule", *pistes, depuis=film)

        trouee = seule(self.troue(250))
        self.avant = seule(self.avant)
        self.accepte(trouee)
        # Sans scène dans la fiche, rien n'est mesuré.
        muette = seule(self.decrit("muette", "0"))
        self.refuse(muette)
        for film in (self.avant, muette):
            fiche = film / "provenance-manifest.json"
            contenu = json.loads(fiche.read_text())
            fiche.write_text(json.dumps({**contenu, "scenes": []}))
        self.accepte(muette)
        gauche, droite = (
            f"{self.DESCRIPTION}|0:c=stereo",
            f"0|{self.DESCRIPTION}:c=stereo",
        )
        self.avant = seule(self.decrit("gauche", gauche))
        self.accepte(seule(self.decrit("droite", droite)))

    # Codes de sortie.

    def lancer(self, apres):
        rapport, sortie = self.racine / "rapport.json", io.StringIO()
        rapport.unlink(missing_ok=True)
        arguments = [str(self.avant), str(apres), "--rapport", str(rapport)]
        with (
            mock.patch.object(sys, "argv", ["comparer", *arguments]),
            contextlib.redirect_stdout(sortie),
        ):
            code = comparer_rendus.main()
        return code, json.loads(sortie.getvalue()), rapport

    def test_doubt_has_its_own_exit_code(self):
        self.avant = self.decrit("faible", self.DESCRIPTION.replace("0.3", "0.02"))
        code, affiche, rapport = self.lancer(self.decrit("muette", "0"))
        self.assertEqual((code, affiche["statut"]), (2, "UNVERIFIED"))
        self.assertEqual(json.loads(rapport.read_text()), affiche)
        for moment in ("avant", "apres"):
            self.assertEqual(len(affiche["pistes"][moment]), 3)

    def test_missing_tool_proves_nothing(self):
        outils = self.racine / "outils"
        outils.mkdir()
        films = (self.avant, self.principal)
        for present in ((), ("ffprobe",)):
            for nom in present:
                (outils / nom).symlink_to(shutil.which(nom))
            for film in films:
                with (
                    self.subTest(present=present, film=film.name),
                    mock.patch.dict(os.environ, PATH=str(outils)),
                ):
                    self.avant = film
                    code, affiche, rapport = self.lancer(film)
                    self.assertEqual((code, affiche["statut"]), (2, "UNVERIFIED"))
                    self.assertFalse(rapport.exists())

    def test_slow_tool_proves_nothing_and_missing_film_fails(self):
        lent = subprocess.TimeoutExpired("ffmpeg", 1800)
        with mock.patch.object(comparer_rendus, "comparer", side_effect=lent):
            code, affiche, _ = self.lancer(self.avant)
        self.assertEqual((code, affiche["statut"]), (2, "UNVERIFIED"))
        code, affiche, _ = self.lancer(self.racine / "absent")
        self.assertEqual((code, affiche["statut"]), (1, "FAIL"))


class SousTitresTests(unittest.TestCase):
    """Présentation des sous-titres hors de la scène annoncée changée (issue 132).

    La scène 2 est annoncée changée ; le sous-titre de la scène 1 et ce qui vaut pour tout le
    fichier ne doivent pas bouger. Décidé avant la correction, sans aucune tolérance chiffrée :
    - FAIL : texte, balise, temps ou réglage changé, ajouté ou retiré sur un sous-titre non
      annoncé, même vers une valeur par défaut ; style ou région changés, s'ils visent à coup sûr
      un de ces sous-titres ; identifiant changé, s'il est visé par un style ;
    - UNVERIFIED : même valeur peut-être écrite autrement, style ou région dont rien ne dit qui
      ils touchent, mot ou bloc que WebVTT ne définit pas ;
    - aucune différence : espaces et ordre des réglages, espaces et commentaires d'une feuille de
      style, bloc NOTE, texte après WEBVTT, fins de ligne, marque d'ordre des octets, lignes vides
      en plus, identifiant qu'aucun style ne vise.
    """

    film = ComparerTests.film
    UN, DEUX = "00:00:00.500 --> 00:00:01.700", "00:00:02.500 --> 00:00:03.700"
    JAUNE = "STYLE\n::cue { color: yellow; }"
    ALICE = "STYLE\n::cue(.alice) { color: yellow; }"
    REGION = "REGION\nid:haut\nwidth:40%"

    @classmethod
    def setUpClass(cls):
        dossier = tempfile.TemporaryDirectory()
        cls.addClassCleanup(dossier.cleanup)
        cls.racine = Path(dossier.name)
        carre = (
            "drawbox=x=40:y=10:w=20:h=20:color=white:t=fill:enable='between(t,3,3.5)'"
        )
        cls.avant = cls.film(cls, "avant", PistesTests.IMAGE)
        cls.apres = cls.film(cls, "apres", f"{PistesTests.IMAGE},{carre}")
        # Seuls les sous-titres changent d'un cas à l'autre : chaque film n'est mesuré qu'une fois.
        for nom in ("duree_et_images", "pistes", "ecarts_image", "ecart_son"):
            mesure = functools.cache(getattr(comparer_rendus, nom))
            remplace = mock.patch.object(comparer_rendus, nom, mesure)
            remplace.start()
            cls.addClassCleanup(remplace.stop)

    def vtt(self, *blocs, un="Un.", deux="Deux.", place="", place_2="", ids="12"):
        """Fichier WebVTT : blocs globaux, puis les sous-titres des scènes 1 et 2."""
        premier = f"{ids[0]}\n{self.UN} {place}".rstrip() + f"\n{un}"
        second = f"{ids[1]}\n{self.DEUX} {place_2}".rstrip() + f"\n{deux}"
        return "\n\n".join(["WEBVTT", *blocs, premier, second]) + "\n"

    def verdict(self, avant, apres, changees=("scene-2",), nom="captions.vtt"):
        for film, contenu in ((self.avant, avant), (self.apres, apres)):
            (film / nom).write_bytes(contenu.encode())
            chemin = film / "provenance-manifest.json"
            fiche = json.loads(chemin.read_text())
            fiche["film"]["caption_refs"] = [nom]
            chemin.write_text(json.dumps(fiche))
        rapport = comparer_rendus.comparer(self.avant, self.apres, changees)
        return (
            rapport["statut"],
            " | ".join(rapport["ecarts"]),
            " | ".join(rapport["reserves"]),
        )

    def accepte(self, avant, apres, **options):
        self.assertEqual(self.verdict(avant, apres, **options), ("PASS", "", ""))

    def refuse(self, avant, apres, *extraits, **options):
        statut, ecarts, _ = self.verdict(avant, apres, **options)
        self.assertEqual(statut, "FAIL")
        for extrait in extraits:
            self.assertIn(extrait, ecarts)
        return ecarts

    def doute(self, avant, apres, *extraits, **options):
        statut, ecarts, reserves = self.verdict(avant, apres, **options)
        self.assertEqual((statut, ecarts), ("UNVERIFIED", ""))
        for extrait in extraits:
            self.assertIn(extrait, reserves)
        return reserves

    def aller_retour(self, controle, avant, apres, *extraits, **options):
        """Le même écart, dans un sens puis dans l'autre."""
        controle(avant, apres, *extraits, **options)
        controle(apres, avant, **options)

    # Différences établies.

    def test_lost_style_block_is_refused(self):
        # Reproduction de l'issue : mêmes sous-titres, bloc STYLE disparu.
        self.refuse(
            self.vtt(self.JAUNE),
            self.vtt(),
            "captions.vtt, STYLE ::cue, color : attendu yellow, lu rien",
        )
        self.refuse(self.vtt(), self.vtt(self.JAUNE), "color : attendu rien, lu yellow")
        self.assertEqual(self.verdict(self.vtt(self.JAUNE), self.vtt())[2], "")

    def test_changed_shared_style_is_refused(self):
        for propriete, attendu, lu in (
            ("color", "yellow", "white"),
            ("color", "#ff0", "#fff"),
            ("color", "#ffff00", "#ffffff"),
            ("color", "rgb(255, 255, 0)", "rgb(255, 255, 255)"),
            ("font-size", "120%", "80%"),
            ("font-size", "1.5em", "1.25em"),
            ("font", "bold 14px Arial", "bold 12px Arial"),
            ("font-family", "Arial", "Courier"),
        ):
            with self.subTest(attendu=attendu, lu=lu):
                avant, apres = (
                    self.vtt(f"STYLE\n::cue {{ {propriete}: {valeur}; }}")
                    for valeur in (attendu, lu)
                )
                ecarts = self.refuse(
                    avant, apres, f"STYLE ::cue, {propriete} : attendu"
                )
                self.assertNotIn(" | ", ecarts)

    def test_overriding_rule_is_refused(self):
        autre = "STYLE\n::cue { color: red; }"
        self.refuse(
            self.vtt(self.JAUNE),
            self.vtt(self.JAUNE, autre),
            "color : attendu yellow, lu red",
        )

    def test_one_lost_rule_among_others_is_refused(self):
        deux = "STYLE\n::cue { color: yellow; }\n::cue(b) { font-weight: bold; }"
        une = "STYLE\n::cue(b) { font-weight: bold; }"
        ecarts = self.refuse(self.vtt(deux), self.vtt(une), "STYLE ::cue, color")
        self.assertNotIn("font-weight", ecarts)
        # La même valeur, gardée par une autre règle, ne remplace pas la règle perdue.
        gardee = "STYLE\n::cue(b) { color: yellow; }"
        self.refuse(
            self.vtt(self.JAUNE, gardee), self.vtt(gardee), "STYLE ::cue, color"
        )
        # Une règle ajoutée pour la scène annoncée ne cache pas la perte.
        neuve = "STYLE\n::cue(.neuf) { color: darkred; }"
        rouge = "STYLE\n::cue { color: red; }"
        self.refuse(self.vtt(rouge), self.vtt(neuve), "attendu red, lu rien")
        vide = "STYLE\n::cue(.neuf) { color: ; }"
        self.refuse(self.vtt(rouge), self.vtt(vide), "attendu red, lu rien")

    def test_speaker_style_is_refused_when_a_kept_subtitle_uses_it(self):
        un = "<v Alice Martin><c.alice.fort>Un.</c></v>"
        for selecteur in (
            "::cue(.alice)",
            "::cue(c)",
            '::cue(v[voice="Alice Martin"])',
            "::cue(#1)",
            "::cue(.bob), ::cue(.alice)",
            "::cue(.bob, .alice)",
            "::cue(*)",
        ):
            with self.subTest(selecteur=selecteur):
                jaune, blanc = (
                    self.vtt(f"STYLE\n{selecteur} {{ color: {couleur}; }}", un=un)
                    for couleur in ("yellow", "white")
                )
                self.refuse(jaune, blanc, f"STYLE {selecteur}, color : attendu yellow")
                self.refuse(jaune, self.vtt(un=un), f"STYLE {selecteur}, color")

    def test_changed_setting_of_a_kept_subtitle_is_refused(self):
        for attendu, lu in (
            ("line:20%", "line:80%"),
            ("line:0", "line:-1"),
            ("line:20%", "line:5"),
            ("line:20%,start", "line:20%,center"),
            ("line:20%,end", "line:20%"),
            ("line:12.5%", "line:100%"),
            ("position:30%", "position:70%"),
            ("position:30%,line-left", "position:30%,center"),
            ("position:30%,line-right", "position:30%"),
            ("size:60%", "size:100.0%"),
            ("align:start", "align:end"),
            ("align:left", "align:right"),
            ("align:center", ""),
            ("vertical:rl", "vertical:lr"),
            ("region:haut", "region:bas"),
        ):
            for depart, arrivee in ((attendu, lu), (attendu, ""), ("", lu)):
                if depart == arrivee:
                    continue
                with self.subTest(depart=depart, arrivee=arrivee):
                    nom = (depart or arrivee).split(":")[0]
                    valeurs = [v.partition(":")[2] or "rien" for v in (depart, arrivee)]
                    ecarts = self.refuse(
                        self.vtt(place=depart),
                        self.vtt(place=arrivee),
                        f"captions.vtt, sous-titre à 0.500 s, {nom} : "
                        f"attendu {valeurs[0]}, lu {valeurs[1]}",
                    )
                    self.assertNotIn(" | ", ecarts)

    def test_settings_glued_by_a_hard_space_are_refused(self):
        colle = self.vtt(place="line:20%\u00a0align:start")
        sain = self.vtt(place="line:20% align:start")
        self.aller_retour(self.refuse, sain, colle, "line : attendu 20%, lu rien")

    def test_changed_region_is_refused_when_a_kept_subtitle_uses_it(self):
        for nom, attendu, lu in (
            ("width", "40%", "60%"),
            ("lines", "3", "1"),
            ("regionanchor", "0%,100%", "0%,0%"),
            ("viewportanchor", "10%,90%", "10%,10%"),
            ("scroll", "up", ""),
        ):
            with self.subTest(nom=nom):
                avant, apres = (
                    self.vtt(
                        f"REGION\nid:haut {nom}:{valeur}".removesuffix(f" {nom}:"),
                        place="region:haut",
                    )
                    for valeur in (attendu, lu)
                )
                self.aller_retour(
                    self.refuse,
                    avant,
                    apres,
                    f"REGION haut, {nom} : attendu {attendu}, lu {lu or 'rien'}",
                )
        for bloc in (self.REGION, "REGION\nid:haut"):
            with self.subTest(bloc=bloc):
                self.refuse(
                    self.vtt(bloc, place="region:haut"),
                    self.vtt(place="region:haut"),
                    "REGION haut, ",
                )

    def test_changed_tag_class_or_speaker_is_refused(self):
        for attendu, lu in (
            ("<c.alice>Un.</c>", "<c.bob>Un.</c>"),
            ("<c.alice>Un.</c>", "Un."),
            ("<v Alice>Un.", "<v Bob>Un."),
            ("<v Alice><c.a>Un.</c></v>", "<v Alice><c.b>Un.</c></v>"),
            ("<i>Un.</i>", "Un."),
            ("20 %", "20.0 %"),
        ):
            with self.subTest(attendu=attendu, lu=lu):
                self.refuse(
                    self.vtt(un=attendu),
                    self.vtt(un=lu),
                    f"sous-titre à 0.500 s, texte : attendu {attendu}, lu {lu}",
                )

    def test_identifier_named_by_a_style_is_refused(self):
        style = "STYLE\n::cue(#a) { color: yellow; }"
        for avant, apres in ((style, style), (style, ""), ("", style)):
            with self.subTest(avant=avant, apres=apres):
                blocs = [[bloc] if bloc else [] for bloc in (avant, apres)]
                self.refuse(
                    self.vtt(*blocs[0], ids="ab"),
                    self.vtt(*blocs[1], ids="cb"),
                    "sous-titre à 0.500 s, identifiant : attendu a, lu c",
                )
        self.refuse(self.vtt(style, ids="cb"), self.vtt(style, ids="ab"), "identifiant")

    def test_time_of_a_positioned_subtitle_is_compared(self):
        avant = self.vtt(place="line:20%")
        apres = avant.replace("00:00:01.700", "00:00:01.900")
        self.refuse(avant, apres, "sous-titre à 0.500 s, temps : attendu 00:00:00.500")
        # WebVTT n'admet pas la virgule : ce sous-titre ne s'affiche plus.
        self.refuse(self.vtt(), self.vtt().replace("0.500", "0,500"), "temps : attendu")

    def test_style_that_stops_acting_is_refused(self):
        avant = self.vtt(self.JAUNE)
        regle = self.JAUNE.removeprefix("STYLE\n")
        for cas, apres in (
            ("après un sous-titre", self.vtt() + "\n" + self.JAUNE + "\n"),
            ("dans une note", self.vtt(f"NOTE\n{self.JAUNE}")),
            (
                "après un minutage court",
                self.vtt("00:09.000 --> 00:10.000", self.JAUNE),
            ),
            ("dans l'en-tête", avant.replace("WEBVTT\n\n", "WEBVTT\n")),
            ("titre décalé", self.vtt(f" {self.JAUNE}")),
            ("titre changé", self.vtt(f"STYLES\n{regle}")),
            ("titre en minuscules", self.vtt(f"style\n{regle}")),
            ("ligne vide de trop", self.vtt(f"STYLE\n\n{regle}")),
            ("sans titre", self.vtt(regle)),
        ):
            with self.subTest(cas=cas):
                self.refuse(
                    avant, apres, "STYLE ::cue, color : attendu yellow, lu rien"
                )

    def test_region_that_stops_acting_is_refused(self):
        avant = self.vtt(self.REGION, place="region:haut")
        sans = self.vtt(place="region:haut")
        for cas, apres in (
            ("après un sous-titre", f"{sans}\n{self.REGION}\n"),
            ("dans une note", self.vtt(f"NOTE\n{self.REGION}", place="region:haut")),
        ):
            with self.subTest(cas=cas):
                self.refuse(avant, apres, "REGION haut, width : attendu 40%, lu rien")

    def test_lost_webvtt_header_is_refused(self):
        sain = self.vtt(self.JAUNE)
        for cas, entete in (
            ("absent", ""),
            ("faux", "WEBVTTX\n\n"),
            ("décalé", "\nWEBVTT\n\n"),
        ):
            with self.subTest(cas=cas):
                abime = sain.replace("WEBVTT\n\n", entete)
                self.aller_retour(
                    self.refuse,
                    sain,
                    abime,
                    "en-tête WEBVTT : attendu présent, lu rien",
                )

    def test_malformed_entry_does_not_hide_a_proven_loss(self):
        perdu = "STYLE ::cue, color : attendu yellow, lu rien"
        for cas, bloc in (
            ("feuille illisible", "STYLE\n@media all { ::cue(.x) { color: red; } }"),
            ("bloc inconnu", "AUTRE\nchose"),
            ("note avec une flèche", "NOTE a --> b"),
            ("minutage illisible", "x\n00:09.000 --> 00:10.000\nAutre."),
        ):
            with self.subTest(cas=cas):
                self.refuse(self.vtt(self.JAUNE, bloc), self.vtt(bloc), perdu)
        fleche = "NOTE a --> b"
        self.refuse(self.vtt(fleche, self.JAUNE), self.vtt(fleche), perdu)
        # Deux sous-titres collés, puis un réglage perdu sur un troisième.
        colle = f"\n3\n00:00:03.800 --> 00:00:03.900\nTrois.\n4\n{self.DEUX}\nQuatre.\n"
        self.refuse(
            self.vtt(place="line:20%") + colle,
            self.vtt(deux="Autre.") + colle,
            "sous-titre à 0.500 s, line : attendu 20%, lu rien",
        )

    # Textes et temps : refusés avant comme après la correction.

    def test_text_time_and_number_of_kept_subtitles_stay_checked(self):
        sain, autre = (
            self.vtt(),
            f"\n\n9\n00:00:02.000 --> 00:00:02.100\nZ.\n\n2\n{self.DEUX}",
        )
        for cas, apres in (
            ("texte", self.vtt(un="Zéro.")),
            ("ligne ajoutée", self.vtt(un="Un.\nUn bis.")),
            ("temps", sain.replace("0.500", "0.600")),
            ("minutage illisible", sain.replace("0.500", "0.5")),
            ("sous-titre perdu", sain.replace(f"1\n{self.UN}\nUn.\n\n", "")),
            ("sous-titre ajouté", sain.replace(f"\n\n2\n{self.DEUX}", autre)),
        ):
            with self.subTest(cas=cas):
                self.aller_retour(self.refuse, sain, apres, "captions.vtt")
        trois = sain.replace(f"\n\n2\n{self.DEUX}", autre)
        premier, second = f"1\n{self.UN}\nUn.", "9\n00:00:02.000 --> 00:00:02.100\nZ."
        echange = (
            trois.replace(premier, "?").replace(second, premier).replace("?", second)
        )
        self.refuse(trois, echange, "captions.vtt")

    def test_changed_subtitle_is_named(self):
        sain = self.vtt()
        self.refuse(
            sain, self.vtt(un="Zéro."), "à 0.500 s, texte : attendu Un., lu Zéro."
        )
        perdu = sain.replace(f"1\n{self.UN}\nUn.\n\n", "")
        self.refuse(sain, perdu, "à 0.500 s, texte : attendu Un., lu rien")
        self.refuse(perdu, sain, "à 0.500 s, texte : attendu rien, lu Un.")

    def test_srt_presentation_is_compared(self):
        def srt(un="Un.", place="", separateur="\n\n", rang=2):
            return (
                (f"1\n{self.UN}{place}\n{un}{separateur}{rang}\n{self.DEUX}\nDeux.\n")
                .replace(".500", ",500")
                .replace(".700", ",700")
            )

        nom = {"nom": "captions.srt"}
        self.accepte(srt(), srt(rang=7), **nom)
        self.accepte(srt(), srt(separateur="\n \t\n"), **nom)
        for un in ('<font color="yellow">Un.</font>', r"{\an8}Un.", "\u00a0\u00a0Un."):
            with self.subTest(un=un):
                self.refuse(
                    srt(un), srt(), "captions.srt, sous-titre à 0.500 s, ", **nom
                )
        self.refuse(srt(), srt().replace("1,700", "1,900"), "temps", **nom)
        coins = srt(place="  X1:100 X2:200 Y1:300 Y2:400")
        self.doute(coins, srt(), "sous-titre à 0.500 s, ", "X1:100", **nom)
        self.accepte(coins, coins.replace("Deux.", "Autre."), **nom)
        # STYLE et NOTE n'ont aucun sens dans un SRT : rien ne dit ce que ces lignes y font.
        for bloc in (self.JAUNE, "NOTE Un."):
            with self.subTest(bloc=bloc):
                self.doute(f"{bloc}\n\n{srt()}", srt(), "ligne non interprétée", **nom)

    def test_srt_subtitle_glued_to_the_announced_one_is_not_lost(self):
        # Dans un SRT, seule une ligne vide sépare : sans elle, le troisième disparaît.
        sain = (
            f"1\n{self.UN}\nUn.\n\n2\n{self.DEUX}\nDeux.\n\n"
            "3\n00:00:03.800 --> 00:00:03.900\nTrois.\n"
        ).replace(".", ",")
        colle = sain.replace("Deux,\n\n", "Deux,\n")
        nom = {"nom": "captions.srt"}
        perdu = "sous-titre à 3.800 s, texte : attendu Trois,, lu rien"
        self.refuse(sain, colle, perdu, **nom)
        self.refuse(colle, sain, **nom)
        self.accepte(colle, colle, **nom)
        for cherche, remplace in (("Trois", "Quatre"), ("3,800", "3,850")):
            with self.subTest(cherche=cherche):
                self.doute(colle, colle.replace(cherche, remplace), **nom)
        # Une flèche dans le texte n'est pas un minutage.
        fleche = sain.replace("Deux,", "Menu --> Fichier")
        self.accepte(fleche, sain, **nom)

    # Sans scène annoncée, le texte brut des fichiers est comparé, comme avant.

    def test_without_announced_scene_the_raw_text_is_compared(self):
        sain = self.vtt(self.JAUNE, place="line:20%")
        for cas, apres in (
            ("style", self.vtt(place="line:20%")),
            ("réglage", self.vtt(self.JAUNE)),
            ("note", self.vtt("NOTE Vu.", self.JAUNE, place="line:20%")),
        ):
            with self.subTest(cas=cas):
                ecarts = self.refuse(sain, apres, changees=())
                self.assertIn("captions.vtt : contenu différent", ecarts)
        # L'image de la scène 2 reste refusée ; les sous-titres, eux, sont les mêmes.
        ecarts = self.refuse(sain, sain.replace("\n", "\r\n"), changees=())
        self.assertNotIn("captions.vtt", ecarts)

    # Fichiers sains.

    def test_plain_files_are_accepted_as_before(self):
        sain = self.vtt()
        self.accepte(sain, sain)
        self.accepte(sain, self.vtt(deux="Autre."))
        coupe = "2\n00:00:02.500 --> 00:00:03.000\nDeux.\n\n3\n00:00:03.000 -->"
        self.accepte(sain, sain.replace("2\n00:00:02.500 -->", coupe))
        self.accepte(sain, sain.replace(f"\n\n2\n{self.DEUX}\nDeux.", ""))

    def test_harmless_writing_is_accepted(self):
        place = "line:20% position:30% align:start"
        sain = self.vtt(self.JAUNE, self.REGION, place=place, ids="ab")
        for cas, apres in (
            ("fins de ligne Windows", sain.replace("\n", "\r\n")),
            ("marque d'ordre des octets", "\ufeff" + sain),
            ("lignes vides", sain.replace("\n\n", "\n\n\n")),
            (
                "espaces en fin de ligne",
                sain.replace("\n", " \t\n").replace(" \t\n \t\n", "\n\n"),
            ),
            (
                "ordre des réglages",
                sain.replace(place, "align:start  position:30%\tline:20%"),
            ),
            ("identifiant non visé", sain.replace("\na\n", "\nz\n")),
            ("sans identifiant", sain.replace("\na\n", "\n")),
            ("note ajoutée", sain.replace("\n\na", "\n\nNOTE\nVu.\n\na")),
            (
                "note sur une ligne",
                sain.replace("\n\na", "\n\nNOTE Vu.\n\nNOTE\tVu.\n\na"),
            ),
            ("note à la fin", sain + "\nNOTE Fin.\n"),
            ("titre du fichier", sain.replace("WEBVTT", "WEBVTT - Titre")),
            ("région sur une ligne", sain.replace("haut\nwidth", "haut width")),
            ("commentaire devant un mot", sain.replace("{ color", "{ /* a */color")),
            ("région avant le style", self.vtt(self.REGION, self.JAUNE, place=place)),
            (
                "style sur plusieurs lignes",
                sain.replace("{ color: yellow; }", "{\n  color :\tyellow\n}"),
            ),
            ("commentaire du style", sain.replace("::cue", "/* { x } */ ::cue")),
            (
                "commentaire sur deux lignes",
                sain.replace("yellow;", "yellow; /* a\nb */"),
            ),
            ("commentaire accolé", sain.replace("yellow;", "yellow/* a */;")),
        ):
            with self.subTest(cas=cas):
                self.assertNotEqual(sain, apres)
                self.aller_retour(self.accepte, sain, apres)
        # Un minutage ferme l'en-tête, même sans ligne vide.
        colle = self.vtt(ids=("WEBVTT", "2")).removeprefix("WEBVTT\n\n")
        self.aller_retour(self.accepte, self.vtt(), colle)
        deux = "STYLE\n::cue { color: red; }\n::cue(b) { color: rgb(1, 2, 3); }"
        gras = "STYLE\n::cue { font: bold 12px Arial; }"
        self.accepte(self.vtt(gras), self.vtt(gras.replace(" 12px ", " \t 12px\n")))
        coupe = "STYLE\n::cue{color:red}\n\nSTYLE\n::cue(b){color:rgb(1,2,3)}"
        self.aller_retour(self.accepte, self.vtt(deux), self.vtt(coupe))

    def test_presentation_of_the_announced_scene_may_change(self):
        for cas, avant, apres in (
            ("réglage ajouté", self.vtt(), self.vtt(place_2="line:20%")),
            (
                "réglage changé",
                self.vtt(place_2="line:20%"),
                self.vtt(place_2="line:80%"),
            ),
            ("réglage retiré", self.vtt(place_2="align:start"), self.vtt()),
            ("réglage inconnu", self.vtt(place_2="x:1"), self.vtt(place_2="x:2")),
            (
                "balise",
                self.vtt(deux="<c.bob>Deux.</c>"),
                self.vtt(deux="<c.al>Deux.</c>"),
            ),
            (
                "texte et réglage",
                self.vtt(place_2="line:1"),
                self.vtt(deux="Trois.", place_2="line:2"),
            ),
        ):
            with self.subTest(cas=cas):
                self.accepte(avant, apres)
                entete = f"WEBVTT\n\n{self.JAUNE}"
                self.accepte(*(t.replace("WEBVTT", entete) for t in (avant, apres)))

    # Ce que la chaîne ne sait pas juger : jamais PASS.

    def test_same_value_maybe_written_otherwise_is_unverified(self):
        for cas, attendu, lu in (
            ("couleur nommée", "color: yellow", "color: #ffff00"),
            ("couleur courte", "color: #111", "color: #111111"),
            ("fonction", "color: rgb(255,255,0)", "color: yellow"),
            ("majuscules", "color: yellow", "color: Yellow"),
            ("décimale", "opacity: 0.5", "opacity: .50"),
            ("décimale sans zéro", "opacity: .5", "opacity: .50"),
            ("commentaire dans un mot", "color: yellow", "color: yel/* a */low"),
            ("unité", "font-size: 1em", "font-size: 100%"),
            ("raccourci", "background: black", "background-color: black"),
            ("raccourci long", "font-weight: bold", "font: bold 12px Arial"),
            ("priorité", "color: yellow", "color: yellow !important"),
            ("valeur répétée", "color: yellow", "color: red; color: yellow"),
        ):
            with self.subTest(cas=cas):
                avant, apres = (
                    self.vtt(f"STYLE\n::cue {{ {corps}; }}") for corps in (attendu, lu)
                )
                self.aller_retour(self.doute, avant, apres, "captions.vtt, STYLE")
        self.aller_retour(
            self.doute,
            self.vtt(place="line:20%"),
            self.vtt(place="line:20.0%"),
            "sous-titre à 0.500 s, line : attendu 20%, lu 20.0%",
        )
        nom = '::cue(v[voice="Alice  Martin"])'
        avant, apres = (
            self.vtt(f"STYLE\n{selecteur} {{ color: red; }}", un="<v Alice Martin>Un.")
            for selecteur in (nom, nom.replace("  ", " "))
        )
        self.aller_retour(self.doute, avant, apres, "STYLE")
        regles = ["::cue(.a) { color: red; }", "::cue(.b) { color: blue; }"]
        avant, apres = (
            self.vtt("STYLE\n" + "\n".join(ordre), un="<c.a.b>Un.</c>")
            for ordre in (regles, regles[::-1])
        )
        self.doute(avant, apres, "captions.vtt, STYLE")
        groupe = "STYLE\n::cue(.a), ::cue(.b) { color: red; }"
        separe = "STYLE\n::cue(.a) { color: red; }\n::cue(.b) { color: red; }"
        self.aller_retour(self.doute, self.vtt(groupe), self.vtt(separe), "STYLE")

    def test_style_or_region_without_known_use_is_unverified(self):
        for selecteur in (
            "::cue(.alice)",
            "::cue(:past)",
            "::cue(:not(.x))",
            "::cue(#3)",
            "::cue-region",
            "video::cue",
            "::cue(.x), *",
        ):
            with self.subTest(selecteur=selecteur):
                style = f"STYLE\n{selecteur} {{ color: yellow; }}"
                deux = "<c.alice>Deux.</c>"
                self.aller_retour(
                    self.doute,
                    self.vtt(style, deux=deux),
                    self.vtt(deux=deux),
                    f"STYLE {selecteur}, color : attendu yellow, lu rien",
                )
        self.aller_retour(
            self.doute,
            self.vtt(self.REGION),
            self.vtt(),
            "REGION haut, width : attendu 40%",
        )
        # Classe, voix, balise et identifiant de même nom ne se confondent pas.
        for selecteur, options in (
            (".alice", {"un": "<v alice>Un."}),
            ("v", {"un": "<c.v>Un.</c>"}),
            ("b", {"ids": "bz"}),
            ("#a", {"un": "<c.a>Un.</c>"}),
            ("#a", {"ids": ("a.c", "2")}),
        ):
            with self.subTest(selecteur=selecteur, options=options):
                style = f"STYLE\n::cue({selecteur}) {{ color: yellow; }}"
                self.doute(self.vtt(style, **options), self.vtt(**options), "STYLE")
        # Un mot du texte n'est pas une balise.
        style = "STYLE\n::cue(b) { color: yellow; }"
        self.doute(self.vtt(style, un="a b"), self.vtt(un="a b"), "STYLE")
        # Deux sous-titres portent chacun une des deux classes : aucun ne porte les deux.
        trois = "\n3\n00:00:03.800 --> 00:00:03.900\n<c.fort>Trois.</c>\n"
        style = "STYLE\n::cue(.alice.fort) { color: yellow; }"
        un = "<c.alice>Un.</c>"
        self.doute(self.vtt(style, un=un) + trois, self.vtt(un=un) + trois, "STYLE")
        # Toutes les scènes sont annoncées : plus aucun sous-titre ne prouve l'effet du style.
        toutes = {"changees": ("scene-1", "scene-2")}
        muet = self.vtt(self.JAUNE).replace(f"1\n{self.UN}\nUn.\n\n", "")
        sans = self.vtt().replace(f"1\n{self.UN}\nUn.\n\n", "")
        self.doute(muet, sans, "STYLE ::cue, color")
        self.assertEqual(
            self.verdict(self.vtt(self.JAUNE), self.vtt(), **toutes)[0], "FAIL"
        )

    def test_unknown_writing_is_unverified(self):
        sain = self.vtt(self.JAUNE)
        for cas, avant, apres in (
            ("ancienne valeur", self.vtt(place="align:middle"), self.vtt()),
            ("réglage inconnu", self.vtt(place="couleur:jaune"), self.vtt()),
            ("valeur hors bornes", self.vtt(place="position:150%"), self.vtt()),
            ("nom de réglage seul", self.vtt(place="region:"), self.vtt()),
            (
                "région inconnue",
                self.vtt("REGION\nid:h x:1", place="region:h"),
                self.vtt("REGION\nid:h", place="region:h"),
            ),
            ("réglage d'une région", self.vtt(place="width:40%"), self.vtt()),
            (
                "réglage d'un sous-titre",
                self.vtt("REGION\nid:h size:5%"),
                self.vtt("REGION\nid:h"),
            ),
            ("bloc inconnu", self.vtt("AUTRE\nchose"), self.vtt()),
            ("bloc coupé", self.vtt("AUTRE\nchose"), self.vtt("AUTRE", "chose")),
            ("mots réunis", self.vtt(place="a b"), self.vtt(place="ab")),
            ("presque une note", self.vtt("NOTES\nchose"), self.vtt()),
            ("en-tête", sain.replace("WEBVTT\n", "WEBVTT\nKind: captions\n"), sain),
            (
                "en-tête détaché",
                sain.replace("WEBVTT\n", "WEBVTT\nKind: captions\n"),
                sain.replace("WEBVTT\n", "WEBVTT\n\nKind: captions\n"),
            ),
            ("style tardif", self.vtt() + "\n" + self.JAUNE + "\n", self.vtt()),
            ("région tardive", self.vtt() + "\n" + self.REGION + "\n", self.vtt()),
            (
                "feuille illisible",
                self.vtt("STYLE\n@media all { ::cue { color: red; } }"),
                self.vtt(),
            ),
            ("accolade perdue", sain, sain.replace("; }", "; ")),
        ):
            with self.subTest(cas=cas):
                self.aller_retour(self.doute, avant, apres, "captions.vtt, ")

    def test_identifier_is_unverified_when_a_style_names_another(self):
        style = "STYLE\n::cue(#abc) { color: yellow; }"
        self.doute(
            self.vtt(style, ids="ab"),
            self.vtt(style, ids="cb"),
            "identifiant : attendu a",
        )

        # Le point n'est pas « n'importe quel caractère » ; « \\31 » est l'écriture CSS de « 1 ».
        point = [self.vtt(style, ids=(nom, "2")) for nom in ("a.c", "x")]
        self.doute(*point, "identifiant : attendu a.c, lu x")
        chiffre = self.vtt("STYLE\n::cue(#\\31 ) { color: yellow; }")
        self.doute(
            chiffre, chiffre.replace("\n\n1\n", "\n\n"), "identifiant : attendu 1"
        )
        illisible = "STYLE\n@media all { ::cue(#a) { color: yellow; } }"
        avant, apres = self.vtt(illisible, ids="ab"), self.vtt(illisible, ids="cb")
        self.assertNotEqual(self.verdict(avant, apres)[0], "PASS")

    def test_unreadable_timing_is_unverified_when_it_changes(self):
        # Sans les heures : WebVTT l'admet, la chaîne ne le lit pas.
        court = self.vtt(place="line:20%").replace("00:00:0", "00:0")
        self.doute(court, court.replace("01.700", "01.900"), "minutage illisible")
        # Une flèche dans un bloc REGION le rend illisible : « REGION » doit y rester seul.
        region = self.vtt("REGION\nid:haut --> x", place="region:haut")
        self.doute(region, region.replace("REGION\n", "REGION "), "minutage illisible")
        self.refuse(court, court.replace("20%", "80%"), "line : attendu 20%, lu 80%")
        self.refuse(
            court, court.replace("Un.", "Zéro."), "texte : attendu Un., lu Zéro."
        )

    def test_blocks_without_empty_line_are_read_as_webvtt_says(self):
        trois = "00:00:03.800 --> 00:00:03.900\nTrois.\n"
        for cas, colle in (
            ("style collé", self.vtt(self.JAUNE).replace("}\n\n1\n", "}\n")),
            ("sous-titres collés", self.vtt().replace("Un.\n\n2", "Un.")),
            ("à la scène annoncée", self.vtt(self.JAUNE) + trois),
            ("minutage court", self.vtt() + trois.replace("00:00:", "00:")),
            ("minutages à la suite", self.vtt(un="", deux="") + trois),
        ):
            with self.subTest(cas=cas):
                self.accepte(colle, colle.replace("Deux.", "Autre."))
                for cherche, remplace in (
                    ("Un.", "Zéro."),
                    ("Trois.", "Quatre."),
                    ("yellow", "white"),
                ):
                    if cherche in colle:
                        self.refuse(
                            colle, colle.replace(cherche, remplace), cherche[:-1]
                        )
        # Deux minutages à la suite, sans identifiant.
        suite = f"WEBVTT\n\n{self.UN}\n{self.DEUX}\nDeux.\n"
        self.accepte(suite, suite.replace("Deux.", "Autre."))
        # « 3 --> 4 » n'est pas un minutage : il reste dans la scène annoncée.
        self.accepte(self.vtt(deux="Deux.\nbis\n3 --> 4"), self.vtt())
        entete = f"WEBVTT\nKind: captions\n\n{self.UN}\nUn.\n"
        self.aller_retour(
            self.accepte, entete, entete.replace("captions\n\n", "captions\n")
        )
        # Une ligne faite d'espaces ne sépare rien : le numéro qui suit s'affiche.
        espaces = self.vtt().replace("Un.\n\n", "Un.\n \n")
        self.aller_retour(self.refuse, self.vtt(), espaces, "à 0.500 s, texte")
        self.accepte(espaces, espaces.replace("Deux.", "Autre."))

    def test_other_formats_are_unverified_when_they_change(self):
        ass = (
            "[V4+ Styles]\nStyle: Default,Arial,20,&H0000FFFF\n\n[Events]\n"
            "Dialogue: 0,0:00:00.50,0:00:01.70,Default,Un.\n"
            "Dialogue: 0,0:00:02.50,0:00:03.70,Default,Deux.\n"
        )
        nom = {"nom": "captions.ass"}
        self.accepte(ass, ass, **nom)
        for cherche, remplace in (("&H0000FFFF", "&H00FFFFFF"), ("Deux.", "Trois.")):
            with self.subTest(cherche=cherche):
                self.doute(ass, ass.replace(cherche, remplace), "captions.ass", **nom)
        # Le premier écart suffit : le fichier n'est pas recopié ligne à ligne.
        reserves = self.doute(ass, ass.replace("Default", "Autre"), **nom)
        self.assertNotIn(" | ", reserves)
        ttml = '<tt><!-- a -->\n<p style="jaune">Un.</p>\n</tt>\n'
        nom = {"nom": "captions.ttml"}
        self.assertNotEqual(
            self.verdict(ttml, ttml.replace("jaune", "x"), **nom)[0], "PASS"
        )
        self.doute(ttml, ttml.replace("<!-- a", "<p/><!-- a"), **nom)

    def test_scene_missing_from_the_new_fiche_is_refused(self):
        chemin = self.apres / "provenance-manifest.json"
        garde = chemin.read_text()
        self.addCleanup(chemin.write_text, garde)
        fiche = json.loads(garde)
        fiche["scenes"].pop()
        chemin.write_text(json.dumps(fiche))
        perdu = "sous-titre à 2.500 s, texte : attendu rien, lu Deux."
        self.refuse(self.vtt(), self.vtt(), "scènes : liste", perdu)

    # Messages.

    def test_report_does_not_copy_long_or_private_values(self):
        for cas, valeur in (
            ("chemin", "url(file:///dossier/prive/police.woff)"),
            ("chemin Windows", r"url(C:\prive)"),
            ("adresse", "prive@exemple.fr"),
            ("texte long", "prive " * 14),
        ):
            with self.subTest(cas=cas):
                avant = self.vtt(f"STYLE\n::cue {{ background: {valeur}; }}", un=valeur)
                messages = self.refuse(avant, self.vtt(), "caractères non recopiés")
                self.assertNotIn("prive", messages)
                self.assertIn("STYLE ::cue, background", messages)
        prive = "c:/prive"
        style = f"STYLE\n::cue(#{prive}) {{ x/prive: red; }}"
        region = f"REGION\nid:{prive} width:40%"
        reserves = self.doute(self.vtt(style, region), self.vtt(), "STYLE", "REGION")
        self.assertNotIn("prive", reserves)
        juste = "a" * 80
        self.refuse(self.vtt(un=juste), self.vtt(), f"attendu {juste}, lu Un.")
        self.refuse(self.vtt(un=juste + "a"), self.vtt(), "attendu 81 caractères non")

    # Limites écrites dans le README : ces différences gardent leur PASS.

    def test_written_limits_of_subtitles_are_exact(self):
        for cas, avant, apres in (
            ("retrait par des espaces", self.vtt(un="    Un."), self.vtt()),
            ("identifiant visé par une page", self.vtt(ids="ab"), self.vtt(ids="cb")),
            ("texte d'une note", self.vtt("NOTE Un."), self.vtt("NOTE Deux.")),
        ):
            with self.subTest(cas=cas):
                self.accepte(avant, apres)
        illisible = "STYLE\n::cue { color: yellow"
        self.accepte(self.vtt(illisible), self.vtt(illisible, deux="Autre."))
        # Un fichier que la fiche ne cite pas n'est pas lu.
        for film, contenu in (
            (self.avant, self.vtt(self.JAUNE)),
            (self.apres, self.vtt()),
        ):
            oublie = film / "non-cite.vtt"
            oublie.write_text(contenu)
            self.addCleanup(oublie.unlink)
        self.accepte(self.vtt(), self.vtt())

    def test_written_refusals_of_sane_subtitles_are_exact(self):
        renommee = self.REGION.replace("haut", "zone")
        for cas, avant, apres in (
            (
                "région renommée",
                self.vtt(self.REGION, place="region:haut"),
                self.vtt(renommee, place="region:zone"),
            ),
            (
                "synonyme de couleur",
                self.vtt("STYLE\n::cue { color: aqua; }"),
                self.vtt("STYLE\n::cue { color: cyan; }"),
            ),
            (
                "propriété sans effet",
                self.vtt("STYLE\n::cue { cursor: help; }"),
                self.vtt(),
            ),
            ("réglage par défaut", self.vtt(place="size:100%"), self.vtt()),
            ("espace insécable", self.vtt(un="\u00a0Un."), self.vtt()),
            (
                "minutage sans les heures",
                self.vtt(),
                self.vtt().replace("00:00:0", "00:0"),
            ),
            (
                "espaces du minutage",
                self.vtt(),
                self.vtt().replace(" --> ", "  -->  "),
            ),
        ):
            with self.subTest(cas=cas):
                self.aller_retour(self.refuse, avant, apres)
        virgule = self.vtt().removeprefix("WEBVTT\n\n").replace(".", ",")
        point = virgule.replace("0,500", "0.500")
        self.aller_retour(self.refuse, virgule, point, "temps", nom="captions.srt")


if __name__ == "__main__":
    unittest.main()
