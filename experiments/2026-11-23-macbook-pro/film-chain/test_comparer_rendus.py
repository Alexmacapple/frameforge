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
    Tolérances :
    - son : le seuil du comparateur, -34 dBFS par dixième de seconde ; les notes sont à -13 dBFS ;
    - début d'une piste : 0,08 s, l'écart déjà admis pour la durée du film ;
    - instants à l'intérieur d'une piste secondaire : 0,01 s, la moitié d'une trame AAC ;
    - piste jugeable : plus de -27,9 dBFS, soit 6,1 dB au-dessus du seuil, pour qu'une piste
      baissée de moitié soit toujours vue.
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
        chapitres.write_text(chapitres.read_text().replace("title=Un", "title=Deux"))
        autre = self.variante("autre-titre", *options, depuis=self.principal)
        self.doute(autre, "données 1 (", "contenu changé")
        # À longueur égale, les paquets ne disent rien du premier titre : ffprobe, si.
        chapitres.write_text(chapitres.read_text().replace("title=Deux", "title=Il"))
        meme_longueur = self.variante("il", *options, depuis=self.principal)
        self.doute(meme_longueur, "chapitres « ['Il'] » au lieu de « ['Un'] »")

    def test_each_chapter_title_is_read(self):
        def chapitres(titres):
            source = self.racine / f"{titres}.txt"
            source.write_text(";FFMETADATA1\n" + "".join(
                f"[CHAPTER]\nTIMEBASE=1/10\nSTART={8 * n}\nEND={8 * n + 8}\ntitle={t}\n"
                for n, t in enumerate(titres)
            ))  # fmt: skip
            options = ("-i", str(source), "-map_chapters", "1", "-c", "copy")
            return self.variante(titres, *options, depuis=self.principal)

        self.avant = chapitres("ABCDE")
        for titres in ("AZCDE", "ABCDZ"):
            with self.subTest(titres=titres):
                lus = f"chapitres « {list(titres)} » au lieu de « {list('ABCDE')} »"
                self.doute(chapitres(titres), lus)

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
                # Le rôle est nommé une seule fois, parmi les défauts établis.
                self.assertEqual(self.verdict(film)[2], "")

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

        # Notes de -29 dBFS puis de -26,7 dBFS, de part et d'autre de -27,9, baissées de moitié.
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
        # Un écart dans un seul canal compte pour moitié : -30 dBFS passe, -26 est refusé.
        note = self.DESCRIPTION
        bruit = f"{note}+%s*sin(2*PI*440*t)*{self.PASSAGES}:c=stereo"
        self.avant = self.decrit("stereo", f"{note}|{note}:c=stereo", "-c:a:1", "alac")
        for force, juge in (("0.045", self.accepte), ("0.071", self.refuse)):
            son = f"{note}|{bruit % force}"
            juge(self.decrit(f"un-canal-{force}", son, "-c:a:1", "alac"))
        # Étiquette du fichier entier, et non d'une piste.
        copie = ("-map", "0", "-c", "copy")
        self.accepte(self.variante("etiquette", *copie, "-metadata", "title=Autre"))
        # Proportions changées dans le seul flux H.264 : ffprobe lit celles du conteneur.
        flux = ("-bsf:v", "h264_metadata=sample_aspect_ratio=4/3")
        self.accepte(self.variante("proportions", *copie, *flux))
        # Son comparé à 48 000 échantillons par seconde : rien n'est vu au-dessus de 24 kHz.
        self.avant = self.aigu("sans-aigu", 0)
        self.accepte(self.aigu("27-khz", 27000))
        self.refuse(self.aigu("20-khz", 20000), "scene-1 : son 2 (")

    def aigu(self, nom, frequence):
        """La description, avec une composante aiguë, à 96 000 échantillons par seconde."""
        son = f"aevalsrc={self.DESCRIPTION}+0.3*sin(2*PI*{frequence}*t):d=4:s=96000"
        alac = ("-c:a:1", "alac")
        return self.variante(
            nom, "-f", "lavfi", "-i", son, *self.DEUX, *alac, depuis=self.principal
        )

    # Reprise après la première vérification : films à un seul son, lecture, affichage, bornes.

    def seul_son(self, film):
        """Le même film, réduit à son image et à sa seconde piste son."""
        pistes = ("-map", "0:v", "-map", "0:a:1", "-c", "copy")
        return self.variante(f"{film.name}-seul", *pistes, depuis=film)

    def abime(self, nom, piste, rangs, depuis):
        """Remplace des paquets d'une piste par des octets que son décodeur refuse."""
        film = self.racine / nom
        shutil.copytree(depuis, film)
        paquets = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", piste, "-show_entries",
                 "packet=pos,size", "-of", "json", str(film / "film.mp4")]
            )
        )["packets"]  # fmt: skip
        octets = bytearray((film / "film.mp4").read_bytes())
        for paquet in paquets[slice(*rangs)]:
            debut, taille = int(paquet["pos"]), int(paquet["size"])
            octets[debut : debut + taille] = b"\xff" * taille
        (film / "film.mp4").write_bytes(octets)
        return film

    def fiche(self, nom, depuis, **champs):
        """Le même film, avec une fiche dont des champs changent."""
        film = self.racine / nom
        shutil.copytree(depuis, film)
        fiche = film / "provenance-manifest.json"
        fiche.write_text(json.dumps({**json.loads(fiche.read_text()), **champs}))
        return film

    def test_ordinary_films_are_accepted(self):
        son = f"aevalsrc=0.3*sin(2*PI*330*t)*{self.PASSAGES}:d=4:s=48000"
        trois = self.variante(
            "trois", "-f", "lavfi", "-i", son, "-map", "0", "-map", "1", "-c", "copy",
            "-c:a:2", "aac",
        )  # fmt: skip
        for film in (self.principal, self.avant, trois):
            self.avant = film
            for nom, options in (
                ("copie", ("-c", "copy")),
                ("aac-128", ("-c:v", "copy", "-c:a", "aac", "-b:a", "128k")),
                ("aac-256", ("-c:v", "copy", "-c:a", "aac", "-b:a", "256k")),
                ("alac", ("-c:v", "copy", "-c:a", "alac")),
                ("44100", ("-c:v", "copy", "-c:a", "aac", "-ar", "44100")),
                ("48000", ("-c:v", "copy", "-c:a", "aac", "-ar", "48000")),
            ):
                with self.subTest(film=film.name, nom=nom):
                    nom = f"{film.name}-{nom}"
                    self.accepte(self.variante(nom, "-map", "0", *options))
        self.avant = self.principal
        autre_encodeur = ("-c", "copy", "-metadata:s:v", "encoder=Autre")
        self.accepte(self.variante("autre-encodeur", *autre_encodeur))
        hevc = ("-c:v", "libx265", "-x265-params", "log-level=error", "-c:a", "copy")
        self.accepte(self.variante("hevc", *hevc))
        # En H.264, une plage de couleurs réduite se lit de même, qu'elle soit annoncée ou non.
        reduite = ("-c", "copy", "-bsf:v", "h264_metadata=video_full_range_flag=0")
        self.accepte(self.variante("plage-reduite", *reduite))
        # Une copie par FFmpeg retire la date de création ; l'image et le son n'y perdent rien.
        date = ("-c", "copy", "-metadata", "creation_time=2027-01-02T10:00:00Z")
        self.avant = self.variante("datee", *date)
        self.accepte(self.variante("datee-copie", "-c", "copy"))

    def test_single_sound_track_counts_channel_by_channel(self):
        note = self.DESCRIPTION

        def seul(nom, gauche, droite):
            son = f"{gauche}|{droite}:c=stereo"
            return self.seul_son(self.decrit(nom, son, "-c:a:1", "alac"))

        # Deux canaux opposés s'annulent une fois mélangés ; le film n'est pas muet pour autant.
        self.avant = seul("opposes", note, f"-1*{note}")
        for nom, *canaux in (
            ("muet", "0", "0"),
            ("echange", f"-1*{note}", note),
            ("droite-muette", note, "0"),
        ):
            with self.subTest(nom=nom):
                self.refuse(seul(nom, *canaux), "scene-1 : son différent")
        self.avant = seul("gauche", note, "0")
        self.refuse(seul("droite", "0", note), "scene-1 : son différent")
        self.avant = seul("identiques", note, note)
        self.refuse(seul("un-canal", note, "0"), "scene-1 : son différent")

    def test_gap_inside_a_single_sound_track_is_refused(self):
        self.avant = self.decrit("court", self.DESCRIPTION, duree=3.5)
        troue = self.seul_son(self.troue(250))
        self.avant = self.seul_son(self.avant)
        self.assertNotIn("scene-1", self.refuse(troue, "scene-2 : son différent"))

    def test_single_unreadable_sound_track_is_unverified(self):
        # Paquets de la fin, dans le silence : rien ne s'entend, mais la lecture échoue.
        self.avant = intact = self.seul_son(self.avant)
        abime = self.abime("abime", "a:0", (172, 181), intact)
        self.doute(abime, "son 1 (", "lecture impossible (après)")
        self.avant = abime
        self.doute(intact, "son 1 (", "lecture impossible (avant)")

    def test_unreadable_track_does_not_hide_the_others(self):
        # Abîmé dès son premier paquet, que FFmpeg lit à l'ouverture, quelle que soit la piste voulue.
        abime = self.abime("abime", "a:0", (0, 1), self.decrit("muette", "0"))
        statut, ecarts, reserves = self.verdict(abime)
        self.assertEqual(statut, "FAIL")
        self.assertIn("scene-1 : son 2 (", ecarts)
        seul = "son 1 (langue fra, rôle default) : lecture impossible (après)"
        self.assertEqual(reserves, seul)

    def test_same_damage_on_both_sides_is_never_accepted(self):
        sous_titres = self.racine / "sous-titres.srt"
        sous_titres.write_text("1\n00:00:00,500 --> 00:00:01,500\nUn.\n")
        complet = self.variante(
            "complet", "-f", "lavfi", "-i", self.IMAGE, "-i", str(sous_titres),
            "-map", "0", "-map", "1", "-map", "2", "-c", "copy", "-c:a:1", "aac",
            "-ac:a:1", "6", "-c:v:1", "libx264", "-c:s", "mov_text",
        )  # fmt: skip
        self.avant = complet
        self.accepte(self.fiche("copie", complet))
        for piste, rangs, nom in (
            ("v:0", (60, 62), "vidéo 1 ("),
            ("v:1", (60, 62), "vidéo 2 ("),
            ("a:0", (172, 181), "son 1 ("),
            ("a:1", (100, 110), "son 2 ("),
            ("s:0", (1, 2), "sous-titres 1 ("),
        ):
            with self.subTest(piste=piste):
                self.avant = complet
                abime = self.abime(f"abime-{piste[0]}{piste[2]}", piste, rangs, complet)
                self.assertNotEqual(self.verdict(abime)[0], "PASS")
                self.avant = abime
                self.doute(abime, nom, "lecture impossible (avant et après)")

    def test_truncated_film_is_never_accepted(self):
        debut = ("-map", "0", "-c", "copy", "-movflags", "+faststart")
        self.avant = entier = self.variante("entier", *debut)
        tronque = self.variante("tronque", *debut)
        octets = (tronque / "film.mp4").read_bytes()
        (tronque / "film.mp4").write_bytes(octets[: len(octets) * 97 // 100])
        self.assertNotEqual(self.verdict(tronque)[0], "PASS")
        self.avant = tronque
        self.assertNotEqual(self.verdict(entier)[0], "PASS")
        # Pour l'image, FFmpeg signale le fichier incomplet mais termine sans échec.
        image = "vidéo 1 (langue und, rôle default) : lecture impossible"
        self.doute(tronque, f"{image} (avant et après)")

    def test_interrupted_reading_proves_nothing(self):
        for code, lu in ((0, True), (-9, False)):
            fini = subprocess.CompletedProcess([], code, b"", b"")
            with mock.patch("comparer_rendus.subprocess.run", return_value=fini):
                self.assertIs(comparer_rendus.lisible("film.mp4", 0), lu)

    def test_display_settings_of_any_picture_are_compared(self):
        copie = ("-map", "0", "-c", "copy")
        self.avant = self.variante(
            "deux-images", "-f", "lavfi", "-i", self.IMAGE, "-map", "0", "-map", "1",
            "-c", "copy", "-c:v:1", "libx264",
        )  # fmt: skip
        retournee = self.variante(
            "retournee", "-display_rotation:v:1", "180", "-i",
            str(self.avant / "film.mp4"), "-map", "1", "-c", "copy",
        )  # fmt: skip
        self.doute(retournee, "vidéo 2 (", "side_data_list")
        # Mêmes paquets, mais annoncés sous un autre code : un lecteur peut les refuser.
        autre_code = self.variante("avc3", *copie, "-tag:v:1", "avc3")
        self.doute(autre_code, "vidéo 2 (", "codec_tag_string « avc3 »")
        # Réglages de la seule image d'un film : la mesure des images ne les voit pas.
        self.avant = self.principal
        tournee = self.variante(
            "tournee", "-display_rotation", "180", "-i",
            str(self.avant / "film.mp4"), "-map", "1", "-c", "copy",
        )  # fmt: skip
        self.doute(tournee, "vidéo 1 (", "side_data_list")
        recadree = self.variante(
            "recadree", *copie, "-bsf:v", "h264_metadata=crop_right=8"
        )
        self.assertEqual(self.lancer(recadree)[0], 1)
        for fait, *options in (
            ("sample_aspect_ratio", "-aspect", "2.5"),
            # Plage annoncée pleine à tort : l'image ne change que de 9 sur 255, sous le seuil.
            ("color_range", "-bsf:v", "h264_metadata=video_full_range_flag=1"),
            ("color_primaries", "-bsf:v", "h264_metadata=colour_primaries=9"),
            ("color_transfer", "-bsf:v", "h264_metadata=transfer_characteristics=16"),
        ):
            with self.subTest(fait=fait):
                self.doute(self.variante(fait, *copie, *options), "vidéo 1 (", fait)
        # La règle de H.264 sur la plage non annoncée n'est pas étendue aux autres codages.
        mpeg4 = self.variante("mpeg4", "-c:v", "mpeg4", "-c:a", "copy")
        image = comparer_rendus.pistes(mpeg4 / "film.mp4")["vidéo 1"]
        self.assertNotIn("color_range", image["faits"])

    def test_each_label_of_a_track_is_compared(self):
        def nomme(nom, *etiquettes, film=""):
            options = (x for e in etiquettes for x in ("-metadata:s:a", e))
            return self.variante(
                nom, "-c", "copy", *options, "-metadata", f"title={film}",
                depuis=self.principal,
            )  # fmt: skip

        voix, titre = "handler_name=Voix", "title=Audiodescription"
        self.avant = nomme("deux", voix, titre)
        self.accepte(nomme("memes", voix, titre))
        for nom, *etiquettes in (
            ("collees", "handler_name=Voix, name=Audiodescription"),
            ("autre-gestionnaire", "handler_name=Commentaire", titre),
            ("retiree", voix),
            ("videe", voix, "title="),
        ):
            with self.subTest(nom=nom):
                self.doute(nomme(nom, *etiquettes), "son 1 (", "étiquette")
        self.doute(nomme("vers-le-film", voix, film="Audiodescription"), "son 1 (")
        self.avant = nomme("sur-le-film", voix, film="Audiodescription")
        self.doute(nomme("vers-la-piste", voix, titre), "son 1 (", "Audiodescription")

    def test_fiche_without_any_scene_is_refused(self):
        plein, vide = self.principal, self.fiche("vide", self.principal, scenes=[])
        muet = self.variante("muet", "-c:v", "copy", "-af", "volume=0", depuis=vide)
        self.avant = vide
        for apres in (muet, plein):
            with (
                self.subTest(apres=apres.name),
                self.assertRaisesRegex(ValueError, "fiche_sans_scene"),
            ):
                comparer_rendus.comparer(vide, apres)
        code, affiche, _ = self.lancer(muet)
        self.assertEqual((code, affiche["statut"]), (1, "FAIL"))
        self.avant = plein
        self.refuse(vide, "scènes : liste")

    def test_film_with_one_scene_or_an_empty_one_is_measured(self):
        scenes = json.loads(
            (self.principal / "provenance-manifest.json").read_text()
        )["scenes"]  # fmt: skip
        self.avant = self.fiche("une", self.principal, scenes=scenes[:1])
        self.accepte(self.fiche("une-copie", self.avant))
        muet = self.variante("une-muette", "-c:v", "copy", "-af", "volume=0")
        self.refuse(muet, "scene-1 : son différent")
        # Deux scènes au même instant : la première ne dure rien.
        scenes[1]["narration"]["start_s"] = 0
        sans_duree = self.fiche("sans-duree", self.principal, scenes=scenes)
        with self.assertRaises(ValueError):
            comparer_rendus.comparer(sans_duree, sans_duree)

    def test_announced_change_that_cannot_be_measured_is_unverified(self):
        six = ("-c:a:1", "alac", "-ac:a:1", "6")
        self.avant = self.decrit("six", self.DESCRIPTION, *six)
        coupe = self.DESCRIPTION + r"*(1-between(t\,2.85\,3.05))"
        coupe = self.decrit("coupe", coupe, *six)
        self.doute(coupe, "scene-2", "non mesuré", changees=["scene-2"])
        # Rien ne change et tout est mesuré ou identique : l'annonce est fausse.
        copie = self.variante("copie", "-map", "0", "-c", "copy")
        self.refuse(copie, "aucun changement dans le film", changees=["scene-2"])

    def test_announced_scene_with_a_single_sound_track(self):
        self.avant = self.seul_son(self.avant)
        muet = self.DESCRIPTION + r"*lt(t\,2)"
        muet = self.seul_son(self.decrit("muet", muet))
        self.doute(muet, "scene-2", "son devenu muet", changees=["scene-2"])
        # Une nouvelle voix est acceptée : l'outil ne dit pas si c'est la bonne.
        autre = self.DESCRIPTION + r"*(1-0.5*gt(t\,2))"
        autre = self.seul_son(self.decrit("autre", autre))
        self.accepte(autre, changees=["scene-2"])

    def test_channel_layouts_left_to_the_packets(self):
        pistes = ("-map", "0", "-c", "copy", "-c:a:1", "aac")
        self.avant = self.variante("six", *pistes, "-ac:a:1", "6")
        muet = "pan=5.1|c0=c0|c1=c1|c2=0*c2|c3=c3|c4=c4|c5=c5"
        un_canal = self.variante("un-canal", *pistes, "-filter:a:1", muet)
        self.doute(un_canal, "son 2 (", "6 canaux")
        # Mêmes octets, seuls les instants de la fin ont reculé.
        self.avant = self.decrit("court", self.DESCRIPTION, "-ac:a:1", "6", duree=3.5)
        self.doute(self.troue(220), "son 2 (", "6 canaux")
        self.avant = self.principal
        stereo = self.variante("stereo", "-c:v", "copy", "-c:a", "aac", "-ac", "2")
        self.doute(stereo, "son 1 (", "2 canaux au lieu de 1")

    def test_start_tolerance_is_exact(self):
        self.avant = self.principal
        films = {
            instant: self.retarde(f"debut-{instant}", f"0.{instant}", "1:a:0")
            for instant in ("200", "279", "280", "281")
        }
        self.avant = films["200"]
        self.accepte(films["279"])
        self.accepte(films["280"])
        self.refuse(films["281"], "son 1 (", "début à 0.281 s au lieu de 0.200 s")
        self.avant = films["280"]
        self.accepte(films["200"])

    # Retouche après la seconde vérification : origine commune, cadence, durée seule.

    def decale(self, nom, secondes, *pistes, depuis):
        """Copie, paquet pour paquet, des pistes retardées ; `0:v` reprend l'image sans retard."""
        return self.variante(
            nom, "-itsoffset", secondes, "-i", str(depuis / "film.mp4"),
            *(x for piste in pistes for x in ("-map", piste)), "-c", "copy",
            depuis=depuis,
        )  # fmt: skip

    def test_picture_and_sound_shifted_together_are_accepted(self):
        deux_alac = ("-map", "0", "-c:v", "copy", "-c:a", "alac")
        deux = self.variante("deux-alac", *deux_alac)
        for film in (self.seul_son(deux), deux):
            self.avant = film
            remis = ("-map", "0", "-c", "copy", "-avoid_negative_ts", "make_zero")
            self.accepte(self.variante(f"{film.name}-remis-a-zero", *remis))
            for secondes in ("0.05", "0.5"):
                nom = f"{film.name}-{secondes}"
                with self.subTest(nom=nom):
                    ensemble = self.decale(nom, secondes, "1", depuis=film)
                    self.accepte(ensemble)
                    self.avant = ensemble
                    self.accepte(film)
                    self.avant = film

    def test_sound_removed_from_a_late_track_is_to_be_heard(self):
        # Une note tenue jusqu'au début de la scène 2, puis la voix, présente ou supprimée.
        tenue = r"0.4*sin(2*PI*547*t)*between(t\,1.8\,2.4999)"

        def seul(nom, voix):
            son = f"{tenue}+{voix}"
            return self.seul_son(self.decrit(nom, son, "-c:a:1", "alac", duree=3.8))

        entier = seul("continu", self.DESCRIPTION)
        coupe = seul("coupe", self.DESCRIPTION + r"*lt(t\,2)")
        muet = "scene-2 : à écouter, son devenu muet"

        def retarde(*retards):
            return (
                self.decale(f"{f.name}-{retards}", str(r), "0:v", "1:a", depuis=f)
                for f, r in zip((entier, coupe), retards)
            )

        for retards in ((0, 0), (0, 0.01), (0, 0.06), (0, 0.08), (0.06, 0)):
            with self.subTest(retards=retards):
                self.avant, apres = retarde(*retards)
                self.doute(apres, muet, changees=["scene-2"])
                self.refuse(apres, "scene-2 : son différent")
        # Limite écrite : dans le film d'avant aussi, la note de la scène 1 déborde sur la scène 2.
        self.avant, apres = retarde(0.06, 0.06)
        self.accepte(apres, ["scene-2"])

    def note(self, debut, fin, frequence):
        return rf"0.3*sin(2*PI*{frequence}*t)*gte(t\,{debut})*lt(t\,{fin})"

    def pose(self, nom, retard, *notes):
        """Un film à un seul son, fait de notes, qui commence `retard` secondes après l'image."""
        son = "+".join(notes)
        son = self.seul_son(self.decrit(nom, son, "-c:a:1", "alac", duree=3.4))
        return self.decale(f"{nom}-pose", str(retard), "0:v", "1:a", depuis=son)

    def test_sound_removed_between_two_voices_is_to_be_heard(self):
        # Dans le film d'avant, les deux voix voisines touchent les bornes de la scène du milieu.
        voisines = self.note(0.5, 1.44, 410), self.note(2.44, 3.2, 680)
        une, deux = json.loads(
            (self.principal / "provenance-manifest.json").read_text()
        )["scenes"]  # fmt: skip
        instants = {**deux["narration"], "start_s": 1.5}
        scenes = [une, {**deux, "scene_id": "milieu", "narration": instants}, deux]
        entier = self.pose("entier", 0.06, *voisines, self.note(1.6, 2.2, 520))
        self.avant = self.fiche("trois-scenes", entier, scenes=scenes)
        for retard in (0, 0.03, 0.06, 0.12, 0.14):
            with self.subTest(retard=retard):
                coupe = self.pose(f"coupe-{retard}", retard, *voisines)
                coupe = self.fiche(f"fiche-{retard}", coupe, scenes=scenes)
                muet = "milieu : à écouter, son devenu muet"
                self.doute(coupe, muet, changees=["milieu"])
                self.refuse(coupe, "milieu : son différent")

    def test_replaced_sound_is_heard_where_it_starts(self):
        # La voix suit de près le début de la scène 2 : reculée avec sa piste, elle en sortirait.
        for retard in (0.06, 0.2, 0.5):
            with self.subTest(retard=retard):
                instants = round(2.51 - retard, 2), 2.5
                self.avant = self.pose(
                    f"voix-{retard}", retard, self.note(*instants, 660)
                )
                autre = self.pose(f"autre-{retard}", retard, self.note(*instants, 880))
                self.accepte(autre, ["scene-2"])
                self.refuse(autre, "scene-2 : son différent")

    def test_silence_is_judged_at_the_instants_of_the_film_too(self):
        # Pistes posées à 0,5 s : ce retard retiré, la voix de la scène 2 entrerait dans la scène 1.
        premiere, seconde = self.note(0.3, 0.9, 660), self.note(2.2, 2.9, 660)
        self.avant = self.pose("deux-voix", 0.5, premiere, seconde)
        muet = "scene-1 : à écouter, son devenu muet"
        self.doute(self.pose("une-voix", 0.5, seconde), muet, changees=["scene-1"])

    def test_start_tolerance_ignores_the_subtitles(self):
        sous_titres = self.racine / "sous-titres.srt"
        sous_titres.write_text("1\n00:00:00,000 --> 00:00:01,000\nUn.\n")

        def sous_titre(film):
            return self.variante(
                f"{film.name}-st", "-i", str(sous_titres), "-map", "0", "-map", "1",
                "-c", "copy", "-c:s", "mov_text", depuis=film,
            )  # fmt: skip

        seul = self.seul_son(self.decrit("alac", self.DESCRIPTION, "-c:a:1", "alac"))
        tardif = self.decale("tardif", "0.05", "0:v", "1:a", depuis=seul)
        self.avant = sous_titre(seul)
        self.accepte(sous_titre(tardif))

    def test_two_sounds_late_together_are_refused(self):
        # Ils restent ensemble, mais s'écartent tous deux de l'image : rien n'est compensé.
        deux_alac = ("-map", "0", "-c:v", "copy", "-c:a", "alac")
        self.avant = alac = self.variante("deux-alac", *deux_alac)
        tardifs = self.decale("tardifs", "0.05", "0:v", "1:a", depuis=alac)
        self.refuse(tardifs, "scene-1 : son 1 (", "scene-1 : son 2 (")

    def test_other_frame_rates_are_unverified(self):
        blanc = "drawbox=color=white:t=fill:enable='gte(t,3)'"
        for cadence in ("10", "25", "30000/1001", "60"):
            with self.subTest(cadence=cadence):
                nom = f"image-{cadence.replace('/', '-')}"
                image = self.IMAGE.replace("rate=30", f"rate={cadence}")
                self.avant = self.film(nom, image, self.VOIX)
                attendu = "vidéo 1 (", "images par seconde, mesure prévue pour 30"
                fin = self.variante(f"{nom}-fin", "-vf", blanc, "-c:a", "copy")
                self.doute(fin, *attendu)
                self.doute(fin, *attendu, "non mesuré", changees=["scene-2"])
                scenes = comparer_rendus.comparer(self.avant, fin)["scenes"]
                self.assertEqual([s["ecart_image"] for s in scenes], [None, None])
                # Un défaut établi sans l'image le reste.
                muet = self.variante(f"{nom}-muet", "-c:v", "copy", "-af", "volume=0")
                self.refuse(muet, "scene-1 : son différent")

    def test_uneven_pictures_are_unverified(self):
        # Une image sur deux en retard, puis des images retirées : une seule des deux cadences le dit.
        for nom, instants, lues in (
            ("boiteuse", "settb=1/60,setpts='2*N+mod(N,2)*lt(N,100)'", "30/1 et 60/1"),
            ("trouee", "select='not(between(n,90,99))'", "30/1 et 55/2"),
        ):
            with self.subTest(nom=nom):
                options = ("-fps_mode", "passthrough", "-enc_time_base", "1/60")
                film = self.variante(
                    nom, "-vf", instants, *options, "-c:a", "copy", depuis=self.principal
                )  # fmt: skip
                self.avant = film
                self.doute(film, f"{lues} images par seconde, mesure prévue pour 30")

    def test_duration_alone_is_compared(self):
        self.accepte(self.decrit("4.080", self.DESCRIPTION, duree=4.08))
        # Un silence de plus : mêmes images, mêmes sons, seule la durée le dit.
        plus_long = self.decrit("4.081", self.DESCRIPTION, duree=4.081)
        duree = "durée : 4.000 s et 120 images, puis 4.081 s et 120 images"
        self.assertEqual(self.refuse(plus_long), duree)

    def test_halved_track_is_seen_above_the_written_margin(self):
        def carre(amplitude):
            son = f"{amplitude}/32768*sgn(sin(2*PI*440*t))"
            return self.decrit(f"carre-{amplitude}", son, "-c:a:1", "alac")

        # -27,99 dBFS : sa moitié reste sous le seuil, la piste n'est donc pas jugeable.
        self.avant = carre(1306)
        self.doute(carre(653), "son 2 (", "trop faible")
        # -27,88 dBFS : sa moitié dépasse le seuil.
        self.avant = carre(1322)
        self.refuse(carre(661), "scene-1 : son 2 (")

    def test_faint_passage_split_by_the_measure_is_unverified(self):
        # La scène 2 commence à 2,55 s : ses tranches coupent en deux ce passage de 0,1 s.
        scenes = json.loads(
            (self.principal / "provenance-manifest.json").read_text()
        )["scenes"]  # fmt: skip
        scenes[1]["narration"]["start_s"] = 2.55

        def bref(amplitude):
            son = rf"{amplitude}*sgn(sin(2*PI*440*t))*between(t\,2.6\,2.7)"
            film = self.decrit(f"bref-{amplitude}", son, "-c:a:1", "alac")
            return self.fiche(f"fiche-{amplitude}", film, scenes=scenes)

        self.avant = bref("0.05")
        self.doute(bref("0.025"), "son 2 (", "trop faible")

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
