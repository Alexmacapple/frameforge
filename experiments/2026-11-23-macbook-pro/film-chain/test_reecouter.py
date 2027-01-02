"""Alertes de parole : ce que la recette en garde, puis leur réécoute au clavier (issue 133).

Le film d'essai dure seize secondes. Son unique son monte régulièrement de 200 à 1 800 Hz : la
hauteur entendue à un endroit d'un extrait dit de quel instant du film il vient. Un repère se
vérifie donc dans le son lui-même, sans croire ce que l'outil annonce. Aucun vrai moteur d'écoute,
aucun son joué.
"""

import contextlib
import hashlib
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from array import array
from pathlib import Path
from unittest import mock

import recette
import reecouter

DUREE = 16
IMAGE = f"color=c=0x336699:size=64x36:rate=30:duration={DUREE}"
GAMME = "0.3*sin(2*PI*(200*t+50*t*t))"
# Écart admis entre le repère annoncé et l'instant lu dans le son. Deux trames AAC de 1 024
# échantillons à 48 kHz durent 0,043 s ; le contrôleur arrondit l'instant à 0,01 s.
TOLERANCE = 0.05
# Écart admis là où le calage seul est en cause : l'arrondi du contrôleur, 0,005 s, et la lecture
# de la hauteur, moins de 0,001 s. Une seule trame AAC perdue, 0,021 s, le dépasse.
CALAGE = 0.01
# Trois pertes de 0,085 s : chacune est plus courte que ce que FFmpeg comble sans réglage.
TROIS_TROUS = (
    "noise=drop='between(pts*tb,12.15,12.23)+between(pts*tb,12.4,12.48)"
    "+between(pts*tb,12.7,12.78)'"
)


def ffmpeg(*arguments):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, arguments)], check=True
    )


def mire(cible, son=f"{GAMME}|{GAMME}"):
    ffmpeg(
        "-f", "lavfi", "-i", IMAGE,
        "-f", "lavfi", "-i", f"aevalsrc={son}:d={DUREE}:s=48000",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
        cible,
    )  # fmt: skip


def heure_du_film(extrait, place):
    """Instant du film entendu à cette place d'un extrait, lu dans la hauteur du son ; None en silence."""
    with wave.open(str(extrait)) as son:
        rythme, canaux = son.getframerate(), son.getnchannels()
        valeurs = array("h", son.readframes(son.getnframes()))[::canaux]
    debut = max(0, round((place - 0.05) * rythme))
    passages = [
        k + valeurs[k] / (valeurs[k] - valeurs[k + 1])
        for k in range(debut, min(len(valeurs) - 1, debut + round(0.1 * rythme)))
        if valeurs[k] < 0 <= valeurs[k + 1]
    ]
    if len(passages) < 10:
        return None
    hauteur = (len(passages) - 1) * rythme / (passages[-1] - passages[0])
    milieu = (passages[0] + passages[-1]) / 2 / rythme
    return (hauteur - 200) / 100 + place - milieu


def place_dans(extrait, heure):
    """Place d'un extrait où s'entend cet instant du film, comme un moteur daterait un mot."""
    lues = [(n / 20, heure_du_film(extrait, n / 20)) for n in range(1, 60)]
    place, lue = min(
        ((p, h) for p, h in lues if h is not None), key=lambda x: abs(x[1] - heure)
    )
    return place + heure - lue


def dit(texte, *instants):
    """Réponse d'un moteur d'écoute : un instant par mot, toutes les demi-secondes par défaut."""
    mots = texte.split()
    return [
        {"text": mot, "start": debut}
        for mot, debut in zip(mots, instants or [0.5 * i for i in range(len(mots))])
    ]


def phrase(nom, debut, duree, texte):
    return {
        "scene_id": nom,
        "shot_type": "continuous_action",
        "gesture_events": [],
        "result": {"event": None, "observed_key": None, "expected": None},
        "narration": {
            "text": texte,
            "audio_ref": f"{nom}.wav",
            "start_s": debut,
            "duration_s": duree,
        },
        "caption": {"start_s": debut, "end_s": debut + duree},
        "evidence_status": "observed",
    }


class FilmDEssai(unittest.TestCase):
    """Trois phrases, à 0, 5 et 12 secondes. Les autres contrôles de la recette échouent, sans effet ici."""

    @classmethod
    def setUpClass(cls):
        dossier = tempfile.TemporaryDirectory()
        cls.addClassCleanup(dossier.cleanup)
        cls.source = Path(dossier.name) / "mire.mp4"
        mire(cls.source)

    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.film = Path(dossier.name) / "film"
        self.film.mkdir()
        self.video = self.film / "film.mp4"
        self.video.write_bytes(self.source.read_bytes())
        self.rapport = Path(dossier.name) / "recette.json"
        self.fiche = {
            "manifest_version": 1,
            "pins_ref": "input-pins.json",
            "film": {
                "id": "essai",
                "duration_s": DUREE,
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
                "sha256": None,
                "authorization": "Page d'essai.",
                "captured_on": "2027-01-01",
            },
            "capture": {"media_ref": "capture.mp4", "events_ref": None},
            "scenes": [
                phrase("accueil", 0, 3, "Paul ouvre la porte."),
                phrase("porte", 5, 3, "La porte reste ouverte."),
                phrase("arrivee", 12, 3, "Marie arrive maintenant."),
            ],
        }
        self.entendu = {}
        self.extraits = {}

    def empreinte(self):
        return hashlib.sha256(self.video.read_bytes()).hexdigest()

    def ecouter(self, _moteur, audio, modele, _ecoutes):
        """Faux moteur : redit la phrase prévue, ou ce que le test lui fait entendre."""
        rang = int(audio.stem)
        self.extraits[rang] = audio.read_bytes()
        reponse = self.entendu.get((rang, modele), self.entendu.get(rang))
        if reponse is None:
            reponse = dit(self.fiche["scenes"][rang - 1]["narration"]["text"])
        return reponse(audio) if callable(reponse) else reponse

    def recetter(self, moteur="http://127.0.0.1:1"):
        """Lance la recette avec le faux moteur et rend le rapport relu sur le disque."""
        (self.film / "provenance-manifest.json").write_text(json.dumps(self.fiche))
        self.rapport.unlink(missing_ok=True)
        with (
            mock.patch.object(recette.controler_narration, "ecouter", self.ecouter),
            # Noir, plans fixes et niveau ne comptent pas ici : leur mesure prend une seconde.
            mock.patch.object(
                recette.content_check, "measure", side_effect=ValueError("hors sujet")
            ),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            try:
                recette.recetter(self.film, self.rapport, moteur)
            except Exception as erreur:  # noqa: BLE001
                self.fail(f"la recette s'est arrêtée sans rapport : {erreur}")
        rapport = json.loads(self.rapport.read_text("utf-8"))
        if rapport["alertes_parole"] is not None:
            # Tout rapport que la recette écrit passe les contrôles de la réécoute.
            try:
                lues = reecouter.alertes_du_rapport(
                    self.rapport, rapport["film_sha256"]
                )
            except ValueError as refus:
                self.fail(f"rapport écrit par la recette, puis refusé : {refus}")
            self.assertEqual(lues, rapport["alertes_parole"])
        return rapport

    def parole(self, rapport):
        return next(c for c in rapport["controles"] if c["controle"] == "parole")

    def alertes(self, **options):
        rapport = self.recetter(**options)
        self.assertIn("alertes_parole", set(rapport))
        return rapport["alertes_parole"]


class ReperesDesAlertes(FilmDEssai):
    def test_alert_keeps_what_finds_it_in_the_film(self):
        # Le cas de l'issue 133 : phrase à 12 s, écart à 1,25 s de l'extrait, donc 13,25 s du film.
        self.entendu[3] = dit("Sylvie arrive maintenant", 1.25, 1.75, 2.25)
        self.assertEqual(
            self.alertes(),
            [
                {
                    "id": "phrase-3-mot-1",
                    "statut": "UNVERIFIED",
                    "scene": "arrivee",
                    "prevu": "marie",
                    "entendu": "sylvie",
                    "niveau": "confirme",
                    "instant_extrait_s": 1.25,
                    "instant_film_s": 13.25,
                    "repere": "mesuré",
                    "film_sha256": self.empreinte(),
                }
            ],
        )
        # Le son de l'extrait, à 1,25 s, est bien celui du film à 13,25 s.
        extrait = self.film.parent / "extrait.wav"
        extrait.write_bytes(self.extraits[3])
        self.assertAlmostEqual(heure_du_film(extrait, 1.25), 13.25, delta=TOLERANCE)
        # Le moteur reçoit un seul canal, comme avant ; la mire en a deux.
        with wave.open(str(extrait)) as son:
            self.assertEqual(son.getnchannels(), 1)

    def test_statuses_and_texts_of_the_report_are_unchanged(self):
        # Témoin : ce que lisaient les rapports d'avant reste écrit à la même place.
        self.entendu[3] = dit("Sylvie arrive maintenant")
        rapport = self.recetter()
        self.assertEqual(
            self.parole(rapport),
            {
                "controle": "parole",
                "statut": "UNVERIFIED",
                "detail": "arrivee : prévu « marie », entendu « sylvie »",
            },
        )
        self.assertLessEqual(
            {"statut", "film", "film_sha256", "fiche_sha256", "controles"}, set(rapport)
        )

    def test_missing_word_has_an_estimated_place(self):
        for entendu, prevu, instant in (
            # Un mot absent : le début du mot entendu ensuite.
            (dit("Marie maintenant", 0.5, 1.5), "arrive", 13.5),
            # La fin absente : le dernier mot entendu.
            (dit("Marie arrive", 0.5, 1.0), "maintenant", 13.0),
            # Rien d'entendu : le début de la phrase.
            ([], "marie arrive maintenant", 12.0),
        ):
            with self.subTest(prevu=prevu):
                self.entendu[3] = entendu
                self.assertEqual(
                    [
                        (a["prevu"], a["entendu"], a["instant_film_s"], a["repere"])
                        for a in self.alertes()
                    ],
                    [(prevu, "", instant, "estimé")],
                )

    def test_no_alert_differs_from_no_measure(self):
        self.assertEqual(self.alertes(), [])
        rapport = self.recetter()
        self.assertEqual(self.parole(rapport)["statut"], "PASS")
        with mock.patch.object(
            self, "ecouter", side_effect=ValueError("moteur_injoignable")
        ):
            self.assertIsNone(self.alertes())
        self.assertIsNone(self.alertes(moteur=None))
        self.video.unlink()
        self.assertIsNone(self.alertes())
        self.assertEqual(self.parole(self.recetter())["statut"], "UNVERIFIED")

    def test_identifier_survives_another_run(self):
        # Deux scènes du même nom : le rang de la phrase les distingue.
        self.fiche["scenes"][1]["scene_id"] = "arrivee"
        self.fiche["scenes"][1]["narration"]["text"] = "Marie arrive maintenant."
        self.entendu[3] = self.entendu[2] = dit("Sylvie arrive maintenant")
        premieres = self.alertes()
        self.assertEqual(
            [a["id"] for a in premieres], ["phrase-2-mot-1", "phrase-3-mot-1"]
        )
        self.assertEqual(self.alertes(), premieres)
        # Une alerte de plus, plus tôt dans le film : les autres gardent leur identifiant.
        self.entendu[1] = dit("Paul ouvre la fenêtre")
        self.assertEqual(self.alertes()[1:], premieres)

    def test_only_what_is_to_be_heard_is_kept(self):
        # Un seul modèle doute : l'écart « isole » n'est pas demandé à l'écoute, comme avant.
        self.entendu[3, "full"] = dit("Sylvie arrive maintenant")
        self.assertEqual(self.alertes(), [])

    def test_alerts_at_both_ends_and_at_the_same_instant(self):
        self.fiche["scenes"][2] = phrase("fin", 13, 3, "Marie arrive maintenant.")
        self.entendu[1] = dit("Jean ouvre la porte")
        self.entendu[3] = dit("Sylvie arrive demain", 2.9, 2.9, 2.9)
        self.assertEqual(
            [(a["id"], a["instant_film_s"]) for a in self.alertes()],
            [
                ("phrase-1-mot-1", 0.0),
                ("phrase-3-mot-1", 15.9),
                ("phrase-3-mot-3", 15.9),
            ],
        )

    def test_instant_outside_the_extract_gives_no_place(self):
        # L'extrait dure 2,885 s : 2,8851 est arrondi à 2,89 par le contrôleur, et reste dedans.
        # En nombres à virgule, 2,885 + 0,005 est plus petit que 2,89.
        self.fiche["scenes"][2]["narration"]["duration_s"] = 2.885
        for instant, attendu in (
            (0, 12.0),
            (2.8851, 14.89),
            (-0.01, None),
            (2.9, None),
            # Le moteur se trompe de très loin : l'alerte reste, et le rapport se relit.
            (1_000_000, None),
            (1e300, None),
        ):
            with self.subTest(instant=instant):
                self.entendu[3] = dit("Sylvie arrive maintenant", instant, 3, 3)
                (alerte,) = self.alertes()
                self.assertEqual(alerte["instant_film_s"], attendu)
                self.assertEqual(alerte["statut"], "UNVERIFIED")
                hors = "impossible : instant annoncé hors de l'extrait"
                self.assertEqual(alerte["repere"], "mesuré" if attendu else hors)

    def test_sentence_outside_any_film_gives_no_place(self):
        # Rien n'est entendu : le repère serait le début prévu, qui n'est l'instant d'aucun film.
        self.entendu[3] = []
        raison = "impossible : la fiche place ce passage hors de tout film"
        for debut, repere in (
            (999_999, "estimé"),
            # Arrondi au millième, il atteint le million.
            (999_999.9996, raison),
            (1_000_000, raison),
        ):
            with self.subTest(debut=debut):
                self.fiche["scenes"][2]["narration"]["start_s"] = debut
                (alerte,) = self.alertes()
                self.assertEqual(alerte["repere"], repere)
                self.assertEqual(alerte["instant_film_s"] is None, repere == raison)

    def test_gap_in_the_sound_does_not_move_the_place(self):
        # Le mot s'entend à 13,25 s du film. Le moteur le date à sa place dans l'extrait reçu.
        self.entendu[3] = lambda audio: dit(
            "Sylvie arrive maintenant", *[place_dans(audio, self.heure_du_mot)] * 3
        )
        for nom, filtre in (
            ("trou", "noise=drop='between(pts*tb,12.3,12.9)'"),
            ("trois trous", TROIS_TROUS),
            ("trou de 0,085 s", "noise=drop='between(pts*tb,12.3,12.38)'"),
            ("une trame perdue", "noise=drop='between(pts*tb,12.3,12.32)'"),
        ):
            with self.subTest(nom):
                self.heure_du_mot = 13.25
                ffmpeg("-i", self.source, "-c", "copy", "-bsf:a", filtre, self.video)
                (alerte,) = self.alertes()
                self.assertAlmostEqual(alerte["instant_film_s"], 13.25, delta=CALAGE)
        # La piste son commence en retard : le mot est plus près de son début.
        for retard in (0.09, 12.5):
            with self.subTest(retard=retard):
                self.heure_du_mot = 13.25 - retard
                ffmpeg("-i", self.source, "-itsoffset", retard, "-i", self.source, "-map", "0:v",
                       "-map", "1:a", "-c", "copy", "-t", DUREE, self.video)  # fmt: skip
                (alerte,) = self.alertes()
                self.assertAlmostEqual(alerte["instant_film_s"], 13.25, delta=CALAGE)

    def test_every_intact_sound_stays_at_its_place(self):
        # Vingt millisecondes de son intact se retrouvent à l'échantillon près dans le film sain.
        sain, extrait = self.film.parent / "sain.wav", self.film.parent / "extrait.wav"
        ffmpeg("-i", self.source, "-vn", "-ac", "1", sain)
        with wave.open(str(sain)) as son:
            reference = son.readframes(son.getnframes())
        for nom, filtre in (
            ("trois trous", TROIS_TROUS),
            ("trois trames sur vingt", "noise=drop='between(mod(n,20),0,2)'"),
            ("une trame sur dix", "noise=drop='not(mod(n,10))'"),
            ("une trame sur cinq, au hasard", "noise=drop='lt(random(1),0.2)'"),
        ):
            ffmpeg("-i", self.source, "-c", "copy", "-bsf:a", filtre, self.video)
            for debut, duree in ((12, 3), (8.25, 7.75)):
                extrait.unlink(missing_ok=True)
                recette.extrait_son(self.video, debut, duree, extrait, "-ac", "1")
                with wave.open(str(extrait)) as son:
                    entendu = son.readframes(son.getnframes())
                decalages = []
                for place in range(0, len(entendu) - 1920, 960):
                    bloc = entendu[place : place + 1920]
                    trouve = reference.find(bloc) if any(bloc) else -1
                    if trouve >= 0:
                        decalages.append(trouve // 2 - place // 2 - debut * 48000)
                with self.subTest(nom, debut=debut):
                    self.assertGreater(len(decalages), 50)
                    self.assertEqual(set(decalages), {0})

    def test_other_shapes_of_mp4_keep_the_place(self):
        for nom, options in (
            ("fragmenté", ["-c", "copy", "-movflags", "frag_keyframe+empty_moov"]),
            ("coupé par copie", ["-c", "copy", "-ss", "1.3"]),
            ("une seule image clé", ["-c:a", "copy", "-g", "9999", "-bf", "3"]),
            ("son mono à 44,1 kHz", ["-c:v", "copy", "-ar", "44100", "-ac", "1"]),
            ("son en 5.1", ["-c:v", "copy", "-af", "pan=5.1|FC=c0", "-c:a", "aac"]),
        ):
            with self.subTest(nom):
                ffmpeg("-i", self.source, *options, self.video)
                # Le film lu en entier, sans recherche, dit ce qui s'entend à 13,25 s.
                entier = self.film.parent / "entier.wav"
                ffmpeg("-i", self.video, "-vn", "-ac", "1", entier)
                heure = heure_du_film(entier, 13.25)
                self.entendu[3] = lambda audio, heure=heure: dit(
                    "Sylvie arrive maintenant", *[place_dans(audio, heure)] * 3
                )
                (alerte,) = self.alertes()
                self.assertAlmostEqual(alerte["instant_film_s"], 13.25, delta=TOLERANCE)

    def test_film_whose_sound_or_start_is_ambiguous_gives_no_place(self):
        def deux_pistes():
            ffmpeg("-i", self.source, "-i", self.source, "-map", "0:v", "-map", "0:a",
                   "-map", "1:a", "-c", "copy", self.video)  # fmt: skip

        def depart_decale():
            ffmpeg("-itsoffset", "0.5", "-i", self.source, "-c", "copy", self.video)

        def liste_de_lecture():
            # L'empreinte de ce fichier ne dit rien du son qu'il fait lire ailleurs.
            (self.film / "autre.mp4").write_bytes(self.source.read_bytes())
            self.video.write_text("ffconcat version 1.0\nfile autre.mp4\n")

        self.entendu[3] = dit("Sylvie arrive maintenant", 1.25, 1.75, 2.25)
        for preparer, raison in (
            (deux_pistes, "impossible : le film a 2 pistes son"),
            (depart_decale, "impossible : le film ne commence pas à zéro"),
            (liste_de_lecture, "impossible : le fichier n'est pas un MP4"),
        ):
            with self.subTest(raison):
                preparer()
                (alerte,) = self.alertes()
                self.assertEqual(alerte["repere"], raison)
                self.assertIsNone(alerte["instant_film_s"])
                # L'écart lui-même n'est pas perdu.
                self.assertEqual(
                    (alerte["statut"], alerte["prevu"], alerte["entendu"]),
                    ("UNVERIFIED", "marie", "sylvie"),
                )

    def test_start_within_one_picture_is_accepted(self):
        ffmpeg("-itsoffset", "0.04", "-i", self.source, "-c", "copy", self.video)
        depart = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=start_time",
             "-of", "csv=p=0", str(self.video)]
        )  # fmt: skip
        self.assertGreater(float(depart), 0)
        self.assertLess(float(depart), 1 / 30)
        self.entendu[3] = dit("Sylvie arrive maintenant", 1.25, 1.75, 2.25)
        self.assertEqual(
            [(a["instant_film_s"], a["repere"]) for a in self.alertes()],
            [(13.25, "mesuré")],
        )

    def test_film_changed_while_it_is_heard_is_not_dated(self):
        def remplacer(_audio):
            self.video.write_bytes(self.source.read_bytes() + b"\0" * 8)
            return dit("Sylvie arrive maintenant")

        self.entendu[3] = remplacer
        rapport = self.recetter()
        self.assertEqual(self.parole(rapport)["statut"], "UNVERIFIED")
        self.assertIn("film modifié", self.parole(rapport)["detail"])
        self.assertIsNone(rapport.get("alertes_parole"))

    def test_film_changed_before_it_is_heard_is_not_dated(self):
        # Le rapport porterait une empreinte, et les alertes viendraient d'un autre fichier.
        def remplacer(*_):
            self.video.write_bytes(self.source.read_bytes() + b"\0" * 8)
            return [], []

        self.entendu[3] = dit("Sylvie arrive maintenant")
        with mock.patch.object(recette, "metadonnees", remplacer):
            rapport = self.recetter()
        self.assertIn("film modifié", self.parole(rapport)["detail"])
        self.assertIsNone(rapport["alertes_parole"])

    def test_infinite_instant_does_not_lose_the_report(self):
        self.entendu[3] = dit("Sylvie arrive maintenant", float("inf"))
        rapport = self.recetter()
        self.assertEqual(self.parole(rapport)["statut"], "UNVERIFIED")
        self.assertIn("mesure impossible", self.parole(rapport)["detail"])
        self.assertIsNone(rapport["alertes_parole"])

    def test_instant_that_is_no_number_is_not_a_place(self):
        # JSON distingue « true » de 1 ; Python les confond.
        self.entendu[3] = dit("Sylvie arrive maintenant", True, 1.5, 2)
        rapport = self.recetter()
        self.assertEqual(self.parole(rapport)["statut"], "UNVERIFIED")
        self.assertIn("instant_illisible", self.parole(rapport)["detail"])
        self.assertIsNone(rapport["alertes_parole"])

    def test_start_that_is_no_number_gives_no_place(self):
        self.entendu[3] = dit("Sylvie arrive maintenant")
        lire = subprocess.check_output
        for depart in ("NaN", "inf", "-inf"):

            def sonder(commande, depart=depart, **options):
                lu = lire(commande, **options)
                if "format=format_name,start_time:stream=codec_type" in commande:
                    lu = json.loads(lu)
                    lu["format"]["start_time"] = depart
                    lu = json.dumps(lu)
                return lu

            with (
                self.subTest(depart=depart),
                mock.patch.object(recette.subprocess, "check_output", sonder),
            ):
                (alerte,) = self.alertes()
                self.assertIsNone(alerte["instant_film_s"])
                self.assertEqual(
                    alerte["repere"], "impossible : le film ne commence pas à zéro"
                )

    def test_result_of_the_listening_follows_the_sentences(self):
        # La troisième phrase porte un écart : sans elle, le film semblait sans alerte.
        self.entendu[3] = dit("Sylvie arrive maintenant")
        controler = recette.controler_narration.controler
        for nom, changer in (
            ("phrase retirée", lambda clips: clips[:2]),
            ("phrases permutées", lambda clips: clips[::-1]),
            ("phrase remplacée par une autre", lambda clips: [*clips[:2], clips[1]]),
        ):

            def alterer(options, changer=changer):
                rapport = controler(options)
                return {**rapport, "clips": changer(rapport["clips"])}

            with (
                self.subTest(nom),
                mock.patch.object(recette.controler_narration, "controler", alterer),
            ):
                rapport = self.recetter()
                self.assertEqual(self.parole(rapport)["statut"], "UNVERIFIED")
                self.assertIn("mesure impossible", self.parole(rapport)["detail"])
                self.assertIsNone(rapport["alertes_parole"])

    def test_one_unmeasured_sentence_leaves_the_whole_film_unmeasured(self):
        # Limite écrite : les autres alertes ne sont pas gardées, et la raison est dite.
        self.entendu[3] = [{"text": "Sylvie", "start": None}]
        rapport = self.recetter()
        self.assertEqual(self.parole(rapport)["statut"], "UNVERIFIED")
        self.assertIsNone(rapport["alertes_parole"])
        ffmpeg("-i", self.source, "-an", "-c", "copy", self.video)
        rapport = self.recetter()
        raison = "mesure impossible : extrait illisible : accueil"
        self.assertEqual(self.parole(rapport)["detail"], raison)
        self.assertIsNone(rapport["alertes_parole"])

    def test_unreadable_shape_of_the_file_keeps_the_alert(self):
        self.entendu[3] = dit("Sylvie arrive maintenant")
        lire = subprocess.check_output
        illisible = "la forme du fichier est illisible"

        def forme(**change):
            format_lu = {"format_name": "mov,mp4,m4a", "start_time": "0.0", **change}
            return json.dumps(
                {"format": format_lu, "streams": [{"codec_type": "audio"}]}
            )

        for reponse, raison in (
            ("", illisible),
            ("[]", illisible),
            ('{"streams": []}', illisible),
            (None, illisible),
            (forme(format_name="nonmp4"), "le fichier n'est pas un MP4"),
            (forme(format_name=3), illisible),
            (forme(start_time=False), illisible),
        ):

            def sonder(commande, reponse=reponse, **options):
                if "format=format_name,start_time:stream=codec_type" not in commande:
                    return lire(commande, **options)
                if reponse is None:
                    raise subprocess.CalledProcessError(1, commande)
                return reponse

            with (
                self.subTest(reponse=reponse),
                mock.patch.object(recette.subprocess, "check_output", sonder),
            ):
                self.assertEqual(
                    [alerte["repere"] for alerte in self.alertes() or ()],
                    [f"impossible : {raison}"],
                )
                self.assertNotIn(str(self.film), self.rapport.read_text("utf-8"))

    def test_text_that_cannot_be_written_does_not_lose_the_report(self):
        # La moitié d'un caractère : JSON l'accepte, UTF-8 non.
        self.fiche["scenes"][0]["scene_id"] = "accueil \ud800"
        self.fiche["film"]["id"] = "essai \ud800"
        rapport = self.recetter()
        self.assertEqual(rapport["film"], "essai \ud800")
        self.assertEqual(self.parole(rapport)["statut"], "UNVERIFIED")
        self.assertIsNone(rapport["alertes_parole"])

    def test_two_gaps_of_one_sentence_never_share_an_identifier(self):
        # Le rang de la phrase et celui du mot font l'identifiant : deux écarts d'une même phrase
        # ne doivent jamais commencer au même mot, quoi qu'entendent les deux modèles.
        prevus = ["la", "porte", "rouge", "ferme"]
        ecoutes = [
            [(mot, 0.0) for mot in mots]
            for longueur in range(5)
            for mots in itertools.product(
                ("la", "porte", "ferme", "jean"), repeat=longueur
            )
        ]
        comparees = [
            recette.controler_narration.comparer(prevus, ecoute)
            for ecoute in ecoutes[::3]
        ]
        for full, nano in itertools.product(comparees, repeat=2):
            ecarts = recette.controler_narration.classer([full, nano])
            if len(ecarts) != len({ecart["position"] for ecart in ecarts}):
                self.fail(f"{full} {nano}")
            # La réécoute refuse un écart dont les deux textes sont les mêmes : il n'y en a pas.
            if any(ecart["prevu"] == ecart["entendu"] for ecart in ecarts):
                self.fail(f"{full} {nano}")

    def test_unusual_file_name_is_heard_in_the_right_place(self):
        self.video = self.film / "film %d {é} 03.mp4"
        self.video.write_bytes(self.source.read_bytes())
        (self.film / "film.mp4").unlink()
        self.fiche["film"]["output_ref"] = self.video.name
        self.entendu[3] = lambda audio: dit(
            "Sylvie arrive maintenant", *[place_dans(audio, 13.25)] * 3
        )
        (alerte,) = self.alertes()
        self.assertAlmostEqual(alerte["instant_film_s"], 13.25, delta=TOLERANCE)
        self.assertEqual(alerte["film_sha256"], self.empreinte())


class Reecoute(FilmDEssai):
    """La commande réelle, avec un faux `afplay` qui garde le passage reçu au lieu de le jouer."""

    def setUp(self):
        super().setUp()
        lecteur = self.film.parent / "lecteur"
        lecteur.mkdir()
        self.joue = lecteur / "joue.wav"
        self.code = lecteur / "code"
        self.code.write_text("0")
        faux = lecteur / "afplay"
        faux.write_text(
            '#!/bin/sh\n/bin/cp "$1" "${0%/*}/joue.wav"\nexit $(/bin/cat "${0%/*}/code")\n'
        )
        faux.chmod(0o755)
        # Le vrai lecteur, dans /usr/bin, est hors d'atteinte : aucun test ne peut faire de bruit.
        chemins = f"{lecteur}:{Path(shutil.which('ffmpeg')).parent}"
        self.enterContext(mock.patch.dict(os.environ, {"PATH": chemins}))
        self.assertEqual(shutil.which("afplay"), str(faux))
        # Trois écarts : au début du film, à 6 s et à 13,25 s.
        self.entendu[1] = dit("Jean ouvre la porte", 0.5, 1.0, 1.5, 2.0)
        self.entendu[2] = dit("La fenêtre reste ouverte", 0.5, 1.0, 1.5, 2.0)
        self.entendu[3] = dit("Sylvie arrive maintenant", 1.25, 1.75, 2.25)

    def lancer(self, *arguments):
        """Rend le code de sortie et le texte affiché ; le passage précédent est oublié."""
        self.joue.unlink(missing_ok=True)
        commande = ["reecouter.py", str(self.film), str(self.rapport), *arguments]
        sortie = io.StringIO()
        with (
            mock.patch.object(sys, "argv", commande),
            contextlib.redirect_stdout(sortie),
        ):
            try:
                return reecouter.main(), sortie.getvalue()
            except BaseException as erreur:  # noqa: BLE001
                self.fail(f"la commande s'est arrêtée sans le dire : {erreur!r}")

    def carnet(self, empreinte=None):
        return self.film / f"reecoute-{(empreinte or self.empreinte())[:16]}.json"

    def decisions(self):
        return [
            (s["alerte"]["id"], s["decision"])
            for s in json.loads(self.carnet().read_text("utf-8"))["alertes"]
        ]

    def ecrire(self, rapport, alertes):
        """Récrit le rapport avec ces alertes et le contrôle « parole » qui va avec."""
        detail = " ; ".join(
            f"{a['scene']} : prévu « {a['prevu']} », entendu « {a['entendu']} »"
            for a in alertes
        )
        parole = {"controle": "parole", "statut": "UNVERIFIED", "detail": detail}
        autres = [c for c in rapport["controles"] if c["controle"] != "parole"]
        self.rapport.write_text(
            json.dumps(
                {**rapport, "alertes_parole": alertes, "controles": [*autres, parole]}
            )
        )

    def entendre(self, place):
        """Instant du film entendu à cette place du passage joué."""
        self.assertTrue(self.joue.exists(), "aucun passage joué")
        lue = heure_du_film(self.joue, place)
        self.assertIsNotNone(lue, f"silence à {place} s du passage")
        return lue

    def refuse(self, code, extrait, *arguments):
        """La commande s'arrête avec ce code et cette raison, sans rien jouer."""
        rendu, texte = self.lancer(*arguments)
        self.assertEqual(rendu, code, texte)
        self.assertIn(extrait, texte)
        self.assertFalse(self.joue.exists(), "un passage a été joué")

    def test_list_is_plain_text_one_line_per_alert(self):
        self.recetter()
        attendu = """Alertes : 3. Avec une décision : 0. La revue reprend à l'alerte 1.
Alerte 1. Scène accueil, à 0,50 s du film. Niveau confirme. Prévu : paul. Entendu : jean. Décision : aucune.
Alerte 2. Scène porte, à 6,00 s du film. Niveau confirme. Prévu : porte. Entendu : fenetre. Décision : aucune.
Alerte 3. Scène arrivee, à 13,25 s du film. Niveau confirme. Prévu : marie. Entendu : sylvie. Décision : aucune.
"""
        self.assertEqual(self.lancer(), (0, attendu))
        self.assertEqual(self.lancer("liste"), (0, attendu))
        # Lire la liste n'écrit rien.
        self.assertFalse(self.carnet().exists())

    def test_asked_alert_is_played_with_its_context(self):
        self.recetter()
        code, texte = self.lancer("ecouter", "3")
        self.assertEqual(code, 0, texte)
        self.assertIn("Passage joué : de 8,25 s à 16,00 s.", texte)
        # Cinq secondes avant le repère, puis la fin du film, plus proche que cinq secondes.
        self.assertAlmostEqual(self.entendre(5), 13.25, delta=TOLERANCE)
        self.assertAlmostEqual(self.entendre(0.1), 8.35, delta=TOLERANCE)
        self.assertAlmostEqual(recette.longueur(self.joue), 7.75, delta=TOLERANCE)
        with wave.open(str(self.joue)) as son:
            self.assertEqual(son.getnchannels(), 2, "le son du film n'est plus entier")

    def test_context_is_bounded_by_the_film(self):
        self.recetter()
        for numero, contexte, debut, fin in (
            ("1", "5", 0, 5.5),
            ("2", "1", 5, 7),
            ("2", "2,5", 3.5, 8.5),
            ("2", "60", 0, 16),
        ):
            with self.subTest(numero=numero, contexte=contexte):
                code, texte = self.lancer("ecouter", numero, "--contexte", contexte)
                self.assertEqual(code, 0, texte)
                self.assertAlmostEqual(self.entendre(0.1), debut + 0.1, delta=TOLERANCE)
                self.assertAlmostEqual(
                    recette.longueur(self.joue), fin - debut, delta=TOLERANCE
                )

    def test_alerts_at_both_ends_of_the_film_are_played(self):
        self.fiche["scenes"][2] = phrase("fin", 13, 3, "Marie arrive maintenant.")
        self.entendu = {
            1: dit("Jean ouvre la porte"),
            3: dit("Marie arrive demain", 2, 2.5, 2.9),
        }
        self.recetter()
        for numero, debut, fin in (("1", 0, 1), ("2", 14.9, 16)):
            with self.subTest(numero=numero):
                code, texte = self.lancer("ecouter", numero, "--contexte", "1")
                self.assertEqual(code, 0, texte)
                self.assertAlmostEqual(self.entendre(0.1), debut + 0.1, delta=TOLERANCE)
                self.assertAlmostEqual(
                    recette.longueur(self.joue), fin - debut, delta=TOLERANCE
                )

    def test_unusable_context_or_number_is_refused(self):
        self.recetter()
        for contexte in (
            "0",
            "0,999",
            "-5",
            "nan",
            "inf",
            "1e3",
            "cinq",
            "",
            "1000000",
        ):
            with self.subTest(contexte=contexte):
                self.refuse(
                    1, "contexte refusé", "ecouter", "1", f"--contexte={contexte}"
                )
        for numero in ("0", "4"):
            with self.subTest(numero=numero):
                self.refuse(1, "numéro d'alerte inconnu", "ecouter", numero)
                self.refuse(1, "numéro d'alerte inconnu", "decider", numero, "revoir")
        self.assertFalse(self.carnet().exists())

    def test_gap_or_late_sound_still_plays_the_right_passage(self):
        def troue():
            ffmpeg("-i", self.source, "-c", "copy", "-bsf:a",
                   "noise=drop='between(pts*tb,9,9.6)'", self.video)  # fmt: skip

        def tardif():
            ffmpeg("-i", self.source, "-itsoffset", "10", "-i", self.source, "-map", "0:v",
                   "-map", "1:a", "-c", "copy", "-t", DUREE, self.video)  # fmt: skip

        for preparer, heure in ((troue, 13.25), (tardif, 3.25)):
            with self.subTest(preparer.__name__):
                preparer()
                self.recetter()
                self.assertEqual(self.lancer("ecouter", "3")[0], 0)
                self.assertAlmostEqual(self.entendre(5), heure, delta=TOLERANCE)

    def test_passage_is_the_same_whatever_the_context(self):
        ffmpeg("-i", self.source, "-c", "copy", "-bsf:a", TROIS_TROUS, self.video)
        self.entendu = {
            3: lambda audio: dit(
                "Sylvie arrive maintenant", *[place_dans(audio, 13.25)] * 3
            )
        }
        self.recetter()
        for contexte in (1, 2, 5):
            with self.subTest(contexte=contexte):
                code, texte = self.lancer("ecouter", "1", "--contexte", str(contexte))
                self.assertEqual(code, 0, texte)
                self.assertAlmostEqual(self.entendre(contexte), 13.25, delta=CALAGE)

    def test_repeated_alert_gives_each_of_its_places(self):
        debuts = [0.5 * n for n in range(6)]
        self.fiche["scenes"] = [
            phrase("marque", 8, 4, "opquast ici" + " opquast ici" * 5)
        ]
        self.entendu = {
            1: [
                mot
                for debut in debuts
                for mot in dit("upquest ici", debut, debut + 0.25)
            ]
        }
        self.recetter()
        texte = self.lancer()[1]
        for rang, debut in enumerate(debuts, 1):
            with self.subTest(rang=rang):
                self.assertIn(f"Occurrence {rang} sur 6.", texte)
                self.assertEqual(
                    self.lancer("ecouter", str(rang), "--contexte", "1")[0], 0
                )
                self.assertAlmostEqual(self.entendre(1), 8 + debut, delta=TOLERANCE)

    def test_added_words_are_not_occurrences_of_each_other(self):
        self.entendu = {
            1: dit("Paul ouvre vite la porte"),
            2: dit("La porte reste encore ouverte"),
        }
        self.recetter()
        texte = self.lancer()[1]
        self.assertIn("Prévu : rien. Entendu : vite. Décision", texte)
        self.assertIn("Prévu : rien. Entendu : encore. Décision", texte)

    def test_alerts_at_the_same_instant_keep_their_own_decisions(self):
        self.entendu = {3: dit("Sylvie arrive demain", 1, 1, 1)}
        self.recetter()
        self.lancer("ecouter", "1")
        self.lancer("decider", "1", "accepter")
        self.lancer("decider", "2", "corriger")
        self.assertEqual(
            self.decisions(),
            [
                ("phrase-3-mot-1", "accepter cet écart"),
                ("phrase-3-mot-3", "demander une correction"),
            ],
        )

    def test_decisions_are_kept_and_never_approve_the_film(self):
        self.recetter()
        avant = self.rapport.read_bytes()
        fiche = (self.film / "provenance-manifest.json").read_bytes()
        # L'écoute manque : l'alerte ne peut pas être acceptée.
        self.refuse(1, "écouter l'alerte 1 en entier", "decider", "1", "accepter")
        self.assertFalse(self.carnet().exists())
        self.assertEqual(self.lancer("ecouter", "1")[0], 0)
        code, texte = self.lancer("decider", "1", "accepter")
        self.assertEqual(code, 0, texte)
        self.assertIn("Cette décision n'approuve pas le film.", texte)
        # La réponse redit d'abord quelle alerte vient d'être décidée.
        self.assertRegex(texte, r"^Alerte 1\. .*Décision : accepter cet écart\.\n")
        self.lancer("decider", "2", "corriger")
        code, texte = self.lancer("decider", "3", "revoir")
        self.assertIn("Avec une décision : 3. À revoir : 3.", texte)
        self.assertEqual(
            [decision for _, decision in self.decisions()],
            ["accepter cet écart", "demander une correction", "à revoir"],
        )
        texte = self.lancer()[1]
        for decision in ("accepter cet écart", "demander une correction", "à revoir"):
            self.assertIn(f"Décision : {decision}.", texte)
        self.assertEqual(self.rapport.read_bytes(), avant)
        self.assertEqual((self.film / "provenance-manifest.json").read_bytes(), fiche)
        self.assertEqual(
            {p.name for p in self.film.iterdir()},
            {"film.mp4", "provenance-manifest.json", self.carnet().name},
        )

    def test_review_resumes_where_it_stopped(self):
        self.recetter()
        pendant = []

        def interrompre(_extrait):
            # La place est déjà sur le disque : même un arrêt brutal la garde.
            pendant.append(json.loads(self.carnet().read_text("utf-8"))["position"])
            raise KeyboardInterrupt

        with mock.patch.object(reecouter, "jouer", interrompre):
            self.refuse(2, "UNVERIFIED : commande interrompue", "ecouter", "2")
        self.assertIn("La revue reprend à l'alerte 2.", self.lancer()[1])
        self.assertEqual(pendant, ["phrase-2-mot-2"])
        # Une écoute interrompue ne suffit pas pour accepter.
        self.refuse(1, "écouter l'alerte 2 en entier", "decider", "2", "accepter")
        for reprise, heure in (("2", 6), ("3", 13.25), ("1", 0.5)):
            code, texte = self.lancer("ecouter", "--contexte", "1")
            self.assertEqual(code, 0, texte)
            self.assertTrue(texte.startswith(f"Alerte {reprise}."), texte)
            self.assertAlmostEqual(self.entendre(min(1, heure)), heure, delta=TOLERANCE)
            self.lancer("decider", reprise, "accepter")
        self.refuse(0, "Avec une décision : 3. À revoir : aucune.", "ecouter")

    def test_player_that_fails_is_not_a_listening(self):
        self.recetter()
        self.code.write_text("1")
        code, texte = self.lancer("ecouter", "1")
        self.assertEqual(code, 2)
        self.assertIn("UNVERIFIED : la lecture n'est pas allée au bout", texte)
        self.refuse(1, "écouter l'alerte 1 en entier", "decider", "1", "accepter")
        (self.joue.parent / "afplay").unlink()
        self.refuse(1, "afplay absent ou inaccessible", "ecouter", "1")

    def test_replaced_film_does_not_inherit_decisions(self):
        self.recetter()
        self.lancer("ecouter", "1")
        self.lancer("decider", "1", "accepter")
        ancien, ancienne = self.carnet(), self.carnet().read_bytes()
        ancien_film, ancien_rapport = self.video.read_bytes(), self.rapport.read_bytes()
        # Même image, même son, un octet de plus : c'est un autre fichier.
        self.video.write_bytes(ancien_film + b"\0" * 8)
        for arguments in ((), ("ecouter", "1"), ("decider", "1", "accepter")):
            with self.subTest(arguments=arguments):
                self.refuse(1, "un autre fichier que le film présent", *arguments)
        self.assertEqual(ancien.read_bytes(), ancienne)
        self.recetter()
        code, texte = self.lancer()
        self.assertEqual(code, 0, texte)
        # Un carnet recopié à la main sous un autre nom n'est pas celui d'un autre film.
        shutil.copy(ancien, self.film / "reecoute-copie.json")
        ecartees = "Carnets d'un autre fichier de film, non repris : 1."
        self.assertIn(ecartees, texte)
        self.assertIn("Avec une décision : 0. La revue reprend à l'alerte 1.", texte)
        # Redit à chaque geste jusqu'à la première décision, puis seulement dans la liste.
        self.assertIn(ecartees, self.lancer("ecouter", "1")[1])
        self.assertIn(ecartees, self.lancer("decider", "2", "revoir")[1])
        self.assertNotIn(ecartees, self.lancer("decider", "3", "revoir")[1])
        self.assertIn(ecartees, self.lancer("liste")[1])
        # Sans alerte, ou quand il ne reste rien à jouer, la mise de côté est dite aussi.
        entendu, self.entendu = self.entendu, {}
        self.recetter()
        self.assertIn(ecartees, self.lancer("ecouter")[1])
        self.entendu = entendu
        # Le premier film revient : ses décisions aussi, sans mélange.
        self.video.write_bytes(ancien_film)
        self.rapport.write_bytes(ancien_rapport)
        self.assertEqual(self.decisions(), [("phrase-1-mot-1", "accepter cet écart")])
        self.assertIn("Avec une décision : 1.", self.lancer()[1])

    def test_notebook_of_another_film_is_refused_under_this_name(self):
        self.recetter()
        self.lancer("decider", "1", "revoir")
        ancien = self.carnet()
        self.video.write_bytes(self.video.read_bytes() + b"\0" * 8)
        self.recetter()
        shutil.copy(ancien, self.carnet())
        for arguments in ((), ("ecouter", "1"), ("decider", "1", "revoir")):
            self.refuse(1, "porte les décisions d'un autre fichier de film", *arguments)
        # Empreinte récrite à la main : les alertes, elles, portent encore l'ancienne.
        etat = json.loads(ancien.read_text("utf-8"))
        etat["film_sha256"] = self.empreinte()
        self.carnet().write_text(json.dumps(etat))
        self.refuse(1, f"Refus : {self.carnet().name} est abîmé")

    def test_damaged_notebook_is_refused_and_left_alone(self):
        self.recetter()
        self.lancer("decider", "1", "corriger")
        sain = self.carnet().read_text("utf-8")
        etat = json.loads(sain)
        abimes = [
            "", "[]", "[" * 100_000, "null", "{}", sain[: len(sain) // 2], sain[:-4],
            json.dumps({**etat, "alertes": {}}),
            json.dumps({**etat, "film_sha256": "inconnue"}),
            json.dumps({**etat, "film_sha256": None}),
        ]  # fmt: skip
        for abime in abimes:
            for arguments in ((), ("ecouter", "1"), ("decider", "1", "revoir")):
                with self.subTest(abime=abime[:40], arguments=arguments):
                    self.carnet().write_text(abime, "utf-8")
                    self.refuse(1, f"Refus : {self.carnet().name} est", *arguments)
                    self.refuse(
                        1, "Le renommer pour repartir d'un carnet neuf.", *arguments
                    )
                    self.assertEqual(self.carnet().read_text("utf-8"), abime)

    def test_one_damaged_entry_refuses_the_whole_notebook(self):
        # L'instant de l'alerte 1 vaut 1 : « true » lui est égal pour Python, pas pour le rapport.
        self.entendu[1] = dit("Jean ouvre la porte", 1, 1.25, 1.5, 2)
        self.recetter()
        self.lancer("ecouter", "1")
        self.lancer("decider", "1", "accepter")
        self.lancer("decider", "2", "corriger")
        etat = json.loads(self.carnet().read_text("utf-8"))
        bonne, autre = etat["alertes"]
        alerte = bonne["alerte"]
        sans_lieu = {
            **alerte,
            "instant_film_s": None,
            "repere": "impossible : le film a 2 pistes son",
        }
        for abimee in (
            "x",
            None,
            {k: v for k, v in bonne.items() if k != "ecoutee"},
            {k: v for k, v in bonne.items() if k != "alerte"},
            {**bonne, "note": "x"},
            {**bonne, "ecoutee": 1},
            # Un accord sans écoute, une écoute sans passage.
            {**bonne, "ecoutee": False},
            {**bonne, "alerte": sans_lieu},
            {**bonne, "decision": "oui"},
            {**bonne, "alerte": "x"},
            {**bonne, "alerte": {**alerte, "prevu": 3}},
            {**bonne, "alerte": {**alerte, "instant_extrait_s": True}},
            {**bonne, "alerte": {**alerte, "instant_film_s": True}},
            # La même alerte deux fois, avec une autre décision.
            {**autre, "decision": "à revoir"},
        ):
            with self.subTest(abimee=abimee):
                abime = json.dumps({**etat, "alertes": [abimee, autre]})
                self.carnet().write_text(abime)
                for arguments in (
                    (),
                    ("ecouter", "1"),
                    ("decider", "1", "accepter"),
                    ("decider", "3", "revoir"),
                ):
                    self.refuse(1, f"{self.carnet().name} est abîmé", *arguments)
                self.assertEqual(self.carnet().read_text("utf-8"), abime)

    def test_repeated_key_is_refused(self):
        # Python garde la dernière valeur et oublie l'autre sans rien dire.
        sans_mesure = json.dumps(self.recetter(moteur=None))
        sain = json.dumps(self.recetter())
        conforme = '"alertes_parole": [], "controles": [{"controle": "parole", "statut": "PASS", "detail": ""}]'
        for double in (
            f"{sans_mesure[:-1]}, {conforme}}}",
            sain.replace('"niveau": "', '"niveau": "nombre", "niveau": "', 1),
        ):
            with self.subTest(double=double[-60:]):
                self.rapport.write_text(double)
                for arguments in ((), ("ecouter", "1"), ("decider", "1", "revoir")):
                    self.refuse(1, "recette.json est tronqué, illisible ou répète une clé",
                                *arguments)  # fmt: skip
        self.rapport.write_text(sain)
        self.lancer("decider", "2", "revoir")
        carnet = self.carnet().read_text("utf-8")
        for cle, valeurs in (
            ('"ecoutee": false', '"ecoutee": false, "ecoutee": true'),
            ('"position": ', '"position": "phrase-1-mot-1", "position": '),
        ):
            with self.subTest(cle=cle):
                double = carnet.replace(cle, valeurs, 1)
                self.assertNotEqual(double, carnet)
                self.carnet().write_text(double)
                for arguments in ((), ("ecouter",), ("decider", "2", "accepter")):
                    self.refuse(1, f"{self.carnet().name} est tronqué, illisible ou répète",
                                *arguments)  # fmt: skip
                self.assertEqual(self.carnet().read_text("utf-8"), double)

    def test_damaged_place_is_said(self):
        self.recetter()
        self.lancer("decider", "1", "revoir")
        etat = json.loads(self.carnet().read_text("utf-8"))
        sans_place = {cle: valeur for cle, valeur in etat.items() if cle != "position"}
        for abime in (
            sans_place,
            *(
                {**etat, "position": position}
                # La commande pose toujours la place sur une alerte du carnet.
                for position in ("phrase-2-mot-2", None, 3, [], {"rang": 3}, True)
            ),
            {**etat, "note": "x"},
        ):
            with self.subTest(abime=abime):
                self.carnet().write_text(json.dumps(abime))
                for arguments in ((), ("ecouter",), ("decider", "2", "revoir")):
                    self.refuse(1, f"{self.carnet().name} est abîmé", *arguments)

    def test_place_on_an_alert_that_left_the_report_is_said(self):
        self.recetter()
        self.lancer("ecouter", "2")
        perdue = "Place gardée sur une alerte absente de ce rapport, non reprise : 1."
        self.assertNotIn(perdue, self.lancer()[1])
        # Même film, mais une nouvelle écoute ne relève plus cet écart.
        del self.entendu[2]
        self.recetter()
        texte = self.lancer()[1]
        self.assertIn(perdue, texte)
        self.assertIn("La revue reprend à l'alerte 1.", texte)

    def test_lost_place_is_said_even_when_the_review_goes_on(self):
        perdue = "Place gardée sur une alerte absente de ce rapport, non reprise : 1."
        faux = self.joue.parent / "afplay"
        for nom, arguments, attendu in (
            ("reprise", ("ecouter",), 0),
            ("décision", ("decider", "2", "revoir"), 0),
            ("lecture en échec", ("ecouter",), 2),
            ("lecteur absent", ("ecouter",), 1),
        ):
            with self.subTest(nom):
                self.code.write_text("0")
                self.entendu[3] = dit("Sylvie arrive maintenant", 1.25, 1.75, 2.25)
                self.carnet().unlink(missing_ok=True)
                self.recetter()
                self.lancer("decider", "1", "corriger")
                self.lancer("ecouter", "3")
                del self.entendu[3]
                self.recetter()
                self.code.write_text("1" if attendu == 2 else "0")
                if attendu == 1:
                    faux.unlink()
                code, texte = self.lancer(*arguments)
                self.assertEqual(code, attendu, texte)
                self.assertEqual(texte.count(perdue), 1, texte)
                # La place est maintenant sur l'alerte 2 : plus rien à annoncer.
                self.assertNotIn(perdue, self.lancer()[1])

    def test_one_damaged_alert_makes_the_report_unverified(self):
        rapport = self.recetter()
        premiere, bonne, derniere = rapport["alertes_parole"]
        abimees = ["x", None, 3, {**bonne, "note": 1}]
        abimees += [{k: v for k, v in bonne.items() if k != cle} for cle in bonne]
        for cle, valeurs in (
            # « 02 » désignerait la même phrase sous un autre identifiant.
            ("id", (3, "phrase-2", "phrase-2-mot-2 privé", "phrase-02-mot-2", "phrase-2-mot-02",
                    "phrase-2٢-mot-2", "phrase-2-mot-2٢")),
            ("statut", ("PASS",)),
            ("scene", ("  ", "", 3)),
            ("prevu", ("/ailleurs/privé", 3, " ", "fenetre", "la  porte")),
            # Aucun mot entendu, et pourtant un repère « mesuré ».
            ("entendu", ("/ailleurs/privé", 3, "")),
            ("niveau", ("isole", 3)),
            ("instant_extrait_s", ("1", True, None, float("nan"), float("inf"), -9, 6.01)),
            ("instant_film_s", ("6", True, -0.001, 1_000_000, float("nan"), None, 0.99)),
            ("repere", ("privé", "impossible : privé", 3, "estimé",
                        "impossible : le film ne commence pas à zéro")),
            ("film_sha256", ("0" * 64, None)),
        ):  # fmt: skip
            abimees += [{**bonne, cle: valeur} for valeur in valeurs]
        sans_lieu = {
            **bonne,
            "instant_film_s": None,
            "repere": "impossible : le film a 2 pistes son",
        }
        for instant in (float("nan"), float("inf"), float("-inf"), True, None):
            abimees.append({**sans_lieu, "instant_extrait_s": instant})
        abimees.append({**sans_lieu, "repere": 3})
        for abimee in abimees:
            with self.subTest(abimee=abimee):
                alertes = [premiere, abimee, derniere]
                self.rapport.write_text(
                    json.dumps({**rapport, "alertes_parole": alertes})
                )
                for arguments in ((), ("ecouter",), ("decider", "1", "revoir")):
                    self.refuse(
                        2,
                        "UNVERIFIED : alerte 2 illisible dans le rapport. Repasser la recette.",
                        *arguments,
                    )
                self.assertNotIn("privé", self.lancer()[1])
                self.assertFalse(self.carnet().exists())

    def test_report_that_contradicts_itself_is_unverified(self):
        rapport = self.recetter()
        premiere, deuxieme, troisieme = rapport["alertes_parole"]
        autres = [c for c in rapport["controles"] if c["controle"] != "parole"]
        parole = self.parole(rapport)
        muet = {"controle": "parole", "statut": "UNVERIFIED", "detail": "non demandée"}
        reussi = {"controle": "parole", "statut": "PASS", "detail": ""}
        panne = {**parole, "detail": "mesure impossible : écoute en panne"}
        entier = [premiere, deuxieme, troisieme]
        for nom, alertes, controles in (
            ("deux contrôles contraires", [], [muet, reussi]),
            ("deux contrôles contraires, à l'envers", [], [reussi, muet]),
            ("contrôle en double", entier, [parole, parole]),
            ("contrôle absent", entier, []),
            ("alerte retirée", [premiere, troisieme], [parole]),
            ("toutes les alertes retirées", [], [parole]),
            ("alertes sans mesure", entier, [panne]),
            ("alertes et contrôle réussi", entier, [reussi]),
            ("statut réussi, détail entier", entier, [{**parole, "statut": "PASS"}]),
            ("alerte en double", [premiere, premiere, *entier[1:]], [parole]),
        ):
            with self.subTest(nom):
                contenu = {
                    "alertes_parole": alertes,
                    "controles": [*autres, *controles],
                }
                self.rapport.write_text(json.dumps({**rapport, **contenu}))
                for arguments in ((), ("ecouter", "1"), ("decider", "1", "revoir")):
                    self.refuse(
                        2,
                        "ne disent pas la même chose. Repasser la recette.",
                        *arguments,
                    )
        # Le détail suit la liste, mais deux alertes ont le même identifiant.
        for double in (premiere, {**deuxieme, "id": premiere["id"]}):
            self.ecrire(rapport, [premiere, double, troisieme])
            for arguments in ((), ("ecouter", "2"), ("decider", "2", "revoir")):
                self.refuse(
                    2,
                    "deux alertes portent le même identifiant. Repasser la recette.",
                    *arguments,
                )
        self.assertFalse(self.carnet().exists())

    def test_alerts_of_one_sentence_share_its_scene_and_its_start(self):
        # Deux alertes dans la troisième phrase, à 0,03 et 1,5 s. Son début finit par un
        # demi-millième : elles le donnent à un millième près l'une de l'autre, et c'est sain.
        self.fiche["scenes"][2]["narration"]["start_s"] = 12.0005
        self.entendu[3] = dit("Sylvie arrive demain", 0.03, 1, 1.5)
        rapport = self.recetter()
        *debut, avant, apres = rapport["alertes_parole"]
        debuts = [
            round((a["instant_film_s"] - a["instant_extrait_s"]) * 1000)
            for a in (avant, apres)
        ]
        self.assertEqual(debuts, [12000, 12001])
        for nom, change in (
            ("autre place", {"instant_film_s": 4.5}),
            ("deux millièmes", {"instant_film_s": 13.502}),
            ("autre instant relatif", {"instant_extrait_s": 1.0}),
            ("autre scène", {"scene": "porte"}),
        ):
            with self.subTest(nom):
                self.ecrire(rapport, [*debut, avant, {**apres, **change}])
                for arguments in ((), ("ecouter", "4"), ("decider", "4", "revoir")):
                    self.refuse(
                        2,
                        "même phrase n'ont pas la même scène ou le même début."
                        " Repasser la recette.",
                        *arguments,
                    )
        self.assertFalse(self.carnet().exists())

    def test_every_reason_written_by_the_recipe_is_read_back(self):
        # Une raison nouvelle dans la recette doit être ajoutée ici et dans la lecture.
        rapport = self.recetter()
        alerte, *suite = rapport["alertes_parole"]
        source = Path(recette.__file__).read_text("utf-8")
        corps = source[source.index("def sans_repere") : source.index("def parole(")]
        ecrites = re.findall(r'(?:return|obstacle =) f?"(.+)"', corps)
        self.assertEqual(len(ecrites), 6)
        for raison in ecrites:
            repere = "impossible : " + raison.replace("{pistes}", "12")
            with self.subTest(repere=repere):
                lue = {**alerte, "instant_film_s": None, "repere": repere}
                self.ecrire(rapport, [lue, *suite])
                self.assertIn(f"repère {repere}.", self.lancer()[1])

    def test_strange_scene_name_is_shown_in_one_plain_line(self):
        rapport = self.recetter()
        nom = "étape\u00a01 \u001b[31m\n\ud800" + "x" * 300
        rapport["alertes_parole"][0]["scene"] = nom
        self.ecrire(rapport, rapport["alertes_parole"])
        self.assertEqual(self.lancer("decider", "1", "revoir")[0], 0)
        code, texte = self.lancer()
        self.assertEqual(code, 0, texte)
        self.assertIn("Scène étape 1  [31m  xxx", texte)
        self.assertNotIn("x" * 190, texte)
        self.assertEqual(len(texte.splitlines()), 4)
        # Le nom entier est gardé : la décision est retrouvée.
        self.assertIn("Avec une décision : 1.", texte)

    def test_alert_changed_by_another_run_is_to_be_decided_again(self):
        self.recetter()
        self.lancer("ecouter", "3")
        self.lancer("decider", "3", "accepter")
        # Même film, même recette rejouée : la décision tient.
        self.recetter()
        self.assertIn("Avec une décision : 1.", self.lancer()[1])
        self.lancer("ecouter", "1")
        self.entendu[1] = dit("Jean ouvre la porte", 0.75, 1.0, 1.5, 2.0)
        # Même film et mêmes mots, mais la fiche déplace la phrase : un autre passage a été écouté.
        self.fiche["scenes"][2]["narration"]["start_s"] = 11
        self.recetter()
        # L'alerte 1, écoutée sans décision avant de changer, n'est pas annoncée.
        changee = (
            "Décisions sur un écart absent de ce rapport ou changé, non reprises : 1."
        )
        texte = self.lancer()[1]
        self.assertIn("Avec une décision : 0.", texte)
        self.assertIn(changee, texte)
        self.refuse(1, "écouter l'alerte 3 en entier", "decider", "3", "accepter")
        self.assertIn(changee, self.lancer("decider", "3", "revoir")[1])
        # Le même écart entendu à un autre niveau compte aussi comme une autre alerte.
        self.entendu[3, "nano"] = dit("Jeanne arrive maintenant", 1.25, 1.75, 2.25)
        self.recetter()
        self.assertIn("Avec une décision : 0.", self.lancer()[1])

    def test_report_that_says_nothing_of_this_film_is_not_used(self):
        rapport = self.recetter()
        ancien = {k: v for k, v in rapport.items() if k != "alertes_parole"}
        autre = {**rapport, "film_sha256": "0" * 64}
        for contenu, code, raison in (
            (ancien, 2, "ce rapport ancien ne garde pas les repères"),
            (autre, 1, "un autre fichier"),
            # Le refus établi passe avant ce qui manque ou se lit mal.
            ({**autre, "alertes_parole": ["x"]}, 1, "un autre fichier"),
            ({**ancien, "film_sha256": "0" * 64}, 1, "un autre fichier"),
            ([], 1, "recette.json est tronqué, illisible"),
        ):
            with self.subTest(raison=raison):
                self.rapport.write_text(json.dumps(contenu))
                for arguments in ((), ("ecouter", "1"), ("decider", "1", "revoir")):
                    self.refuse(code, raison, *arguments)
        entier = json.dumps(rapport)
        self.rapport.write_text(entier[: len(entier) // 2])
        self.refuse(
            1,
            "recette.json est tronqué, illisible ou répète une clé. Rien n'est repris."
            " Repasser la recette.",
        )
        self.rapport.unlink()
        self.refuse(1, "recette.json absent")
        self.assertFalse(self.carnet().exists())

    def test_absent_measure_is_not_an_absence_of_alert(self):
        self.recetter(moteur=None)
        self.refuse(2, "UNVERIFIED : parole du film non mesurée : écoute non demandée")
        with mock.patch.object(
            self, "ecouter", side_effect=ValueError("moteur_injoignable")
        ):
            self.recetter()
        self.refuse(2, "moteur_injoignable", "ecouter")
        self.entendu = {}
        self.recetter()
        self.refuse(0, "Aucune alerte")
        self.refuse(0, "Aucune alerte", "ecouter")
        # Ni une valeur vide d'une autre forme, ni une liste vide que rien n'appuie.
        rapport = json.loads(self.rapport.read_text("utf-8"))
        for vide in ({}, "", 0, False):
            with self.subTest(vide=vide):
                self.rapport.write_text(json.dumps({**rapport, "alertes_parole": vide}))
                self.refuse(2, "UNVERIFIED : parole du film non mesurée")
        for change in (
            {"controles": []},
            {"controles": None},
            {"controles": ["x", {"controle": "voix", "statut": "PASS"}]},
            {"controles": [{"controle": "parole", "statut": "UNVERIFIED"}]},
        ):
            with self.subTest(change=change):
                self.rapport.write_text(json.dumps({**rapport, **change}))
                self.refuse(2, "ne disent pas la même chose")
        # Sans liste, la raison du contrôle est dite, sur une ligne et sans caractère de commande.
        for controles, raison in (
            ([], "raison absente du rapport"),
            ([{"controle": "parole"}], "raison absente du rapport"),
            ([{"controle": "parole", "detail": "a\n\u001b[31mb"}], "a  [31mb"),
        ):
            with self.subTest(raison=raison):
                muet = {"alertes_parole": None, "controles": controles}
                self.rapport.write_text(json.dumps({**rapport, **muet}))
                self.refuse(2, f"UNVERIFIED : parole du film non mesurée : {raison}.\n")
        self.rapport.write_text(json.dumps(rapport))
        self.refuse(1, "numéro d'alerte inconnu", "ecouter", "1")

    def test_alert_without_place_stays_unverified(self):
        ffmpeg("-i", self.source, "-i", self.source, "-map", "0:v", "-map", "0:a",
               "-map", "1:a", "-c", "copy", self.video)  # fmt: skip
        self.recetter()
        self.assertIn("repère impossible : le film a 2 pistes son", self.lancer()[1])
        self.refuse(2, "UNVERIFIED : repère impossible", "ecouter", "1")
        self.refuse(1, "écouter l'alerte 1 en entier", "decider", "1", "accepter")
        # La revue n'est pas bloquée : l'alerte peut être mise de côté.
        self.assertEqual(self.lancer("decider", "1", "revoir")[0], 0)
        self.refuse(2, "UNVERIFIED : repère impossible", "ecouter")
        self.assertEqual(
            json.loads(self.carnet().read_text("utf-8"))["position"], "phrase-2-mot-2"
        )

    def test_place_after_the_end_of_the_sound_is_not_played(self):
        # La piste son s'arrête à 10 s : la dernière phrase n'est pas dans le film.
        ffmpeg("-i", self.source, "-c:v", "copy", "-af", "atrim=0:10", self.video)
        self.entendu[3] = []
        self.recetter()
        self.assertIn("vers 12,00 s du film, repère estimé", self.lancer()[1])
        # Le passage commence avant la fin du son, puis après.
        for contexte in ("5", "1"):
            self.refuse(
                2, "le son du film s'arrête avant ce repère",
                "ecouter", "3", "--contexte", contexte,
            )  # fmt: skip
        # À la borne : le repère est l'instant exact où le son s'arrête, puis un peu avant.
        for instant, code in ((5.0, 2), (4.9, 0)):
            self.fiche["scenes"][1]["narration"]["duration_s"] = 6
            self.entendu[2] = dit("La fenêtre reste ouverte", 0, instant, 5, 5)
            self.recetter()
            with self.subTest(instant=instant):
                self.assertEqual(self.lancer("ecouter", "2")[0], code)
                self.assertEqual(self.joue.exists(), code == 0)

    def test_film_or_sheet_that_cannot_be_read_is_refused(self):
        self.recetter()
        fiche = self.film / "provenance-manifest.json"
        for contenu, raison in (
            ("{", "Rien n'est repris. Rétablir la fiche du film."),
            ("{}", "la fiche ne nomme pas le fichier du film"),
            ('{"film": []}', "la fiche ne nomme pas le fichier du film"),
            ('{"film": {"output_ref": "../film.mp4"}}', "la fiche ne nomme pas"),
            ('{"film": {"output_ref": "absent.mp4"}}', "absent.mp4 absent"),
        ):
            with self.subTest(contenu=contenu):
                fiche.write_text(contenu)
                self.refuse(1, raison)

    def test_place_that_cannot_be_kept_stops_before_the_sound(self):
        self.recetter()
        plein = OSError(28, "No space left on device")
        with mock.patch.object(reecouter, "write_text", side_effect=plein):
            self.refuse(1, "Refus : fichier absent ou inaccessible", "ecouter", "1")

    def test_film_changed_during_the_extraction_is_not_played(self):
        self.recetter()
        extraire = recette.extrait_son

        def remplacer(*arguments):
            lu = extraire(*arguments)
            self.video.write_bytes(self.source.read_bytes() + b"\0" * 8)
            return lu

        with mock.patch.object(recette, "extrait_son", remplacer):
            self.refuse(1, "le film a changé", "ecouter", "1")

    def test_unreadable_passage_is_unverified(self):
        self.recetter()
        echec = subprocess.CompletedProcess([], 1)
        with mock.patch.object(recette, "extrait_son", return_value=echec):
            self.refuse(2, "le son de ce passage est illisible", "ecouter", "1")

    def test_instants_are_said_in_minutes_and_seconds(self):
        for instant, attendu in (
            (0, "0,00 s"), (59.994, "59,99 s"), (59.996, "1 min 0,00 s"),
            (125.25, "2 min 5,25 s"),
        ):  # fmt: skip
            self.assertEqual(reecouter.en_clair(instant), attendu)


if __name__ == "__main__":
    unittest.main()
