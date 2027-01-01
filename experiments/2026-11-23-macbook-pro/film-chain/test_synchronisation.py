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
"""

import array
import contextlib
import hashlib
import importlib
import io
import json
import math
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
mires = importlib.import_module("test_recette")
recette = mires.recette
comparer_rendus = importlib.import_module("comparer_rendus")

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


class Mire(unittest.TestCase):
    def setUp(self):
        # Le film d'essai de la recette : même fiche, mêmes gestes ; seules les voix changent.
        self.base = mires.RecetteTests()
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)
        self.film = self.base.film
        self.atelier = self.film.parent / "atelier"
        self.atelier.mkdir()
        for rang in (1, 2):
            self.clip(f"voice{rang}.wav", bruit(rang))
        self.clip("retiree.wav", bruit(9))
        self.base.figer()
        self.reference = {
            "version": 1,
            "tolerance_s": TOLERANCE,
            "tolerance_origin": "une image à 30 images par seconde",
            "cuts_s": [2.0],
            "images_s": [1.0, 3.0],
            "images_origin": "montage écrit de la mire",
            "removed_refs": [],
        }
        self.declarer()
        self.monter()

    def clip(self, nom, voix):
        mires.ffmpeg("-f", "lavfi", "-i", f"{voix},apad=whole_dur=1.2", "-t", "1.2",
                     str(self.film / nom))  # fmt: skip

    def declarer(self, **champs):
        self.reference.update(champs)
        (self.film / REFERENCE).write_text(json.dumps(self.reference))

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


def teinte(media, instant, x, y):
    """Couleur d'un point de l'image, lue directement dans le MP4."""
    brut = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-ss", str(instant), "-i", str(media), "-frames:v", "1", "-vf",
         f"crop=2:2:{x}:{y},format=rgb24", "-f", "rawvideo", "-"]
    )  # fmt: skip
    return tuple(round(c / 255) for c in brut[:3])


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
    """Source de huit secondes en trois segments ; celui du milieu, secondes 2 à 5, est retiré.

    Chaque segment a sa voix, sa bande de sous-titre incrustée (rouge, verte, bleue) et son sous-titre.
    La bande tient lieu de texte à l'écran : elle se lit sans police ni reconnaissance de caractères.
    """

    SEGMENTS = ((0, 2, "red"), (2, 5, "lime"), (5, 8, "blue"))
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
            "-f", "lavfi", "-i", ",".join((mires.FOND.replace("duration=4", "duration=8"), bandes, *gestes)),
            "-i", str(son), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast",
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
        rouge, vert, bleu = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        self.assertEqual(
            [teinte(source, t, *self.BANDE) for t in (1.5, 3.5, 6.5)],
            [rouge, vert, bleu],
        )
        self.assertEqual(
            [teinte(film, t, *self.BANDE) for t in (0.1, 1.9, 2.1, 3.9)],
            [rouge, rouge, bleu, bleu],
        )
        voix = [self.film / nom for nom in ("voice1.wav", "retiree.wav", "voice2.wav")]
        for clip, instant in zip(voix, (0.5, 3, 5.5)):
            self.assertAlmostEqual(part_de_voix(source, clip, instant), 1, delta=0.05)
        for clip, attendue in zip(voix, ((1, 0), (0, 0), (0, 1))):
            for instant, part in zip((0.5, 2.5), attendue):
                self.assertAlmostEqual(
                    part_de_voix(film, clip, instant), part, delta=0.05
                )
        # Le sous-titre du milieu part avec son segment ; celui d'après recule de trois secondes.
        complets = (
            (0.5, 1.8, "Phrase numéro 1."),
            (3, 4.2, "Segment retiré."),
            (5.5, 6.8, "Phrase numéro 2."),
        )
        gardes = [
            (a, b, t) if b <= 2 else (a - 3, b - 3, t)
            for a, b, t in complets
            if b <= 2 or a >= 5
        ]
        livres = comparer_rendus.cues((self.film / "captions.srt").read_text())
        self.assertEqual([(round(a, 3), round(b, 3), t) for a, b, t in livres],
                         [(round(a, 3), round(b, 3), t) for a, b, t in gardes])  # fmt: skip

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
                None,
                "",
                {},
                [None],
                [""],
                [" "],
                ["../voice1.wav"],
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


if __name__ == "__main__":
    unittest.main()
