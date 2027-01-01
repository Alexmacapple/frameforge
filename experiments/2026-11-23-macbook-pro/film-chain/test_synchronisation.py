"""Synchronisation du son et de l'image après une coupe, dans le MP4 livré (#126, partie A).

Le montage de l'étude nº 124, sans HyperFrames : une source de huit secondes, dont le film garde les
secondes 0 à 2, puis 5 à 7. La coupe tombe à 2 s dans le film. La voix de chaque scène est un bruit
différent, donc reconnaissable. Prévu dans le film livré : voix à 0,9 et 2,9 s, images qui changent à
1 et 3 s. Avec des paquets audio absents de 4,7 à 5,3 s, recoller sans tenir compte du trou avance la
seconde voix d'environ 0,31 s ; l'étude mesurait 0,31 à 0,32 s.

Tolérance fixée avant l'essai : 34 ms, soit une image à 30 images par seconde, arrondie à la
milliseconde supérieure. C'est le plus petit décalage que l'image puisse montrer, et l'étude nº 124
prenait déjà une image entre son et éclair. Elle vaut pour ces mires ; un film réel déclare la sienne.
"""

import contextlib
import importlib
import io
import json
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
mires = importlib.import_module("test_recette")
comparer_rendus = importlib.import_module("comparer_rendus")

TOLERANCE = 0.034
REFERENCE = "synchronisation-reference.json"
IMAGE = f"{mires.FOND},{mires.PREMIER},{mires.SECOND}"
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
               image=IMAGE, apres="anull", duree=4):  # fmt: skip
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
            "-map", "0:v", "-map", "[s]", "-t", str(duree), "-c:v", "libx264", "-preset", "ultrafast",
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


class Coupe(Mire):
    """Les quatre sources de l'étude nº 124, puis les cas voisins."""

    def test_wav_sain_accepte(self):
        self.acceptee("scene-2", "prévu 2.500 s", "tolérance 34 ms")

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
        mires.ffmpeg("-i", str(livre), "-c", "copy", "-output_ts_offset", "0.5", str(neuf))
        neuf.replace(livre)
        self.acceptee("image : prévu 3.000 s, mesuré 3.000 s")


class TroisSegments(Mire):
    """Le segment du milieu, secondes 2 à 5 de la source, est retiré avec sa voix."""

    def setUp(self):
        super().setUp()
        self.declarer(removed_refs=["retiree.wav"])

    def test_vraie_coupe_acceptee(self):
        self.acceptee("retiree.wav", "absente")

    def test_segment_retire_garde_a_la_place_du_suivant(self):
        # Durée, nombre d'images et créneaux de voix conformes, mais ce n'est pas la bonne phrase.
        self.monter(voix=(("voice1.wav", 0.5), ("retiree.wav", 5.5)))
        self.refusee("retiree.wav", "encore présente à 2.500 s")

    def test_segments_dans_le_desordre(self):
        self.monter(voix=(("voice2.wav", 0.5), ("voice1.wav", 5.5)))
        self.refusee("scene-1", "mesuré 2.500 s", "scene-2", "mesuré 0.500 s")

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

    def test_scene_retiree_de_la_fiche_mais_pas_du_film(self):
        self.monter(image=IMAGE.replace("duration=4", "duration=6"), duree=6)
        self.deja_refuse("duree", "180 images décodées au lieu de 120")


class SceneModifiee(Mire):
    """Une scène autorisée à changer reste tenue d'être synchrone."""

    def setUp(self):
        super().setUp()
        self.monter(webm=True)
        self.avant = self.film.parent / "avant"
        shutil.copytree(self.film, self.avant)

    def comparer(self, changees=("scene-2",)):
        return comparer_rendus.comparer(self.avant, self.film, changees)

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
        carre = "drawbox=x=300:y=200:w=60:h=60:color=white:t=fill:enable='gte(t,3)'"
        self.monter(webm=True, image=f"{IMAGE},{carre}")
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

    def mesurer(self, **champs):
        self.declarer(**champs)
        return comparer_rendus.synchronisation(self.film, self.film / "film.mp4")

    def manque(self, extrait, **champs):
        problemes, manques, _ = self.mesurer(**champs)
        self.assertEqual(problemes, [])
        self.assertIn(extrait, " ; ".join(manques))

    def test_film_sain_entierement_mesure(self):
        problemes, manques, mesures = self.mesurer()
        self.assertEqual((problemes, manques), ([], []))
        for attendu in ("scene-1", "scene-2", "image : prévu 1.000 s, mesuré 1.000 s"):
            self.assertIn(attendu, mesures)

    def test_declaration_inutilisable(self):
        self.manque("tolérance hors de 0 à 0.1 s", tolerance_s=0.5)
        self.manque("tolérance hors de 0 à 0.1 s", tolerance_s=0)
        self.manque("instant ou tolérance illisible", tolerance_s="34 ms")
        self.manque("instant ou tolérance illisible", tolerance_s=TOLERANCE, cuts_s=[-1])
        self.manque("origine", cuts_s=[2.0], tolerance_origin=" ")
        del self.reference["tolerance_s"]
        self.manque("champ absent 'tolerance_s'")

    def test_coupe_oubliee_dans_la_declaration(self):
        # L'image de la scène 2 est en retard ; ni la coupe ni son repère ne sont déclarés.
        tardive = mires.SECOND.replace("gte(t,3)", "gte(t,3.2)")
        self.monter(image=f"{mires.FOND},{mires.PREMIER},{tardive}")
        self.manque("aucun repère d'image mesuré entre 2.500 s et la fin", cuts_s=[], images_s=[1.0])

    def test_repere_d_image_sans_changement_ou_ambigu(self):
        self.manque("0 changement(s) autour de 2.000 s", images_s=[1.0, 2.0, 3.0])
        double = "drawbox=x=300:y=200:w=60:h=60:color=white:t=fill:enable='gte(t,3.3)'"
        self.monter(image=f"{IMAGE},{double}")
        self.manque("2 changement(s) autour de 3.000 s", images_s=[1.0, 3.0])

    def test_voix_retiree_presente_deux_fois(self):
        voix = (("voice1.wav", 0.1), ("retiree.wav", 0.75), ("voice2.wav", 5.1), ("retiree.wav", 5.75))
        self.monter(voix=voix)
        problemes, _, _ = self.mesurer(removed_refs=["retiree.wav"])
        self.assertIn("retiree.wav : voix retirée encore présente", " ; ".join(problemes))

    def test_mouvement_commence_avant_le_repere_d_image(self):
        # Film sain : l'image change bien à 3 s, mais elle bougeait déjà depuis 2,8 s.
        bouge = "drawbox=x=300:y=200:w=60:h=60:color=white:t=fill:enable='between(t,2.8,3.2)*mod(n,2)'"
        self.monter(image=f"{IMAGE},{bouge}")
        self.manque("mouvement déjà commencé autour de 3.000 s")

    def test_coupe_sans_voix_apres_elle(self):
        self.manque("aucun repère de voix mesuré entre 3.800", cuts_s=[2.0, 3.8])

    def test_clip_absent_ou_muet(self):
        (self.film / "retiree.wav").unlink()
        self.manque("retiree.wav : voix retirée illisible", removed_refs=["retiree.wav"])
        (self.film / "voice2.wav").unlink()
        self.manque("scene-2 : voix sans repère fiable à aucun instant", removed_refs=[])

    def test_images_et_horodatages_en_nombre_different(self):
        instants = comparer_rendus.instants_des_images(self.film / "film.mp4")
        with mock.patch.object(
            comparer_rendus, "instants_des_images", return_value=instants[:-1]
        ):
            self.manque("images et horodatages en nombre différent")

    def test_film_illisible(self):
        (self.film / "film.mp4").write_bytes(b"rien")
        self.manque("synchronisation non mesurable")


if __name__ == "__main__":
    unittest.main()
