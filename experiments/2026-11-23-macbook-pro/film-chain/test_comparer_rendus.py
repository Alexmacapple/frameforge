"""Comparaison de deux rendus : mêmes scènes, une seule scène changée, défauts signalés."""

import contextlib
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


if __name__ == "__main__":
    unittest.main()
