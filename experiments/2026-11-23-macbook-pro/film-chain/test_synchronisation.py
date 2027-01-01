"""Synchronisation du son et de l'image après une coupe, dans le MP4 livré (#126, partie A).

Le montage de l'étude nº 124, sans HyperFrames : une source de huit secondes, dont le film garde les
secondes 0 à 2, puis 5 à 7. La coupe tombe à 2 s dans le film. La voix de chaque scène est un bruit
différent, donc reconnaissable. Prévu dans le film livré : voix à 0,9 et 2,9 s, images qui changent à
1 et 3 s. Avec des paquets audio absents de 4,7 à 5,3 s, recoller sans tenir compte du trou avance la
seconde voix d'environ 0,31 s ; l'étude mesurait 0,31 à 0,32 s.

Tolérance fixée avant l'essai : 34 ms, soit une image à 30 images par seconde, arrondie à la
milliseconde supérieure. C'est le plus petit décalage que l'image puisse montrer, et l'étude nº 124
prenait déjà une image entre son et éclair. Elle vaut pour ces mires ; un film réel déclare la sienne.

Reprise du 1er janvier 2027, après un refus du vérificateur. Attendus écrits avant le correctif :
- les films abîmés de ce fichier donnent FAIL quand le décalage se mesure, UNVERIFIED avec sa raison
  sinon ; les films sains ne donnent jamais FAIL ;
- un repère de voix compte à l'instant où il s'entend, pas au début de sa phrase ;
- un son que la fiche n'explique pas est signalé au-dessus de -50 dBFS et de 5 % de l'énergie de la voix
  qui le couvre (-13 dB). Relevé fait avant, sur 46 films réels sains : le codage y laisse -23,4 dB au
  plus sous une voix, et -66 dBFS au plus dans un silence ;
- le film jugé n'élargit pas seul sa tolérance : au-delà d'une image, elle doit être figée avec un film.

Troisième passe, après un second refus. Attendus écrits avant le correctif :
- un repère prouve le côté d'une coupe où il est mesuré ; à cheval sur la coupe, aucun des deux ;
- un son à moins de 20 ms d'une coupe ne prouve rien : le filtre de mesure étale un son sur près de 16 ms ;
- seuls le mono et la stéréo sont jugés ;
- face à une référence, elle seule peut autoriser plus d'une image de tolérance.
"""

import array
import contextlib
import hashlib
import importlib
import io
import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from itertools import groupby
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
mires = importlib.import_module("test_recette")
recette = mires.recette
comparer_rendus = importlib.import_module("comparer_rendus")
check_manifest = importlib.import_module("check_manifest")

TOLERANCE = 0.034
REFERENCE = "synchronisation-reference.json"
IMAGE = f"{mires.FOND},{mires.PREMIER},{mires.SECOND}"
CARRE = "drawbox=x=300:y=200:w=60:h=60:color=white:t=fill"
TROU = "noise=drop='between(pts*tb,4.7,5.3)'"
# Deux façons de recoller la seconde moitié : en perdant le trou, ou en le gardant.
COLLE, CALE = "asetpts=PTS-STARTPTS", "asetpts=PTS-5/TB,aresample=async=1:first_pts=0"


def bruit(graine, debut=0.4):
    """Voix d'essai : 0,4 s de bruit blanc propre à cette graine, le reste en silence."""
    return f"anoisesrc=r=48000:a=0.3:seed={graine}:d=0.4,adelay={round(debut * 1000)}:all=1"


def fort(duree):
    """Son grave et fort, qui s'arrête net : sa trace dépasse sa fin une fois filtré."""
    return f"anoisesrc=r=48000:a=1:c=pink:seed=5:d={duree},volume=2"


def image_a(instant, autre=None):
    """L'image de la mire, le second résultat à cet instant ; un carré de plus à « autre »."""
    carre = f",{CARRE}:enable='gte(t,{autre})'" if autre else ""
    return IMAGE.replace("gte(t,3)", f"gte(t,{instant})") + carre


# Le film sain de départ, fabriqué une fois puis copié par chaque test.
MODELE = tempfile.TemporaryDirectory()


class Mire(unittest.TestCase):
    def setUp(self):
        # Le film d'essai de la recette : même fiche, mêmes gestes ; seules les voix changent.
        self.base = mires.RecetteTests()
        self.reference = {
            "version": 1,
            "tolerance_s": TOLERANCE,
            "tolerance_origin": "une image à 30 images par seconde",
            "cuts_s": [2.0],
            "images_s": [1.0, 3.0],
            "images_origin": "montage écrit de la mire",
            "removed_refs": [],
        }
        modele = Path(MODELE.name) / "film"
        if not modele.exists():
            self.base.setUp()
            self.addCleanup(self.base.doCleanups)
            self.film = self.base.film
            self.fabriquer()
            shutil.copytree(self.film.parent, modele)
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        racine = Path(dossier.name) / "essai"
        shutil.copytree(modele, racine)
        self.film = self.base.film = racine / "film"
        self.base.rapport = racine / "recette.json"
        self.base.fiche = json.loads(
            (self.film / "provenance-manifest.json").read_text()
        )
        self.atelier = racine / "atelier"

    def fabriquer(self):
        self.atelier = self.film.parent / "atelier"
        self.atelier.mkdir()
        for rang in (1, 2):
            self.clip(f"voice{rang}.wav", bruit(rang))
        self.clip("retiree.wav", bruit(9))
        self.base.figer()
        self.declarer()
        self.monter()

    def clip(self, nom, voix):
        mires.ffmpeg("-f", "lavfi", "-i", f"{voix},apad=whole_dur=1.2", "-t", "1.2",
                     str(self.film / nom))  # fmt: skip

    def declarer(self, **champs):
        self.reference.update(champs)
        (self.film / REFERENCE).write_text(json.dumps(self.reference))

    def rattacher(self, dossier, **defauts):
        """Inscrit dans la fiche du dossier l'empreinte des entrées, déclaration comprise, et du MP4."""
        pins = json.loads((dossier / "input-pins.json").read_text())
        pins |= {REFERENCE: comparer_rendus.sha(dossier / REFERENCE)}
        pins |= defauts.get("pins", {})
        (dossier / "input-pins.json").write_text(json.dumps(pins))
        fiche = json.loads((dossier / "provenance-manifest.json").read_text())
        fiche["film"] |= {
            "inputs_sha256": comparer_rendus.inputs_fingerprint(pins),
            "output_sha256": comparer_rendus.sha(dossier / "film.mp4"),
        } | defauts.get("film", {})
        (dossier / "provenance-manifest.json").write_text(json.dumps(fiche))

    def defauts_de_la_fiche(self):
        """Ce que le contrôle de la fiche, celui de la recette, refuse dans ce dossier."""
        fiche = json.loads((self.film / "provenance-manifest.json").read_text())
        lus = check_manifest.check_data(fiche, self.film)
        return [c["check"] for c in lus if c["status"] == "FAIL"]

    def assembler(self, nom, *places):
        """Clip de la fiche fait de plusieurs fragments (fichier, instant) : seul l'un d'eux sera déplacé."""
        mires.ffmpeg(
            "-i",
            str(self.source("clip.wav", *places)),
            "-t",
            "1.2",
            str(self.film / nom),
        )

    def source(self, nom, *places):
        """Piste de huit secondes où chaque voix (fichier, instant) est posée."""
        cible = self.atelier / nom
        entrees = [x for clip, _ in places for x in ("-i", str(self.film / clip))]
        poses = "".join(
            f"[{n}:a]adelay={round(1000 * t)}:all=1[p{n}];"
            for n, (_, t) in enumerate(places)
        )
        pistes = "".join(f"[p{n}]" for n in range(len(places)))
        mires.ffmpeg(
            *entrees, "-filter_complex",
            f"{poses}{pistes}amix=inputs={len(places)}:normalize=0,apad=whole_dur=8[a]",
            "-map", "[a]", "-t", "8", str(cible),
        )  # fmt: skip
        return cible

    def monter(self, second=5.5, webm=False, trou=False, recoller=CALE, voix=None,
               image=IMAGE, apres="anull", duree=4, pistes=()):  # fmt: skip
        """Livre le film : les secondes 0 à 2 puis 5 à 7 de la source, recollées."""
        source = self.source(
            "source.wav", *(voix or (("voice1.wav", 0.5), ("voice2.wav", second)))
        )
        if webm:
            code = self.atelier / "source.webm"
            mires.ffmpeg("-i", str(source), "-c:a", "libopus", "-b:a", "96k", str(code))
            source = code
        if trou:
            troue = self.atelier / "trou.webm"
            mires.ffmpeg("-i", str(source), "-c", "copy", "-bsf:a", TROU, str(troue))
            source = troue
        mires.ffmpeg(
            "-f", "lavfi", "-i", image, "-i", str(source), "-filter_complex",
            "[1:a]asplit[x][y];[x]atrim=0:2,asetpts=PTS-STARTPTS[a];"
            f"[y]atrim=5:7,{recoller}[b];[a][b]concat=v=0:a=1,{apres},apad=whole_dur={duree}[s]",
            "-map", "0:v", "-map", "[s]", *pistes, "-t", str(duree), "-c:v", "libx264", "-preset", "ultrafast",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            str(self.film / "film.mp4"),
        )  # fmt: skip

    def copier_pistes(self, *options, entrees=()):
        """Réécrit le MP4 livré sans réencoder : seuls les horodatages changent."""
        livre, neuf = self.film / "film.mp4", self.atelier / "neuf.mp4"
        mires.ffmpeg("-i", str(livre), *entrees, "-c", "copy", *options, str(neuf))
        # La fin muette qui dépasse est retirée : la durée du film reste conforme.
        mires.ffmpeg("-i", str(neuf), "-map", "0", "-c", "copy", "-t", "4", str(livre))

    def controle(self):
        _, controles = self.base.lancer()
        return controles.get(
            "synchronisation", {"statut": "ABSENT", "detail": ""}
        ), controles

    def acceptee(self, *extraits):
        dit, controles = self.controle()
        self.assertEqual([c for c in controles.values() if c["statut"] == "FAIL"], [])
        self.assertEqual(dit["statut"], "PASS", dit)
        for extrait in extraits:
            self.assertIn(extrait, dit["detail"])

    def refusee(self, *extraits, autres=()):
        """Le défaut est un FAIL, et seuls les contrôles nommés par « autres » le voyaient déjà."""
        dit, controles = self.controle()
        echecs = [n for n, c in controles.items() if c["statut"] == "FAIL"]
        self.assertEqual(echecs, [*autres, "synchronisation"], controles)
        for extrait in extraits:
            self.assertIn(extrait, dit["detail"])

    def non_verifiee(self, *extraits):
        dit, controles = self.controle()
        self.assertEqual([c for c in controles.values() if c["statut"] == "FAIL"], [])
        self.assertEqual(dit["statut"], "UNVERIFIED", dit)
        for extrait in extraits:
            self.assertIn(extrait, dit["detail"])

    def mesurer(self, **champs):
        self.declarer(**champs)
        return comparer_rendus.synchronisation(self.film, self.film / "film.mp4")

    def manque(self, extrait, **champs):
        """La preuve manque et le dit ; aucun défaut n'est inventé."""
        problemes, manques, _ = self.mesurer(**champs)
        self.assertEqual(problemes, [])
        self.assertIn(extrait, " ; ".join(manques))

    def garder_reference(self):
        self.avant = self.film.parent / "avant"
        shutil.copytree(self.film, self.avant)

    def comparer(self, changees=("scene-2",)):
        return comparer_rendus.comparer(self.avant, self.film, changees)

    def compare_non_verifie(self, *extraits, changees=("scene-2",)):
        rapport = self.comparer(changees)
        self.assertEqual((rapport["statut"], rapport["ecarts"]), ("UNVERIFIED", []))
        for extrait in extraits:
            self.assertIn(
                extrait, " ; ".join(rapport["synchronisation"]["non_verifie"])
            )


class Coupe(Mire):
    """Les quatre sources de l'étude nº 124, puis les cas voisins."""

    def test_wav_sain_accepte(self):
        self.acceptee("scene-2", "prévu 2.900 s", "tolérance 34 ms")

    def test_webm_continu_accepte(self):
        self.monter(webm=True)
        self.acceptee()

    def test_lacune_au_point_de_coupe_son_en_avance(self):
        self.monter(webm=True, trou=True, recoller=COLLE)
        self.refusee("scene-2", "en avance de 31", "tolérance 34 ms")

    def test_lacune_correctement_recalee_acceptee(self):
        self.monter(webm=True, trou=True, recoller=CALE)
        self.acceptee()

    def test_avance_volontaire_de_200_ms(self):
        self.monter(second=5.3)
        self.refusee("scene-2", "en avance de 200 ms")

    def test_retard_apres_la_coupe_seulement(self):
        self.monter(second=5.7)
        self.refusee("scene-2", "en retard de 200 ms")
        self.assertNotIn("scene-1", self.controle()[0]["detail"])

    def test_retard_de_tout_le_film(self):
        self.monter(apres="adelay=200:all=1")
        self.refusee("scene-1", "scene-2", "en retard de 200 ms")

    def test_ecart_juste_au_dela_de_la_tolerance(self):
        self.monter(second=5.55)
        self.refusee("scene-2", "en retard de 50 ms")

    def test_image_en_retard_son_en_place(self):
        tardive = mires.SECOND.replace("gte(t,3)", "gte(t,3.2)")
        self.monter(image=f"{mires.FOND},{mires.PREMIER},{tardive}")
        self.refusee("image", "prévu 3.000 s", "mesuré 3.200 s", "en retard de 200 ms")

    def test_son_et_image_chacun_dans_la_tolerance_mais_pas_ensemble(self):
        tardive = mires.SECOND.replace("gte(t,3)", "gte(t,3.03)")
        self.monter(second=5.475, image=f"{mires.FOND},{mires.PREMIER},{tardive}")
        self.refusee("son et image", "58 ms")


class Horodatages(Mire):
    """Les mêmes échantillons, présentés à d'autres instants."""

    def decaler(self, secondes, *options, source="film.mp4"):
        self.copier_pistes("-map", "0:v", "-map", "1:a", *options,
                           entrees=("-itsoffset", str(secondes), "-i", str(self.film / source)))  # fmt: skip

    def test_piste_son_qui_commence_plus_tard(self):
        self.decaler(0.2)
        self.refusee("scene-1", "scene-2", "en retard")

    def test_piste_son_qui_commence_plus_tard_mais_bien_placee(self):
        # Les 0,2 premières secondes, muettes, ne sont pas codées : le film reste synchrone.
        mires.ffmpeg("-ss", "0.2", "-i", str(self.film / "film.mp4"), "-vn", "-c:a", "aac",
                     "-b:a", "192k", str(self.film / "fin.mp4"))  # fmt: skip
        self.decaler(0.2, source="fin.mp4")
        self.acceptee()

    def test_trou_d_horodatage_apres_la_coupe(self):
        # Les paquets se suivent ; seul leur instant saute de 0,2 s après la coupe.
        self.copier_pistes("-bsf:a", "setts=ts='if(gte(PTS*TB,2),PTS+0.2/TB,PTS)'")
        self.refusee("scene-2", "en retard de 200 ms")

    def test_petits_trous_d_horodatage_cumules(self):
        trous = "+".join(f"gte(PTS*TB,{t})" for t in (1.8, 1.9, 2.0, 2.1))
        self.copier_pistes("-bsf:a", f"setts=ts='PTS+({trous})*0.02/TB'")
        self.refusee("scene-2", "en retard de 80 ms")


class DepartCommun(Mire):
    def test_deux_pistes_qui_commencent_ensemble_plus_tard(self):
        # Écrit avec le correctif : le film entier est présenté 0,5 s plus tard, donc synchrone.
        livre, neuf = self.film / "film.mp4", self.atelier / "neuf.mp4"
        mires.ffmpeg(
            "-i", str(livre), "-c", "copy", "-output_ts_offset", "0.5", str(neuf)
        )
        neuf.replace(livre)
        self.acceptee("image : prévu 3.000 s, mesuré 3.000 s")


def bandes(media, x, y):
    """Couleur d'un point de chaque image décodée, et nombre d'images qui se suivent avec elle."""
    brut = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(media), "-vf", f"crop=2:2:{x}:{y},format=rgb24",
         "-f", "rawvideo", "-"]
    )  # fmt: skip
    points = [tuple(round(c / 255) for c in brut[i : i + 3]) for i in range(0, len(brut), 12)]  # fmt: skip
    return [(couleur, len(list(suite))) for couleur, suite in groupby(points)]


def part_de_voix(media, clip, instant):
    """Part (gain) de ce clip dans le son du média à cet instant, sans passer par l'outil testé."""
    sons = []
    for source, depart in ((media, instant), (clip, 0)):
        brut = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(source), "-af", f"atrim=start={depart},aresample=8000",
             "-ac", "1", "-f", "f32le", "-"]
        )  # fmt: skip
        sons.append(array.array("f", brut)[:9600])
    film, voix = sons
    film.extend([0.0] * (len(voix) - len(film)))
    return math.sumprod(film[: len(voix)], voix) / math.sumprod(voix, voix)


class TroisSegments(Mire):
    """Source de sept secondes en trois segments ; celui du milieu, secondes 2 à 5, est retiré seul.

    Chaque segment a sa voix, sa bande de sous-titre incrustée (rouge, verte, bleue) et son sous-titre.
    La bande tient lieu de texte à l'écran : elle se lit sans police ni reconnaissance de caractères.
    """

    SEGMENTS = ((0, 2, "red"), (2, 5, "lime"), (5, 7, "blue"))
    BANDE = (320, 330)

    def setUp(self):
        super().setUp()
        self.declarer(removed_refs=["retiree.wav"])
        self.couper()

    def tourner(self, voix=None):
        """La source entière : trois voix, trois bandes, un geste par segment à 1, 3,5 et 6 s."""
        bandes = ",".join(
            f"drawbox=x=0:y=300:w=640:h=60:color={couleur}:t=fill:enable='gte(t,{a})*lt(t,{b})'"
            for a, b, couleur in self.SEGMENTS
        )
        gestes = (
            mires.PREMIER,
            f"{CARRE}:enable='gte(t,3.5)*lt(t,5)'",
            mires.SECOND.replace("gte(t,3)", "gte(t,6)"),
        )
        son = self.source(
            "trois.wav",
            *(voix or (("voice1.wav", 0.5), ("retiree.wav", 3), ("voice2.wav", 5.5))),
        )
        source = self.atelier / "trois.mkv"
        mires.ffmpeg(
            "-f", "lavfi", "-i", ",".join((mires.FOND.replace("duration=4", "duration=7"), bandes, *gestes)),
            "-i", str(son), "-map", "0:v", "-map", "1:a", "-t", "7", "-c:v", "libx264", "-preset", "ultrafast",
            "-qp", "0", "-c:a", "pcm_s16le", str(source),
        )  # fmt: skip
        return source

    def couper(self, image=((0, 2), (5, 7)), son=((0, 2), (5, 7)), duree=4, voix=None):
        """Livre le film : ces intervalles d'image et de son de la source, bout à bout."""
        morceaux = []
        for piste, filtre, plages in (("v", "trim", image), ("a", "atrim", son)):
            remise = "setpts" if piste == "v" else "asetpts"
            bouts = [
                f"[0:{piste}]{filtre}={a}:{b},{remise}=PTS-STARTPTS[{piste}{n}];"
                for n, (a, b) in enumerate(plages)
            ]
            noms = "".join(f"[{piste}{n}]" for n in range(len(plages)))
            sortes = "v=1:a=0" if piste == "v" else "v=0:a=1"
            morceaux += [*bouts, f"{noms}concat=n={len(plages)}:{sortes}[{piste}];"]
        mires.ffmpeg(
            "-i", str(self.tourner(voix)), "-filter_complex", "".join(morceaux).rstrip(";"),
            "-map", "[v]", "-map", "[a]", "-t", str(duree), "-c:v", "libx264", "-preset", "ultrafast",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(self.film / "film.mp4"),
        )  # fmt: skip

    def test_la_mire_contient_trois_segments_et_le_film_deux(self):
        source, film = self.atelier / "trois.mkv", self.film / "film.mp4"
        rouge, vert, bleu = bandes(source, *self.BANDE)
        self.assertEqual(
            [couleur for couleur, _ in (rouge, vert, bleu)],
            [(1, 0, 0), (0, 1, 0), (0, 0, 1)],
        )
        # Les deux autres segments restent entiers : autant d'images avant et après la coupe.
        self.assertEqual(bandes(film, *self.BANDE), [rouge, bleu])
        voix = [self.film / nom for nom in ("voice1.wav", "retiree.wav", "voice2.wav")]
        for clip, instant in zip(voix, (0.5, 3, 5.5)):
            self.assertAlmostEqual(part_de_voix(source, clip, instant), 1, delta=0.05)
        for clip, attendue in zip(voix, ((1, 0), (0, 0), (0, 1))):
            for instant, part in zip((0.5, 2.5), attendue):
                self.assertAlmostEqual(
                    part_de_voix(film, clip, instant), part, delta=0.05
                )

    def test_les_trois_documents_perdent_la_seule_replique_du_milieu(self):
        """La réplique retirée part de la transcription, du SRT et du VTT ; la dernière recule de trois secondes."""
        fiche = json.loads(json.dumps(self.base.fiche))
        fiche["scenes"] = [mires.scene(1, 0.5), mires.scene(9, 3), mires.scene(2, 5.5)]
        source = mires.build.render(fiche)
        film = {nom: (self.film / nom).read_text() for nom in source if nom != "index.html"}  # fmt: skip
        trois = ["Phrase numéro 1.", "Phrase numéro 9.", "Phrase numéro 2."]
        deux = [trois[0], trois[2]]
        self.assertEqual(source["transcript.txt"].splitlines(), trois)
        self.assertEqual(film.pop("transcript.txt").splitlines(), deux)
        self.assertEqual(sorted(film), ["captions.srt", "captions.vtt"])
        for nom in film:
            with self.subTest(nom=nom):
                avant, apres = (
                    [(round(a, 3), round(b, 3), t) for a, b, t in comparer_rendus.cues(textes[nom])]
                    for textes in (source, film)
                )  # fmt: skip
                self.assertEqual([t for *_, t in avant], trois)
                coupe = [
                    (a, b, t) if b <= 2 else (round(a - 3, 3), round(b - 3, 3), t)
                    for a, b, t in avant
                    if b <= 2 or a >= 5
                ]
                self.assertEqual([t for *_, t in coupe], deux)
                self.assertEqual(apres, coupe)
        # Les documents de la source, laissés tels quels à côté du film coupé, sont refusés.
        for nom in ("transcript.txt", *film):
            with self.subTest(oublie=nom):
                juste = (self.film / nom).read_text()
                (self.film / nom).write_text(source[nom])
                self.base.figer()
                self.assertIn("texts", self.defauts_de_la_fiche())
                (self.film / nom).write_text(juste)
        self.base.figer()
        self.assertEqual(self.defauts_de_la_fiche(), [])

    def test_vraie_coupe_acceptee(self):
        self.acceptee(
            "retiree.wav : voix retirée absente",
            "scene-2 : voix prévu 2.900 s, mesuré 2.900 s",
        )

    def test_segment_retire_garde_a_la_place_du_suivant(self):
        # Durée, nombre d'images et créneaux de voix conformes, mais ce n'est pas la bonne phrase.
        self.couper(son=((0, 2), (2.5, 4.5)))
        self.refusee("retiree.wav : voix retirée encore présente à 2.9")

    def test_voix_retiree_gardee_sous_la_suivante(self):
        self.clip("faible.wav", f"{bruit(9)},volume=0.3")
        self.couper(
            voix=(
                ("voice1.wav", 0.5),
                ("retiree.wav", 3),
                ("voice2.wav", 5.5),
                ("faible.wav", 5.5),
            )
        )
        self.refusee("retiree.wav : voix retirée encore présente à 2.9")

    def test_son_coupe_ailleurs_que_l_image(self):
        self.couper(son=((0, 2), (5.2, 7.2)))
        self.refusee("scene-2", "en avance de 200 ms")

    def test_image_du_segment_retire_gardee(self):
        # La bonne voix sur l'image du segment retiré : son geste tombe au même instant, la synchronisation
        # est juste. Le contrôle de présence, qui existait déjà, voit la mauvaise bande de sous-titre.
        bande = "drawbox=x=0:y=300:w=640:h=60:color=blue:t=fill"
        repere = {
            "element": "caption2",
            "fixed_background": True,
            "origin": "source de la mire",
        }
        for cle, image in (("image", f"{mires.FOND},{bande}"), ("without", mires.FOND)):
            png = self.film / f"{cle}.png"
            mires.ffmpeg("-f", "lavfi", "-i", image, "-frames:v", "1", str(png))
            repere |= {
                f"{cle}_ref": png.name,
                f"{cle}_sha256": hashlib.sha256(png.read_bytes()).hexdigest(),
            }
        (self.film / "presence-reference.json").write_text(
            json.dumps({"version": 1, "elements": [repere]})
        )
        self.assertNotIn("caption2", self.controle()[1]["presence"]["detail"])
        self.couper(image=((0, 2), (2.5, 4.5)))
        dit, _ = self.controle()
        self.assertEqual(dit["statut"], "PASS")
        self.deja_refuse("presence", "caption2")

    def test_segments_dans_le_desordre(self):
        self.couper(voix=(("voice2.wav", 0.5), ("retiree.wav", 3), ("voice1.wav", 5.5)))
        self.refusee("scene-1", "mesuré 2.900 s", "scene-2", "mesuré 0.900 s")

    def deja_refuse(self, controle, extrait):
        """Un contrôle plus ancien voit ce cas : rien n'est à ajouter pour lui."""
        _, controles = self.controle()
        self.assertEqual(controles[controle]["statut"], "FAIL", controles)
        self.assertIn(extrait, controles[controle]["detail"])

    def test_retrait_du_seul_repere_de_sous_titre(self):
        # Le texte part, la voix et l'image restent : la fiche ne prévoit pas cette opération.
        for nom in ("captions.srt", "captions.vtt"):
            entier = (self.film / nom).read_text()
            (self.film / nom).write_text(entier.rstrip().rsplit("\n\n", 1)[0] + "\n")
        self.base.figer()
        self.deja_refuse("fiche", "captions")

    def test_segment_retire_de_la_fiche_mais_pas_du_film(self):
        self.couper(image=((0, 7),), son=((0, 7),), duree=7)
        self.deja_refuse("duree", "210 images décodées au lieu de 120")


class SceneModifiee(Mire):
    """Une scène autorisée à changer reste tenue d'être synchrone."""

    def setUp(self):
        super().setUp()
        self.monter(webm=True)
        self.garder_reference()

    def test_scene_modifiee_et_desynchronisee_refusee(self):
        self.monter(webm=True, trou=True, recoller=COLLE)
        rapport = self.comparer()
        self.assertEqual(rapport["statut"], "FAIL", rapport["scenes"])
        self.assertIn("scene-2", " ".join(rapport["ecarts"]))
        self.assertIn("en avance de 31", " ".join(rapport["ecarts"]))

    def test_deux_films_egaux_mais_desynchronises_refuses(self):
        # L'étude comparait le WebM en avance à lui-même : la référence masquait le défaut.
        self.monter(second=5.3)
        shutil.copyfile(self.film / "film.mp4", self.avant / "film.mp4")
        self.assertEqual(self.comparer(())["statut"], "FAIL")
        # Une référence ancienne, sans déclaration, n'empêche pas la mesure.
        (self.avant / REFERENCE).unlink()
        self.assertEqual(self.comparer(())["statut"], "FAIL")

    def test_scene_modifiee_et_synchrone_acceptee(self):
        self.monter(webm=True, image=f"{IMAGE},{CARRE}:enable='gte(t,3)'")
        rapport = self.comparer()
        self.assertEqual((rapport["statut"], rapport["ecarts"]), ("PASS", []))

    def test_scene_modifiee_sans_preuve_non_verifiee(self):
        (self.film / REFERENCE).unlink()
        self.monter(webm=True, second=5.3)
        rapport = self.comparer()
        self.assertEqual(rapport["statut"], "UNVERIFIED", rapport["scenes"])
        sortie = self.film.parent / "comparaison.json"
        arguments = [
            "comparer",
            str(self.avant),
            str(self.film),
            "--changee",
            "scene-2",
        ]
        with (
            mock.patch.object(sys, "argv", [*arguments, "--rapport", str(sortie)]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(comparer_rendus.main(), 2)


class PreuveAbsente(Mire):
    """Sans tolérance ni repère exploitable, ni succès ni défaut."""

    def test_film_ancien_sans_declaration(self):
        (self.film / REFERENCE).unlink()
        self.non_verifiee(REFERENCE)

    def test_coupe_sans_repere_d_image_de_chaque_cote(self):
        self.declarer(images_s=[1.0])
        self.non_verifiee("aucun repère d'image", "2.000")

    def test_voix_continue_sans_repere_fiable(self):
        # Un son pur se ressemble à tous les instants : sa place ne se mesure pas.
        self.clip("voice2.wav", "sine=330:r=48000:d=0.95,adelay=100:all=1")
        self.base.figer()
        self.monter()
        self.non_verifiee("scene-2")
        # Le même son que dans la fiche, au même volume que les autres voix : rien d'inexpliqué.
        self.assertNotIn("son différent", self.controle()[0]["detail"])


class Perimetre(Mire):
    """Écrits avec le correctif : chaque preuve inutilisable est nommée, sans rien conclure."""

    def test_film_sain_entierement_mesure(self):
        problemes, manques, mesures = self.mesurer()
        self.assertEqual((problemes, manques), ([], []))
        for attendu in ("scene-1", "scene-2", "image : prévu 1.000 s, mesuré 1.000 s"):
            self.assertIn(attendu, mesures)

    def test_declaration_inutilisable(self):
        self.manque("tolérance hors de 0 à 0.1 s", tolerance_s=0.5)
        self.manque("tolérance hors de 0 à 0.1 s", tolerance_s=0)
        self.manque("instant ou tolérance illisible", tolerance_s="34 ms")
        self.manque(
            "instant ou tolérance illisible", tolerance_s=TOLERANCE, cuts_s=[-1]
        )
        self.manque("origine", cuts_s=[2.0], tolerance_origin=" ")
        del self.reference["tolerance_s"]
        self.manque("champ absent 'tolerance_s'")

    def test_coupe_oubliee_dans_la_declaration(self):
        # L'image de la scène 2 est en retard ; ni la coupe ni son repère ne sont déclarés.
        tardive = mires.SECOND.replace("gte(t,3)", "gte(t,3.2)")
        self.monter(image=f"{mires.FOND},{mires.PREMIER},{tardive}")
        self.manque(
            "aucun repère d'image mesuré entre 2.500 s et la fin",
            cuts_s=[],
            images_s=[1.0],
        )

    def test_repere_d_image_sans_changement_ou_ambigu(self):
        self.manque("0 changement(s) autour de 2.000 s", images_s=[1.0, 2.0, 3.0])
        self.monter(image=f"{IMAGE},{CARRE}:enable='gte(t,3.3)'")
        self.manque("2 changement(s) autour de 3.000 s", images_s=[1.0, 3.0])

    def test_voix_retiree_presente_deux_fois(self):
        voix = (
            ("voice1.wav", 0.1),
            ("retiree.wav", 0.75),
            ("voice2.wav", 5.1),
            ("retiree.wav", 5.75),
        )
        self.monter(voix=voix)
        problemes, _, _ = self.mesurer(removed_refs=["retiree.wav"])
        self.assertIn(
            "retiree.wav : voix retirée encore présente", " ; ".join(problemes)
        )

    def test_mouvement_commence_avant_le_repere_d_image(self):
        # Film sain : l'image change bien à 3 s, mais elle bougeait déjà depuis 2,8 s.
        self.monter(image=f"{IMAGE},{CARRE}:enable='between(t,2.8,3.2)*mod(n,2)'")
        self.manque("aucun repère d'image mesuré entre 2.000 s et la fin")

    def test_coupe_sans_voix_apres_elle(self):
        self.manque("aucun repère de voix mesuré entre 3.800", cuts_s=[2.0, 3.8])

    def test_clip_absent_ou_muet(self):
        (self.film / "retiree.wav").unlink()
        self.manque(
            "retiree.wav : voix retirée illisible", removed_refs=["retiree.wav"]
        )
        (self.film / "voice2.wav").unlink()
        self.manque(
            "scene-2 : voix sans repère fiable à aucun instant", removed_refs=[]
        )

    def test_images_et_horodatages_en_nombre_different(self):
        instants = comparer_rendus.instants_des_images(self.film / "film.mp4")
        with mock.patch.object(
            comparer_rendus, "instants_des_images", return_value=instants[:-1]
        ):
            self.manque("images et horodatages en nombre différent")

    def test_film_illisible(self):
        (self.film / "film.mp4").write_bytes(b"rien")
        self.manque("synchronisation non mesurable")


class Contournements(Mire):
    """Les huit films abîmés que le premier correctif laissait passer, puis leurs voisins."""

    def setUp(self):
        super().setUp()
        self.garder_reference()

    def test_zone_muette_entre_deux_coupes(self):
        # La phrase de la scène 2 est prévue à 2,5 s mais ne s'entend qu'à 2,9 s, après la coupe de 2,8 s.
        # Un changement d'image y tombe, pour que seule la voix manque.
        self.monter(image=f"{IMAGE},{CARRE}:enable='gte(t,2.4)'")
        self.declarer(cuts_s=[2.0, 2.8], images_s=[1.0, 2.4, 3.0])
        self.non_verifiee("aucun repère de voix mesuré entre 2.000 s et 2.800 s")
        self.compare_non_verifie(
            "aucun repère de voix mesuré entre 2.000 s et 2.800 s",
            changees=("scene-1", "scene-2"),
        )

    def test_autre_changement_a_l_instant_du_resultat_retarde(self):
        # Un carré apparaît à 3 s, le résultat attendu cinq images plus tard.
        tardif = mires.SECOND.replace("gte(t,3)", "gte(t,3.16)")
        self.monter(
            image=f"{mires.FOND},{mires.PREMIER},{tardif},{CARRE}:enable='gte(t,3)'"
        )
        self.non_verifiee("2 changement(s) autour de 3.000 s")
        self.compare_non_verifie("2 changement(s) autour de 3.000 s")

    def phrase_en_deux(self, syllabe, suite):
        """La phrase de la scène 2 devient une syllabe de 60 ms et une suite de 0,4 s, à ces instants."""
        self.clip("syllabe.wav", "anoisesrc=r=48000:a=0.3:seed=5:d=0.06")
        self.clip("suite.wav", bruit(2, 0))
        self.assembler("voice2.wav", ("syllabe.wav", syllabe), ("suite.wav", suite))
        self.base.figer()

    def test_syllabe_deplacee_dans_la_phrase(self):
        self.phrase_en_deux(0.1, 0.4)
        for instant, retard in ((5.7, "100 ms"), (5.95, "350 ms")):
            with self.subTest(retard=retard):
                # À 5,95 s, la syllabe tombe sur la suite de la phrase, qui la couvre.
                self.monter(
                    voix=(
                        ("voice1.wav", 0.5),
                        ("syllabe.wav", instant),
                        ("suite.wav", 5.9),
                    )
                )
                self.refusee("scene-2 : voix prévu 2.600 s", f"en retard de {retard}")
                self.assertEqual(self.comparer()["statut"], "FAIL")

    def test_derniere_syllabe_deplacee(self):
        self.phrase_en_deux(1.0, 0.1)
        self.monter(
            voix=(("voice1.wav", 0.5), ("suite.wav", 5.6), ("syllabe.wav", 6.6))
        )
        self.refusee("scene-2 : voix prévu 3.", "en retard de 100 ms")

    def test_voix_retiree_encore_la_sous_une_autre(self):
        self.clip("faible.wav", f"{bruit(9)},volume=0.3")
        self.monter(
            voix=(("voice1.wav", 0.5), ("voice2.wav", 5.5), ("faible.wav", 5.5))
        )
        # Sans déclaration, le son en trop n'a pas de nom : il reste signalé.
        self.non_verifiee("son différent des voix de la fiche : 2.900 à 3.300 s")
        self.declarer(removed_refs=["retiree.wav"])
        self.refusee("retiree.wav : voix retirée encore présente à 2.9")
        self.assertEqual(self.comparer()["statut"], "FAIL")

    def test_tolerance_relevee_par_le_film_juge(self):
        self.monter(second=5.58)
        self.refusee("scene-2", "en retard de 80 ms")
        self.declarer(tolerance_s=0.1)
        self.non_verifiee(
            "tolérance de 100 ms, plus d'une image, non figée avec un film rendu"
        )
        rapport = self.comparer()
        self.assertEqual(rapport["statut"], "FAIL")
        self.assertIn(
            "en retard de 80 ms, tolérance 34 ms", " ; ".join(rapport["ecarts"])
        )

    def test_tolerance_relevee_dans_les_deux_films(self):
        self.monter(second=5.58)
        self.declarer(tolerance_s=0.1)
        shutil.copyfile(self.film / REFERENCE, self.avant / REFERENCE)
        self.compare_non_verifie("tolérance de 100 ms, plus d'une image, non figée")

    def test_origine_sans_texte_lisible(self):
        for champ in ("tolerance_origin", "images_origin"):
            dite = self.reference[champ]
            for vide in (
                None,
                "",
                " ",
                "\u200b",
                "\u2800",
                "...",
                [],
                ["montage"],
                True,
            ):
                with self.subTest(champ=champ, valeur=vide):
                    self.manque("origine", **{champ: vide})
            self.declarer(**{champ: dite})

    def test_champ_qui_n_a_pas_la_forme_attendue(self):
        sain = dict(self.reference)
        for champ, valeurs in {
            "version": (None, 2, "1", True),
            "tolerance_s": (None, True, [0.034]),
            "cuts_s": (None, [None], [True], ["2.0"], "2", {}),
            "images_s": (None, [None], [True], ["3.0"], "3", {}),
            "removed_refs": (
                [""],
                [" "],
                ["../voice1.wav"],
                [None],
                None,
                "",
                {},
                "retiree.wav",
            ),
        }.items():
            for valeur in valeurs:
                with self.subTest(champ=champ, valeur=valeur):
                    self.manque(
                        "synchronisation non mesurable", **{**sain, champ: valeur}
                    )

    def test_un_changement_pour_deux_instants_declares(self):
        for instants in ([1.0, 2.98, 3.02], [1.0, 3.0, 3.0]):
            with self.subTest(instants=instants):
                self.declarer(images_s=instants)
                self.non_verifiee("un seul changement pour plusieurs instants déclarés")

    def test_declaration_perdue_par_le_film_juge(self):
        (self.film / REFERENCE).unlink()
        self.compare_non_verifie(f"{REFERENCE} absent", changees=())

    def test_repere_perdu_par_le_film_juge(self):
        complet = {
            "cuts_s": [2.0],
            "images_s": [1.0, 3.0],
            "removed_refs": ["retiree.wav"],
        }
        self.declarer(**complet)
        shutil.copyfile(self.film / REFERENCE, self.avant / REFERENCE)
        self.assertEqual(self.comparer(())["statut"], "PASS")
        for champ, reste, perdu in (
            ("cuts_s", [], "2.0"),
            ("images_s", [1.0], "3.0"),
            ("removed_refs", [], "retiree.wav"),
        ):
            with self.subTest(champ=champ):
                self.declarer(**{**complet, champ: reste})
                self.compare_non_verifie(
                    f"{champ} : {perdu} déclaré par la référence", changees=()
                )

    def test_declaration_de_la_reference_illisible(self):
        (self.avant / REFERENCE).write_text("{}")
        self.compare_non_verifie("synchronisation non mesurable", changees=())


class CoteDUneCoupe(Mire):
    """Un repère prouve le côté d'une coupe où il est mesuré, pas celui où il était prévu."""

    def phrase(self, son, debut):
        """La phrase de la scène 2, prévue à 2,5 s : ce son, après ce silence en secondes."""
        self.clip("voice2.wav", f"{son},adelay={round(debut * 1000)}:all=1")
        self.base.figer()

    def test_voix_prevue_apres_la_coupe_mais_entendue_avant(self):
        # La voix a 32 ms d'avance, dans la tolérance ; après la coupe, le film est muet.
        for duree, debut, coupe in ((0.418, 0.2, 3.1), (0.218, 0.4, 3.1), (0.245, 0.4, 3.125)):  # fmt: skip
            with self.subTest(duree=duree, debut=debut, coupe=coupe):
                self.phrase(f"anoisesrc=r=48000:a=0.3:seed=79:d={duree}", debut)
                self.monter(image=image_a(3.3))
                self.declarer(cuts_s=[coupe], images_s=[1.0, 3.3])
                shutil.rmtree(self.film.parent / "avant", ignore_errors=True)
                self.garder_reference()
                self.monter(second=5.468, image=image_a(3.3))
                dite = f"aucun repère de voix mesuré entre {coupe:.3f} s et la fin"
                self.compare_non_verifie(dite)
        # Témoin : la même avance, mais la voix s'entend encore 168 ms après la coupe.
        self.phrase("anoisesrc=r=48000:a=0.3:seed=79:d=0.6", 0.2)
        self.monter(second=5.468, image=image_a(3.3))
        problemes, manques, mesures = self.mesurer(cuts_s=[3.1])
        self.assertEqual((problemes, manques), ([], []))
        self.assertIn("en avance de 32 ms", mesures)

    def test_voix_prevue_avant_la_coupe_mais_entendue_apres(self):
        # Un son de 10 ms, prévu de 2,935 à 2,945 s et entendu 30 ms plus tard : rien avant 2,95 s.
        self.phrase(fort(0.01), 0.435)
        self.monter(second=5.53, image=image_a(3, 2.2))
        self.manque(
            "aucun repère de voix mesuré entre 2.000 s et 2.950 s",
            cuts_s=[2.0, 2.95],
            images_s=[1.0, 2.2, 3.0],
        )

    def test_voix_forte_qui_s_arrete_net_sur_la_coupe(self):
        # Le film est à l'heure et muet après la coupe ; seule la trace laissée par le filtre la dépasse.
        for duree, dite in ((0.3, "aucun repère de voix mesuré entre 3.000 s et la fin"), (0.4, None)):  # fmt: skip
            with self.subTest(duree=duree):
                self.phrase(fort(duree), 0.2)
                self.monter()
                if dite:
                    self.manque(dite, cuts_s=[3.0])
                else:
                    self.assertEqual(self.mesurer(cuts_s=[3.0])[:2], ([], []))

    def test_image_prevue_a_la_coupe_mais_vue_avant(self):
        self.declarer(cuts_s=[3.0])
        self.garder_reference()
        self.assertEqual(self.mesurer()[:2], ([], []))
        self.monter(image=image_a(2.965))
        dite = "aucun repère d'image mesuré entre 3.000 s et la fin"
        self.compare_non_verifie(dite)

    def test_image_prevue_avant_la_coupe_mais_vue_dessus(self):
        # L'image de la coupe appartient au segment qui commence : rien ne change entre 2 et 3 s.
        self.monter(image=image_a(3, 3.6))
        self.manque(
            "aucun repère d'image mesuré entre 2.000 s et 3.000 s",
            cuts_s=[2.0, 3.0],
            images_s=[1.0, 2.967, 3.6],
        )

    def test_image_sur_une_coupe_ecrite_a_la_milliseconde(self):
        # L'image nº 92 commence à 3,066667 s, et la coupe s'écrit 3,067 : elle est quand même après.
        self.monter(image=image_a(3.0667))
        self.assertEqual(
            self.mesurer(cuts_s=[3.067], images_s=[1.0, 3.067])[:2], ([], [])
        )
        self.manque(
            "aucun repère d'image mesuré entre 2.000 s et 3.067 s", cuts_s=[2.0, 3.067]
        )

    def test_voix_d_un_cote_retrouvee_de_l_autre(self):
        self.monter(second=5.05)
        problemes, _, _ = self.mesurer(cuts_s=[2.88])
        self.assertIn("mesuré 2.450 s, en avance de 450 ms", problemes[0])


class Canaux(Mire):
    """La mesure écoute deux canaux au plus : tout autre son échappe à ce qu'elle peut dire."""

    def disposer(self, nom, grave=None):
        """La voix à gauche et à droite, rien ailleurs, ou un grave de 80 Hz dans ce canal."""
        canaux = {"2.1": 3, "3.0": 3, "5.1": 6, "7.1": 8}[nom]
        ajout = "0.4*sin(2*PI*80*t)*between(t,2.65,2.85)"
        sons = ["val(0)", "val(0)", *["0"] * (canaux - 2)]
        if grave:
            sons[grave] = ajout
        return f"aeval=exprs='{'|'.join(sons)}':c={nom},aformat=channel_layouts={nom}"

    def test_autre_disposition_que_mono_ou_stereo(self):
        self.declarer()
        for nom, grave in (("5.1", 3), ("5.1", 4), ("7.1", 3), ("2.1", 2), ("5.1", None), ("3.0", None)):  # fmt: skip
            with self.subTest(nom=nom, grave=grave):
                self.monter(apres=self.disposer(nom, grave))
                self.manque(f"son en {nom}, seuls le mono et la stéréo sont mesurés")

    def test_grave_ajoute_au_film_et_absent_de_sa_reference(self):
        self.monter(apres=self.disposer("5.1"))
        self.garder_reference()
        self.monter(apres=self.disposer("5.1", 3), image=image_a(3, 3.6))
        self.compare_non_verifie("son en 5.1")

    def test_mono_et_stereo_acceptes(self):
        egaux = "pan=stereo|c0=c0|c1=c0"
        for nom, apres in (
            ("stéréo", egaux),
            ("stéréo à 8 kHz", f"{egaux},aresample=8000"),
            ("mono à 8 kHz", "aresample=8000"),
            ("mono à 44,1 kHz", "aresample=44100"),
        ):
            with self.subTest(nom=nom):
                self.monter(apres=apres)
                self.assertEqual(self.mesurer()[:2], ([], []))
        # Un seul canal, dont le MP4 n'écrit pas la disposition : c'est du mono.
        self.monter()
        neuf = self.atelier / "neuf.mp4"
        mires.ffmpeg("-i", str(self.film / "film.mp4"), "-c:v", "copy", "-c:a", "pcm_s16le", str(neuf))  # fmt: skip
        neuf.replace(self.film / "film.mp4")
        self.assertEqual(self.mesurer()[:2], ([], []))

    def test_piste_son_avant_la_piste_image(self):
        self.copier_pistes("-map", "0:a", "-map", "0:v")
        self.assertEqual(self.mesurer()[:2], ([], []))

    def test_disposition_que_le_film_n_ecrit_pas(self):
        livre, neuf = self.film / "film.mp4", self.atelier / "neuf.mkv"
        mires.ffmpeg("-i", str(livre), "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0",
                     "-c:a", "pcm_s16le", str(neuf))  # fmt: skip
        neuf.replace(livre)
        self.manque("son en disposition inconnue")

    def test_disposition_qui_change_en_cours_de_piste(self):
        # Stéréo à la première image, la seule que ffprobe décrit, puis 5.1 : l'AC-3 le permet.
        livre, sons = self.film / "film.mp4", []
        for nom, filtre in (
            ("un", "pan=stereo|c0=c0|c1=c0,atrim=end=2.016"),
            ("deux", f"atrim=2.016,asetpts=PTS-STARTPTS,{self.disposer('5.1')}"),
        ):
            sons.append(self.atelier / f"{nom}.ac3")
            mires.ffmpeg("-i", str(livre), "-vn", "-af", filtre, "-b:a", "448k", str(sons[-1]))  # fmt: skip
        joint, neuf = self.atelier / "joint.ac3", self.atelier / "neuf.mp4"
        joint.write_bytes(b"".join(s.read_bytes() for s in sons))
        mires.ffmpeg("-i", str(livre), "-i", str(joint), "-map", "0:v", "-map", "1:a", "-c", "copy", str(neuf))  # fmt: skip
        neuf.replace(livre)
        self.manque("synchronisation non mesurable")


class ToleranceElargie(Mire):
    """Plus d'une image de tolérance : le film jugé ne peut pas se l'accorder face à une référence."""

    def setUp(self):
        super().setUp()
        self.garder_reference()
        self.monter(second=5.58)

    def test_tolerance_elargie_puis_empreintes_recalculees(self):
        self.assertIn("en retard de 80 ms, tolérance 34 ms", self.mesurer()[0][0])
        self.declarer(tolerance_s=0.1)
        self.rattacher(self.film)
        # Limite écrite : sans référence, la recette n'a que ce dossier, entièrement récrit.
        problemes, manques, mesures = self.mesurer()
        self.assertEqual((problemes, manques), ([], []))
        self.assertIn("tolérance de 100 ms, figée avec un film rendu", mesures)
        dite = (
            "tolérance de 100 ms, plus d'une image, non figée avec le film de référence"
        )
        (self.avant / REFERENCE).unlink()
        self.compare_non_verifie(dite)
        # Ajoutée aussi à la référence, mais sans ses empreintes.
        shutil.copyfile(self.film / REFERENCE, self.avant / REFERENCE)
        self.compare_non_verifie(dite)
        # Une référence qui la déclare et la fige avec son propre film l'autorise.
        self.rattacher(self.avant)
        self.assertEqual(self.comparer()["statut"], "PASS")

    def test_reference_plus_large_que_le_film(self):
        self.declarer(tolerance_s=0.1)
        shutil.copyfile(self.film / REFERENCE, self.avant / REFERENCE)
        self.rattacher(self.avant)
        self.declarer(tolerance_s=0.034)
        self.assertIn(
            "en retard de 80 ms, tolérance 34 ms",
            " ; ".join(self.comparer()["ecarts"]),
        )
        self.declarer(tolerance_s=0.09)
        self.assertEqual(self.comparer()["statut"], "PASS")

    def test_declaration_recrite_apres_l_approbation(self):
        """REUSE_EXISTING : l'approbation d'un film couvre sa déclaration, si elle est figée avec ses entrées."""

        def approuver():
            fiche = json.loads(chemin.read_text())
            fiche["film"]["approval"] = {"status": "REVIEWED", "ref": "approbation.md"}
            chemin.write_text(json.dumps(fiche))
            empreinte = check_manifest.fiche_fingerprint(fiche)
            (self.film / "approbation.md").write_text(
                f"Film : `{fiche['film']['output_sha256']}`\n\n"
                f"Empreinte SHA-256 de la fiche : `{empreinte}`\n"
            )

        chemin = self.film / "provenance-manifest.json"
        self.rattacher(self.film)
        approuver()
        self.assertEqual(self.defauts_de_la_fiche(), [])
        self.declarer(tolerance_s=0.1)
        self.assertEqual(self.defauts_de_la_fiche(), ["pinned_media"])
        # Les empreintes recalculées se tiennent, mais plus avec le document d'approbation.
        self.rattacher(self.film)
        self.assertEqual(self.mesurer()[:2], ([], []))
        self.assertEqual(self.defauts_de_la_fiche(), ["approval"])


class RefusATort(Mire):
    """Les deux films sains que le premier correctif refusait."""

    def test_phrase_repetee_sous_un_fond_sonore(self):
        # Les deux scènes disent la même phrase, chacune à sa place ; un fond couvre la seconde.
        shutil.copyfile(self.film / "voice1.wav", self.film / "voice2.wav")
        self.base.figer()
        self.monter()
        self.acceptee()
        self.clip("fond.wav", "sine=330:r=48000:d=1,volume=2")
        self.monter(voix=(("voice1.wav", 0.5), ("voice2.wav", 5.5), ("fond.wav", 5.6)))
        self.non_verifiee("scene-2")
        self.assertNotIn("en avance", self.controle()[0]["detail"])

    def test_clip_retire_qui_sert_aussi_ailleurs(self):
        shutil.copyfile(self.film / "voice2.wav", self.film / "retiree.wav")
        self.declarer(removed_refs=["retiree.wav"])
        self.acceptee("retiree.wav : voix retirée absente")
        # La même phrase laissée une fois de trop reste refusée.
        self.monter(voix=(("voice1.wav", 0.5), ("voice2.wav", 1), ("voice2.wav", 5.5)))
        problemes, _, _ = self.mesurer()
        self.assertEqual(len(problemes), 1)
        self.assertIn("retiree.wav : voix retirée encore présente à 1.4", problemes[0])


class ControlesNonTenus(Mire):
    """Les contrôles qu'un retrait ne faisait pas échouer. La dernière fenêtre du clip : voir
    `test_derniere_syllabe_deplacee` ; l'origine des images : `test_origine_sans_texte_lisible`."""

    def test_voix_de_la_fiche_presque_muette(self):
        # À -65 dBFS, le clip et le film se ressemblent encore, mais personne n'entend la phrase.
        self.clip("voice2.wav", f"{bruit(2)},volume=0.003")
        self.base.figer()
        self.monter()
        self.manque("scene-2 : voix sans repère fiable")

    def test_voix_presque_muette_dans_le_film(self):
        self.clip("faible.wav", f"{bruit(2)},volume=0.003")
        self.monter(voix=(("voice1.wav", 0.5), ("faible.wav", 5.5)))
        self.manque("scene-2 : voix sans repère fiable")

    def test_silence_initial_compte_une_fois(self):
        mesures = {"silences": [(0.0, 0.5), (1.0, 2.0)], "duration_s": 4}
        attendus = [(0.0, 0.2), (0.2, 0.5), (1.0, 2.0)]
        self.assertEqual(recette.silences_du_film(mesures, 4, 0.2), attendus)

    def test_film_absent_ou_illisible_dans_la_recette(self):
        film = self.film / "film.mp4"
        for etat in ("illisible", "absent"):
            with self.subTest(etat=etat):
                film.write_bytes(b"rien") if etat == "illisible" else film.unlink()
                dit, _ = self.controle()
                self.assertEqual(
                    (dit["statut"], dit["detail"]),
                    ("UNVERIFIED", "film absent ou illisible"),
                )


class AttaquesVoisines(Mire):
    """Attaques cherchées par l'auteur, que le premier correctif laissait passer ou refusait à tort."""

    def test_trou_de_60_ms_dans_une_phrase(self):
        self.clip(
            "voice2.wav", "anoisesrc=r=48000:a=0.3:seed=2:d=0.95,adelay=100:all=1"
        )
        self.base.figer()
        self.monter(apres="volume=0:enable='between(t,3,3.06)'")
        self.non_verifiee("son différent des voix de la fiche : 3.0")

    def test_piste_son_qui_finit_avant_l_image(self):
        sain = self.atelier / "sain.mp4"
        shutil.copyfile(self.film / "film.mp4", sain)

        def finir(instant):
            self.copier_pistes(
                "-map",
                "0:v",
                "-map",
                "1:a",
                entrees=("-t", str(instant), "-i", str(sain)),
            )

        # Après 3,5 s il n'y avait que du silence ; à 3,1 s, la phrase est coupée au milieu.
        finir(3.5)
        self.acceptee()
        finir(3.1)
        self.manque("son différent des voix de la fiche : 3.1")

    def test_son_different_a_gauche_et_a_droite(self):
        # Une voix en opposition de phase s'annule dans le mélange, mais s'entend dans les deux oreilles.
        reste = "pan=stereo|c0=c0+c1|c1=c0-c1"
        self.clip("faible.wav", f"{bruit(9)},volume=0.3")
        livre, neuf = self.film / "film.mp4", self.atelier / "neuf.mp4"
        for nom, filtre in (
            (
                "opposition",
                f"[0:a]pan=mono|c0=c0[g];[1:a]adelay=2500:all=1,apad[d];[g][d]amerge,{reste}[s]",
            ),
            ("un seul côté", "[0:a]pan=stereo|c0=c0|c1=0*c0[s]"),
        ):
            with self.subTest(nom=nom):
                self.monter()
                mires.ffmpeg("-i", str(livre), "-i", str(self.film / "faible.wav"), "-filter_complex", filtre,
                             "-map", "0:v", "-map", "[s]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                             "-t", "4", str(neuf))  # fmt: skip
                neuf.replace(livre)
                self.manque("son différent à gauche et à droite")

    def test_plusieurs_pistes_ou_aucune(self):
        for pistes, dite in (
            (("-map", "1:a"), "2 piste(s) son"),
            (("-map", "0:v"), "2 piste(s) vidéo"),
        ):
            with self.subTest(dite=dite):
                self.monter(pistes=pistes)
                self.manque(f"{dite}, une seule attendue")
        self.copier_pistes("-an")
        self.manque("0 piste(s) son, une seule attendue")

    def test_voix_remplacee_inversee_ou_a_l_envers(self):
        envers = f"{bruit(2, 0)},areverse,adelay=400:all=1"
        for nom, voix in (
            ("autre", bruit(42)),
            ("polarité", f"{bruit(2)},volume=-1"),
            ("envers", envers),
        ):
            with self.subTest(nom=nom):
                self.clip("autre.wav", voix)
                self.monter(voix=(("voice1.wav", 0.5), ("autre.wav", 5.5)))
                self.non_verifiee("scene-2 : voix sans repère fiable")

    def test_son_etranger_dans_le_silence_d_une_phrase(self):
        # La phrase de la scène 2 commence par 0,4 s de silence, où l'on entend le début d'une autre.
        self.clip("autre.wav", bruit(42, 0))
        self.monter(
            voix=(("voice1.wav", 0.5), ("voice2.wav", 5.5), ("autre.wav", 5.45))
        )
        self.non_verifiee("son différent des voix de la fiche : 2.4")

    def test_phrase_sans_silence_a_la_fin(self):
        # Le clip s'arrête net sur un clic d'une milliseconde : ce n'est pas un défaut du film.
        voix = "if(lt(t,0.5),0.3*(2*random(0)-1),if(lt(t,1.049),0,0.3))"
        mires.ffmpeg(
            "-f",
            "lavfi",
            "-i",
            f"aevalsrc='{voix}':s=48000:d=1.05",
            str(self.film / "voice2.wav"),
        )
        self.base.figer()
        self.monter()
        self.assertEqual(self.mesurer()[:2], ([], []))


class AttaquesDejaVues(Mire):
    """Attaques de l'auteur que l'ancien code ne laissait pas passer non plus."""

    def test_film_trop_long_ou_a_une_autre_cadence(self):
        for neuf, duree in (("duration=5", 5), ("duration=4:r=25", 4)):
            with self.subTest(neuf=neuf):
                self.monter(image=IMAGE.replace("duration=4", neuf), duree=duree)
                self.assertEqual(self.controle()[1]["duree"]["statut"], "FAIL")

    def test_son_ralenti_coupe_ou_coupes_rapprochees(self):
        # 3 % de ralenti : environ 90 ms de retard à la seconde voix.
        self.monter(apres="atempo=0.97")
        self.assertIn("scene-2 : voix prévu", " ; ".join(self.mesurer()[0]))
        self.monter(apres="volume=0:enable='gte(t,3.1)'")
        self.manque("son différent des voix de la fiche : 3.1")
        self.monter()
        self.manque(
            "aucun repère de voix mesuré entre 2.000 s et 2.200 s", cuts_s=[2.0, 2.2]
        )

    def test_image_figee_apres_la_coupe(self):
        self.monter(image=f"{mires.FOND},{mires.PREMIER}")
        self.manque("0 changement(s) autour de 3.000 s")


class LimitesEcrites(Mire):
    """Films abîmés que le contrôle ne voit pas. Le README les annonce : si l'un change, le corriger aussi."""

    def test_sons_que_la_mesure_n_entend_pas(self):
        voix = (("voice1.wav", 0.5), ("voice2.wav", 5.5))
        for nom, clip, poses in (
            (
                "voix affaiblie de 20 dB",
                f"{bruit(2)},volume=0.1",
                (voix[0], ("autre.wav", 5.5)),
            ),
            (
                "reste 20 dB sous la voix",
                f"{bruit(9)},volume=0.1",
                (*voix, ("autre.wav", 5.5)),
            ),
            (
                "sifflement à 3 kHz",
                "sine=3000:r=48000:d=0.3",
                (*voix, ("autre.wav", 5.1)),
            ),
        ):
            with self.subTest(nom=nom):
                self.clip("autre.wav", clip)
                self.monter(voix=poses)
                self.assertEqual(self.mesurer()[:2], ([], []))

    def test_autre_changement_et_resultat_bien_plus_tard(self):
        tardif = mires.SECOND.replace("gte(t,3)", "gte(t,3.6)")
        self.monter(
            image=f"{mires.FOND},{mires.PREMIER},{tardif},{CARRE}:enable='gte(t,3)'"
        )
        dit, controles = self.controle()
        self.assertEqual(
            (dit["statut"], controles["gestes"]["statut"]), ("PASS", "FAIL")
        )

    def test_reperes_recrits_dans_les_deux_films(self):
        self.garder_reference()
        self.monter(image=IMAGE.replace("gte(t,3)", "gte(t,3.2)"))
        self.declarer(cuts_s=[], images_s=[1.0, 3.2])
        shutil.copyfile(self.film / REFERENCE, self.avant / REFERENCE)
        self.assertEqual(self.comparer()["statut"], "PASS")


class Bornes(Mire):
    """Écrits avec le correctif : chaque seuil, juste en deçà et juste au-delà."""

    UN = 1 / comparer_rendus.UNITE

    def mesurer_avec(self, voix=(0, 0), images=(1.0, 3.0), passages=(), **champs):
        """Le jugement seul : décalages des voix (en 48 000es de seconde) et changements d'image imposés."""
        u = comparer_rendus.unites
        verifies = [
            [(u(0.9), u(0.95), voix[0])],
            [(u(2.9), u(2.95), voix[1]), *passages],
        ]
        with (
            mock.patch.object(
                comparer_rendus, "dater", return_value=(verifies, [], [], [])
            ),
            mock.patch.object(
                comparer_rendus, "changements", return_value=list(images)
            ),
        ):
            return self.mesurer(**champs)[:2]

    def test_tolerance_de_la_voix(self):
        for ecart in (1632, -1632):
            self.assertEqual(self.mesurer_avec(voix=(0, ecart)), ([], []))
        for ecart in (1633, -1633):
            problemes, _ = self.mesurer_avec(voix=(0, ecart))
            self.assertIn("scene-2 : voix", " ; ".join(problemes))

    def test_tolerance_de_l_image(self):
        self.assertEqual(self.mesurer_avec(images=(1.0, 3.034)), ([], []))
        problemes, _ = self.mesurer_avec(images=(1.0, 3.034 + self.UN))
        self.assertIn("image : prévu 3.000 s", " ; ".join(problemes))

    def test_tolerance_entre_le_son_et_l_image(self):
        for voix, image, ensemble in (
            (-800, 832, True),
            (-801, 832, False),
            (1632, -1, False),
            (-1, 1632, False),
        ):
            with self.subTest(voix=voix, image=image):
                problemes, _ = self.mesurer_avec(
                    voix=(0, voix), images=(1.0, 3.0 + image * self.UN)
                )
                self.assertEqual(
                    "son et image séparés" in " ".join(problemes), not ensemble
                )

    def test_plus_grande_tolerance_sans_declaration_figee(self):
        self.assertEqual(self.mesurer_avec(tolerance_s=0.034), ([], []))
        _, manques = self.mesurer_avec(tolerance_s=math.nextafter(0.034, 1))
        self.assertIn("plus d'une image", " ; ".join(manques))

    def test_plus_grande_tolerance(self):
        with mock.patch.object(comparer_rendus, "figee", return_value=True):
            self.assertEqual(self.mesurer_avec(tolerance_s=0.1), ([], []))
            _, manques = self.mesurer_avec(tolerance_s=math.nextafter(0.1, 1))
        self.assertIn("tolérance hors de 0 à 0.1 s", " ; ".join(manques))

    def test_fenetre_d_un_repere_d_image(self):
        for second, compte in (
            (3.5, 2),
            (3.5 + self.UN, 1),
            (2.5, 2),
            (2.5 - self.UN, 1),
        ):
            with self.subTest(second=second):
                _, manques = self.mesurer_avec(images=(1.0, 3.0, second))
                self.assertEqual(
                    "2 changement(s) autour de 3.000 s" in " ".join(manques),
                    compte == 2,
                )
        self.assertEqual(len(self.mesurer_avec(images=(1.0, 3.5))[0]), 1)
        self.assertIn(
            "0 changement(s)", self.mesurer_avec(images=(1.0, 3.5 + self.UN))[1][0]
        )

    def test_passage_compte_dans_une_zone_s_il_y_tient_en_entier(self):
        # À 20 ms au moins de chaque coupe : 960 unités.
        u = comparer_rendus.unites
        for debut, fin, ecart, compte in (
            (u(2) + 960, u(2.1), 0, True),
            (u(2) + 959, u(2.1), 0, False),
            (u(2.7), u(2.8) - 960, 0, True),
            (u(2.7), u(2.8) - 959, 0, False),
            (u(2.02), u(2.07), -1, False),
            (u(2.02) - 1, u(2.07), 1, True),
            (u(2.73), u(2.78), 1, False),
            (u(2.73), u(2.78) + 1, -1, True),
            (u(2.8), u(2.81), -1500, True),
            (u(1.99), u(2), 1500, True),
        ):
            with self.subTest(debut=debut, fin=fin, ecart=ecart):
                _, manques = self.mesurer_avec(
                    passages=[(debut, fin, ecart)], cuts_s=[2.0, 2.8]
                )
                self.assertEqual(
                    "repère de voix mesuré entre 2.000 s et 2.800 s"
                    in " ".join(manques),
                    not compte,
                )

    def test_image_compte_la_ou_elle_est_mesuree(self):
        # Une demi-milliseconde, 24 unités, absorbe l'arrondi d'une coupe écrite à la milliseconde.
        for image, compte in ((2, True), (2 - 24 * self.UN, True), (2 - 25 * self.UN, False),
                              (2.4 - 25 * self.UN, True), (2.4 - 24 * self.UN, False)):  # fmt: skip
            with self.subTest(image=image):
                prevue = 2.01 if image < 2.2 else 2.39
                _, manques = self.mesurer_avec(
                    images=(1.0, image, 3.0),
                    images_s=[1.0, prevue, 3.0],
                    cuts_s=[2.0, 2.4],
                )
                self.assertEqual(
                    "aucun repère d'image mesuré entre 2.000 s et 2.400 s" in manques,
                    not compte,
                )

    def test_son_et_image_compares_du_meme_cote_prevu(self):
        # Voix en avance de 25 ms, image en retard de 25 ms : séparées si elles étaient prévues ensemble.
        u = comparer_rendus.unites
        # Une image prévue sur la coupe appartient au côté qui commence.
        for debut, fin, image, ensemble in (
            (u(2.75), u(2.8), 2.4, False),
            (u(2.75), u(2.8) + 1, 2.4, True),
            (u(2), u(2.05), 2.4, False),
            (u(2) - 1, u(2.05), 2.4, True),
            (u(2.75), u(2.8), 2.8, True),
        ):
            with self.subTest(debut=debut, fin=fin, image=image):
                problemes, _ = self.mesurer_avec(
                    passages=[(debut, fin, -1200)],
                    images=(1.0, image + 0.025, 3.5),
                    images_s=[1.0, image, 3.5],
                    cuts_s=[2.0, 2.8],
                )
                self.assertEqual(
                    "son et image séparés de 50 ms après 2.000 s"
                    in " ".join(problemes),
                    not ensemble,
                )

    def test_changement_d_image_sur_la_coupe(self):
        # L'image de la coupe appartient au segment qui commence.
        _, manques = self.mesurer_avec(
            images=(2.0, 3.0), images_s=[2.0, 3.0], cuts_s=[2.0]
        )
        self.assertIn("aucun repère d'image mesuré entre 0.000 s et 2.000 s", manques)
        self.assertNotIn("aucun repère d'image mesuré entre 2.000 s et la fin", manques)

    def test_tolerance_figee_avec_un_film_rendu(self):
        """La fiche rattache le MP4 à ses entrées : la déclaration doit en faire partie, intacte."""
        self.monter(second=5.58)
        self.declarer(tolerance_s=0.1)
        manque = "non figée avec un film rendu"

        self.rattacher(self.film)
        problemes, manques, mesures = self.mesurer()
        self.assertEqual((problemes, manques), ([], []))
        self.assertIn("tolérance de 100 ms, figée avec un film rendu", mesures)
        for defauts in (
            {"pins": {REFERENCE: "0" * 64}},
            {"film": {"inputs_sha256": "0" * 64}},
            {"film": {"output_sha256": "0" * 64}},
        ):
            with self.subTest(defauts=defauts):
                self.rattacher(self.film, **defauts)
                self.manque(manque)
        self.rattacher(self.film)
        self.manque(manque, tolerance_origin="Origine récrite après coup")

    def test_tolerance_figee_par_la_reference(self):
        self.garder_reference()
        self.monter(second=5.58)
        self.declarer(tolerance_s=0.1)
        shutil.copyfile(self.film / REFERENCE, self.avant / REFERENCE)
        for dossier, statut in (
            (self.avant, "PASS"),
            (self.film, "UNVERIFIED"),
            (self.film.parent, "UNVERIFIED"),
        ):
            with (
                self.subTest(statut=statut),
                mock.patch.object(
                    comparer_rendus,
                    "figee",
                    side_effect=lambda film, _, fige=dossier: film == fige,
                ),
            ):
                self.assertEqual(self.comparer()["statut"], statut)

    def test_ecart_entre_la_gauche_et_la_droite(self):
        constant = array.array("f", [0.5] * 200).tobytes()
        for audible, dite in (
            (0.25, None),
            (math.nextafter(0.25, 0), "son différent à gauche et à droite"),
        ):
            vu = None
            with (
                self.subTest(audible=audible),
                mock.patch.object(comparer_rendus, "ffmpeg", return_value=constant),
                mock.patch.object(comparer_rendus, "AUDIBLE", audible),
            ):
                try:
                    comparer_rendus.une_piste_de_chaque(self.film / "film.mp4")
                except ValueError as erreur:
                    vu = str(erreur)
                self.assertEqual(vu, dite)

    def test_voix_de_la_fiche_illisible(self):
        narration = self.base.fiche["scenes"][1]["narration"]
        sain = dict(narration)
        for champ, valeur in (
            ("audio_ref", "../voice2.wav"),
            ("audio_ref", None),
            ("start_s", True),
            ("start_s", -1),
        ):
            with self.subTest(champ=champ, valeur=valeur):
                narration |= {**sain, champ: valeur}
                (self.film / "provenance-manifest.json").write_text(
                    json.dumps(self.base.fiche)
                )
                self.manque("voix ou instant illisible dans la fiche")

    def test_voix_perdue_ou_double_annoncee(self):
        for rang, dite in (
            (1, "voix sans repère fiable"),
            (2, "voix trouvée ailleurs"),
        ):
            resultat = [[], [], [], []]
            resultat[0] = [[(0, 1, 0)], [(144000, 144001, 0)]]
            resultat[rang] = [1]
            with (
                self.subTest(dite=dite),
                mock.patch.object(comparer_rendus, "dater", return_value=resultat),
            ):
                self.assertIn(f"scene-2 : {dite}", " ; ".join(self.mesurer()[1]))

    def test_le_codage_des_mires_garde_sa_marge(self):
        # Opus puis AAC laissent plus que les films réels : au plus la moitié du seuil, soit -16 dB.
        self.monter(webm=True)
        finesse, pas = comparer_rendus.FINESSE, comparer_rendus.PAS
        bande = comparer_rendus.Bande(
            comparer_rendus.son_date(self.film / "film.mp4"), 8000
        )
        voix = [
            (
                comparer_rendus.son_date(self.film / nom, finesse),
                comparer_rendus.unites(t),
            )
            for nom, t in (("voice1.wav", 0.5), ("voice2.wav", 2.5))
        ]
        comparer_rendus.dater(bande, voix, 1632)
        mesures = [bande.reste_et_voix(rang, pas) for rang in range(0, 8000, pas)]
        pire = max(
            reste / voix for reste, voix in mesures if reste > comparer_rendus.AUDIBLE
        )
        self.assertLess(pire, comparer_rendus.RESTE / 2)


def hasard(graine, *forces):
    """Voix d'essai à 48 kHz : des valeurs de signe tiré au sort, 50 ms par force. Les sommes sont exactes."""
    tirage = random.Random(graine)
    valeurs = [
        tirage.choice((-force, force))
        for force in forces
        for _ in range(comparer_rendus.PAS)
    ]
    return [v for v in valeurs for _ in range(comparer_rendus.FINESSE)]


def film_de(longueur, *poses):
    """Son à 2 kHz : chaque voix (clip, rang, gain) posée à son rang."""
    son = [0.0] * longueur
    for clip, rang, gain in poses:
        for n, valeur in enumerate(clip[:: comparer_rendus.FINESSE], rang):
            son[n] += gain * valeur
    return son


class Mesure(unittest.TestCase):
    """Écrits avec le correctif : la recherche d'une voix, sur des sons calculés, sans FFmpeg."""

    def setUp(self):
        self.clip = hasard(1, *[0.5] * 10)

    def regler(self, **seuils):
        for nom, valeur in seuils.items():
            change = mock.patch.object(comparer_rendus, nom, valeur)
            change.start()
            self.addCleanup(change.stop)

    def bande(self, *poses, longueur=8000):
        return comparer_rendus.Bande(film_de(longueur, *poses), longueur)

    def dater(self, *poses, prevu=3000, ecart=1632, clip=None):
        """Décalages vérifiés, voix perdue ou non, voix double ou non, intervalles inexpliqués."""
        bande = self.bande(*poses)
        prevue = prevu * comparer_rendus.FINESSE
        verifies, perdues, doubles, reste = comparer_rendus.dater(
            bande, [(clip or self.clip, prevue)], ecart
        )
        return [e for _, _, e in verifies[0]], perdues, doubles, reste

    def test_morceaux_sans_trou(self):
        for longueur in (999, 1000, 1999, 2000, 2999, 3000):
            clip = [0.0] * longueur * comparer_rendus.FINESSE
            bouts = [(a, b) for _, a, b in comparer_rendus.morceaux(clip)]
            self.assertEqual(
                [x for a, b in bouts for x in range(a, b)], list(range(longueur))
            )
            self.assertTrue(all(b - a < 2000 for a, b in bouts))
            self.assertTrue(longueur < 1000 or all(b - a >= 1000 for a, b in bouts))

    def test_morceau_audible(self):
        self.regler(AUDIBLE=0.25)
        self.assertEqual(comparer_rendus.audibles(self.clip), [])
        self.regler(AUDIBLE=math.nextafter(0.25, 0))
        self.assertEqual(len(comparer_rendus.audibles(self.clip)), 1)

    def chercher(self, bande, ecart=1632):
        trouve = bande.autour(
            (self.clip, 0, 1000), 3000 * comparer_rendus.FINESSE, ecart
        )
        return trouve and trouve[0] / comparer_rendus.FINESSE

    def test_son_du_film_audible(self):
        bande = self.bande((self.clip, 3100, 1))
        self.regler(AUDIBLE=0.25)
        self.assertIsNone(self.chercher(bande))
        self.regler(AUDIBLE=math.nextafter(0.25, 0))
        self.assertEqual(self.chercher(bande), 3100)

    def test_ressemblance_exigee(self):
        bande = self.bande((self.clip, 3100, 1), (hasard(2, *[0.5] * 10), 3100, 0.5))
        note = bande.note((self.clip, 0, 1000), 3100 * comparer_rendus.FINESSE)[0]
        self.regler(RESSEMBLANCE=note)
        self.assertEqual(self.chercher(bande), 3100)
        self.regler(RESSEMBLANCE=math.nextafter(note, 2))
        self.assertIsNone(self.chercher(bande))

    def test_seconde_place_ressemblante(self):
        bande = self.bande(
            (self.clip, 2000, 1),
            (hasard(2, *[0.5] * 10), 2000, 0.5),
            (self.clip, 4000, 1),
        )
        rivale = bande.note((self.clip, 0, 1000), 2000 * comparer_rendus.FINESSE)[0]
        self.regler(RESSEMBLANCE=rivale)
        self.assertIsNone(self.chercher(bande))
        self.regler(RESSEMBLANCE=math.nextafter(rivale, 2))
        self.assertEqual(self.chercher(bande), 4000)

    def test_seconde_place_a_moins_de_la_tolerance(self):
        bande = self.bande((self.clip, 2500, 1), (self.clip, 4000, 1))
        distance = 1500 * comparer_rendus.FINESSE
        self.assertIsNotNone(self.chercher(bande, distance))
        self.assertIsNone(self.chercher(bande, distance - 1))

    def test_recherche_a_une_seconde(self):
        for rang, trouve in ((1000, True), (999, False), (5000, True), (5001, False)):
            with self.subTest(rang=rang):
                self.assertEqual(
                    self.chercher(self.bande((self.clip, rang, 1))) == rang, trouve
                )

    def test_reste_audible_et_couvert(self):
        bande = self.bande()
        bande.son = [1.0] * 500 + [4.0] * 100
        bande.reste = [0.0] * 300 + [0.25] * 100 + [0.0] * 200
        # Le reste, 1/16, est à couvrir par la voix jusqu'à 50 ms autour (1), pas par celle d'après (16).
        self.assertEqual(bande.reste_et_voix(300, 100), (0.0625, 1.0))
        bande.son = [1.0] * 300 + [0.5] * 100 + [1.0] * 100 + [4.0] * 100
        self.assertEqual(bande.reste_et_voix(300, 100), (0.0625, 1.0))
        for reste, audible, inexplique in (
            (0.0625, 0.01, False),
            (math.nextafter(0.0625, 0), 0.01, True),
            (0.01, 0.0625, False),
            (0.01, math.nextafter(0.0625, 0), True),
        ):
            with self.subTest(reste=reste, audible=audible):
                self.regler(RESTE=reste, AUDIBLE=audible)
                self.assertEqual(bande.inexplique(300, 100), inexplique)

    def test_voix_a_moins_de_50_ms_avant_ou_apres_le_reste(self):
        # Un seul échantillon de voix : il compte du premier au dernier des 50 ms, pas au-delà.
        for rang, entendue in ((199, 0.0), (200, 0.01), (499, 0.01), (500, 0.0)):
            with self.subTest(rang=rang):
                bande = self.bande()
                bande.son = [0.0] * 600
                bande.reste = [0.0] * 600
                bande.son[rang] = 1.0
                self.assertEqual(bande.reste_et_voix(300, 100), (0.0, entendue))

    def test_recherche_dans_tout_le_film_par_le_morceau_le_plus_fort(self):
        # Un morceau faible s'entend deux fois, donc ne se situe pas ; le fort est 4,1 s trop tard.
        debut, forte, fin = (
            hasard(n, *[niveau] * 10) for n, niveau in enumerate((0.15, 0.45, 0.15))
        )
        son = film_de(
            15000, (debut, 5200, 1), (fin, 7200, 1),
            (debut, 10200, 1), (forte, 11200, 1), (fin, 12200, 1),
        )  # fmt: skip
        voix = [([*debut, *forte, *fin], 2000 * comparer_rendus.FINESSE)]
        verifies, perdues, doubles, _ = comparer_rendus.dater(
            comparer_rendus.Bande(son, 15000), voix, 1632
        )
        decalages = [e / comparer_rendus.FINESSE for *_, e in verifies[0]]
        self.assertEqual((decalages, perdues, doubles), ([8200] * 30, [], []))

    def test_passage_faible_ne_date_rien(self):
        clip = hasard(1, *[0.5] * 9, 0.125)
        for audible, dates in ((1 / 64, 9), (math.nextafter(1 / 64, 0), 10)):
            with self.subTest(audible=audible):
                self.regler(AUDIBLE=audible)
                self.assertEqual(self.dater((clip, 3000, 1), clip=clip)[0], [0] * dates)

    def test_passage_entier_a_sa_place(self):
        # Un bruit étranger sous -50 dBFS : seule compte sa part dans chaque passage.
        poses = (self.clip, 3000, 1), (hasard(2, *[0.001] * 9, 0.002), 3000, 1)
        bande = self.bande(*poses)
        comparer_rendus.dater(
            bande, [(self.clip, 3000 * comparer_rendus.FINESSE)], 1632
        )
        gain = bande.note((self.clip, 0, 1000), 3000 * comparer_rendus.FINESSE)[2]
        self.assertLess(abs(gain), 1e-9)
        parts = [
            bande.reste_et_voix(rang, 100)[0] / 0.25 for rang in range(3000, 4000, 100)
        ]
        self.regler(RESTE=max(parts) * 1.01)
        self.assertEqual(len(self.dater(*poses)[0]), 10)
        self.regler(RESTE=max(parts) * 0.99)
        self.assertEqual(len(self.dater(*poses)[0]), 9)

    def test_decalage_egal_a_la_tolerance(self):
        # Sous un bruit, un passage à sa place n'est pas entier ; un passage déplacé, lui, est un défaut.
        poses = (self.clip, 3068, 1), (hasard(2, *[0.5] * 10), 3068, 0.3)
        self.assertEqual(self.dater(*poses, ecart=1632)[0], [])
        self.assertEqual(self.dater(*poses, ecart=1631)[0], [1632] * 10)

    def test_voix_ailleurs_et_encore_a_sa_place(self):
        # La moitié du volume mesuré : 0,5 pour une voix entière, 0,25 pour une voix deux fois plus basse.
        for part, gain, ecart, double in (
            (0.5, 1, 1631, True),
            (math.nextafter(0.5, 0), 1, 1631, False),
            (0.25, 0.5, 1631, True),
            (math.nextafter(0.25, 0), 0.5, 1631, False),
            (1, 1, 1632, False),
        ):
            with (
                self.subTest(part=part, gain=gain, ecart=ecart),
                mock.patch.object(comparer_rendus.Bande, "part", return_value=part),
            ):
                decalages, _, doubles, _ = self.dater(
                    (self.clip, 3068, gain), ecart=ecart
                )
                self.assertEqual(
                    (decalages, doubles), ([], [0]) if double else ([1632] * 10, [])
                )

    def test_part_d_une_voix_mesuree_autour_de_sa_place(self):
        # Une voix laissée à 30 % de son volume, 34 ms avant ou après sa place : juste à la tolérance.
        morceau, place = (self.clip, 0, 1000), 3000 * comparer_rendus.FINESSE
        for rang in (2932, 3068):
            with self.subTest(rang=rang):
                bande = self.bande((self.clip, rang, 0.3))
                self.assertAlmostEqual(
                    bande.part(morceau, place, 1632), 0.3, delta=0.01
                )
                self.assertLess(bande.part(morceau, place, 1608), 0.15)

    def test_son_pur_a_sa_place(self):
        # Il ne date rien, mais il est retranché au volume des autres voix : rien ne reste inexpliqué.
        pur = self.pur()
        bande = self.bande((self.clip, 1000, 1.4), (pur, 5000, 1.4))
        voix = [
            (clip, rang * comparer_rendus.FINESSE)
            for clip, rang in ((self.clip, 1000), (pur, 5000))
        ]
        verifies, perdues, _, reste = comparer_rendus.dater(bande, voix, 1632)
        self.assertEqual(
            (len(verifies[0]), verifies[1], perdues, reste), (10, [], [1], [])
        )

    def test_autre_son_pendant_le_silence_d_une_voix(self):
        clip = hasard(1, 0, 0, 0, *[0.5] * 7)
        try:
            resultat = self.dater(
                (clip, 3000, 1), (hasard(2, 0.25, 0.25), 3000, 1), clip=clip
            )
        except ZeroDivisionError:
            resultat = "silence cherché dans le film"
        self.assertEqual(resultat, ([0] * 7, [], [], [[3000, 3200]]))

    def pur(self):
        return [
            math.sin(math.pi * n / 8) / 2
            for n in range(1000)
            for _ in range(comparer_rendus.FINESSE)
        ]

    def test_morceau_ambigu_suit_le_plus_proche(self):
        # Un son pur ne se date pas ; il suit le morceau d'avant, lui-même en retard de 100 ms.
        # Le silence entre les deux empêche de les retrouver ensemble à la seconde recherche.
        debut, milieu = hasard(1, *[0.5] * 10), hasard(2, *[0.5] * 8, 0, 0)
        pur = self.pur()
        decalages, _, _, reste = self.dater(
            (debut, 2000, 1),
            (milieu, 3200, 1),
            (pur, 4200, 1),
            prevu=2000,
            clip=[*debut, *milieu, *pur],
        )
        self.assertEqual((decalages, reste), ([0] * 10 + [4800] * 18, []))


if __name__ == "__main__":
    unittest.main()
