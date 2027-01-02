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
import subprocess
import tempfile
import unittest
import wave
from array import array
from pathlib import Path
from unittest import mock

import recette

DUREE = 16
IMAGE = f"color=c=0x336699:size=64x36:rate=30:duration={DUREE}"
GAMME = "0.3*sin(2*PI*(200*t+50*t*t))"
# Écart admis entre le repère annoncé et l'instant lu dans le son. Deux trames AAC de 1 024
# échantillons à 48 kHz durent 0,043 s ; le contrôleur arrondit l'instant à 0,01 s.
TOLERANCE = 0.05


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
        return json.loads(self.rapport.read_text("utf-8"))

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
        ):
            with self.subTest(instant=instant):
                self.entendu[3] = dit("Sylvie arrive maintenant", instant, 3, 3)
                (alerte,) = self.alertes()
                self.assertEqual(alerte["instant_film_s"], attendu)
                self.assertEqual(alerte["statut"], "UNVERIFIED")
                repere = "mesuré" if attendu else "impossible : "
                self.assertTrue(alerte["repere"].startswith(repere), alerte)

    def test_gap_in_the_sound_does_not_move_the_place(self):
        # Le mot s'entend à 13,25 s du film. Le moteur le date à sa place dans l'extrait reçu.
        self.entendu[3] = lambda audio: dit(
            "Sylvie arrive maintenant", *[place_dans(audio, self.heure_du_mot)] * 3
        )
        for nom, heure, options in (
            ("trou", 13.25, ["-bsf:a", "noise=drop='between(pts*tb,12.3,12.9)'"]),
            ("petits trous", 13.25, ["-bsf:a", "noise=drop='between(mod(n,20),0,2)'"]),
            # La piste son commence à 12,5 s : le mot est à 0,75 s de son début.
            ("son tardif", 0.75, ["-itsoffset", "12.5"]),
        ):
            with self.subTest(nom):
                self.heure_du_mot = heure
                if nom == "son tardif":
                    ffmpeg("-i", self.source, *options, "-i", self.source, "-map", "0:v",
                           "-map", "1:a", "-c", "copy", "-t", DUREE, self.video)  # fmt: skip
                else:
                    ffmpeg("-i", self.source, "-c", "copy", *options, self.video)
                (alerte,) = self.alertes()
                self.assertAlmostEqual(alerte["instant_film_s"], 13.25, delta=TOLERANCE)

    def test_gap_too_short_to_be_filled_moves_the_place_by_less_than_a_tenth(self):
        # Limite écrite : FFmpeg ne comble des trous que si leur total dépasse 0,1 s.
        ffmpeg("-i", self.source, "-c", "copy", "-bsf:a",
               "noise=drop='between(pts*tb,12.3,12.38)'", self.video)  # fmt: skip
        self.entendu[3] = lambda audio: dit(
            "Sylvie arrive maintenant", *[place_dans(audio, 13.25)] * 3
        )
        (alerte,) = self.alertes()
        self.assertAlmostEqual(alerte["instant_film_s"], 13.25, delta=0.1)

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

    def test_unreadable_shape_of_the_file_keeps_the_alert(self):
        self.entendu[3] = dit("Sylvie arrive maintenant")
        lire = subprocess.check_output
        for reponse in ("", "[]", '{"streams": []}', None):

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
                    ["impossible : la forme du fichier est illisible"],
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
            places = [
                e["position"] for e in recette.controler_narration.classer([full, nano])
            ]
            if len(places) != len(set(places)):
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


if __name__ == "__main__":
    unittest.main()
