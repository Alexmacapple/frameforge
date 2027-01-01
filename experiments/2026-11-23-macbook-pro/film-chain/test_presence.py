"""Présence des éléments prévus dans chaque image du film, et abandon de couche du moteur (#126).

Mires de quatre secondes, 640 × 360, 30 images par seconde, fond fixe. Deux sous-titres incrustés,
aux fenêtres de la fiche : images 15 à 53 et 75 à 113. Une couche jaune « pont » est prévue de 1 s
incluse à 2 s exclue, images 30 à 59. Les images sont numérotées à partir de zéro.

Le repère de chaque élément est une image dessinée à part, jamais tirée du film jugé, avec sa
jumelle sans l'élément. Bornes et seuils fixés avant l'essai, repris de comparer_rendus.py :
- une image compte si son instant n/30 est dans la fenêtre, début compris, fin exclue ; aucune
  image de grâce, puisqu'une seule image perdue est déjà le défaut cherché ;
- une case (96 × 54 par image) est perdue au-delà de 16 sur 255 d'écart moyen : un réencodage fort
  donne 12 au plus, l'effacement d'un trait de ces mires plus de 60.
Ces seuils valent pour la présence sur un fond fixe, pas pour la lisibilité.
"""

import contextlib
import hashlib
import importlib
import io
import json
import re
import subprocess
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
mires = importlib.import_module("test_recette")
rendu = importlib.import_module("test_rendu_garde")
witness = importlib.import_module("witness_reference")
content = witness.content_check
build = importlib.import_module("build_from_fiche")

BANDE = "drawbox=x=0:y=300:w=640:h=60:color=0x111111:t=fill"
PONT = "drawbox=x=280:y=120:w=80:h=80:color=yellow:t=fill"
COIN = "drawbox=x=0:y=0:w=80:h=40:color=black:t=fill"
# Message réel de HyperFrames 0.8.33, relevé pendant l'étude #124 ; le moteur sort avec le code 0.
ABANDON = (
    "[WARN] DOM layer decode/blit failed; skipping overlay for transition scene "
    '{"renderJobId":"essai","frameIndex":45,"sceneIds":["scene-b"],'
    '"error":"decodePng: not a PNG file"}'
)
# Dernier point de contrôle d'un rendu réussi, forme relevée dans ff10-targeted-resume/resumed-render.log.
FIN = (
    '[INFO] [Render:trace] {"renderJobId":"essai","phase":"pipeline","status":"checkpoint",'
    '"elapsedMs":14136,"message":"artifact validated","totalElapsedMs":14131}'
)


def texte(rang):
    """Sous-titre de la mire : une bande opaque et des traits clairs, différents pour chacun."""
    pas = 16 + 8 * rang
    traits = [
        f"drawbox=x={x}:y=316:w=8:h=28:color=white:t=fill"
        for x in range(160, 480, pas)
    ]
    return [BANDE, *traits]


def pendant(filtres, images):
    return [f"{filtre}:enable='{images}'" for filtre in filtres]


def entre(debut, fin, sauf=None):
    """Images debut à fin comprises, moins celles de « sauf »."""
    dedans = f"between(n,{debut},{fin})"
    return f"{dedans}*not({sauf})" if sauf else dedans


def image(premier=None, second=None, pont=None, apres=()):
    """Film de la mire ; chaque argument retire à un élément les images qu'il désigne."""
    return ",".join(
        [
            mires.FOND,
            mires.PREMIER,
            mires.SECOND,
            *pendant([PONT], entre(30, 59, pont)),
            *pendant(texte(1), entre(15, 53, premier)),
            *pendant(texte(2), entre(75, 113, second)),
            *apres,
        ]
    )


class Mire(unittest.TestCase):
    def setUp(self):
        # Le film d'essai de la recette : même fiche, mêmes gestes, mêmes voix.
        self.base = mires.RecetteTests()
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)
        self.film = self.base.film
        self.reperes = [
            self.repere("form-capture", [], [COIN]),
            self.repere("caption1", texte(1), []),
            self.repere("caption2", texte(2), []),
            self.repere("pont", [PONT], [], scene_id="scene-1", start_s=1, end_s=2),
        ]
        self.declarer()
        self.livrer()

    def dessiner(self, nom, filtres):
        cible = self.film / "reperes" / nom
        cible.parent.mkdir(exist_ok=True)
        mires.ffmpeg(
            "-f", "lavfi", "-i", ",".join([mires.FOND, *filtres]), "-frames:v", "1",
            str(cible),
        )  # fmt: skip
        return f"reperes/{nom}", hashlib.sha256(cible.read_bytes()).hexdigest()

    def repere(self, element, avec, sans, nom=None, **champs):
        nom = nom or element
        ref, empreinte = self.dessiner(f"{nom}.png", avec)
        sans_ref, sans_empreinte = self.dessiner(f"{nom}-sans.png", sans)
        return {
            "element": element,
            "image_ref": ref,
            "image_sha256": empreinte,
            "without_ref": sans_ref,
            "without_sha256": sans_empreinte,
            "fixed_background": True,
            "origin": "mire dessinée par FFmpeg, sans lire le film",
            **champs,
        }

    def declarer(self):
        (self.film / "presence-reference.json").write_text(
            json.dumps({"version": 1, "elements": self.reperes})
        )

    def livrer(self, **options):
        self.base.livrer(image(**options))

    def referencer(self, *options):
        """Première référence, par la commande : résultat et existence du fichier écrit."""
        fait = subprocess.run(
            [sys.executable, "-B", str(CHAIN / "witness_reference.py"), str(self.film),
             "--from", str(self.film / "film.mp4"), *options],
            check=False, capture_output=True, text=True,
        )  # fmt: skip
        self.assertTrue(fait.stdout, fait.stderr)
        ecrite = (self.film / "output-reference.json").exists()
        return fait.returncode, json.loads(fait.stdout), ecrite

    def reference_refusee(self, *extraits, options=()):
        code, dit, ecrite = self.referencer(*options)
        self.assertEqual((code, dit["status"], ecrite), (2, "BLOCKED", False), dit)
        for extrait in extraits:
            self.assertIn(extrait, dit["reason"])

    def recette_refusee(self, *extraits):
        rapport, controles = self.base.lancer()
        self.assertEqual(rapport["statut"], "FAIL", rapport)
        self.assertEqual(controles["presence"]["statut"], "FAIL")
        # Aucun autre contrôle ne voyait ce défaut.
        echecs = [n for n, c in controles.items() if c["statut"] == "FAIL"]
        self.assertEqual(echecs, ["presence"])
        for extrait in extraits:
            self.assertIn(extrait, controles["presence"]["detail"])


class PremiereReference(Mire):
    def test_temoin_sain_accepte(self):
        code, dit, ecrite = self.referencer()
        self.assertEqual((code, ecrite), (0, True), dit)

    def test_couche_absente_une_seule_image_refusee(self):
        self.livrer(pont="eq(n,45)")
        self.reference_refusee("scene-1", "pont", "image 45 (1.500 s)")

    def test_couche_absente_de_tout_le_film_refusee(self):
        self.livrer(pont="1")
        self.reference_refusee("scene-1", "pont", "images 30 à 59 (1.000 à 1.967 s)")

    def test_sous_titre_absent_une_seule_image_refuse(self):
        self.livrer(premier="eq(n,20)")
        self.reference_refusee("scene-1", "caption1", "image 20 (0.667 s)")

    def test_import_sans_journal_ni_repere_non_verifie(self):
        (self.film / "presence-reference.json").unlink()
        code, dit, ecrite = self.referencer()
        self.assertEqual((code, ecrite), (0, True), dit)
        self.assertEqual(dit["status"], "UNVERIFIED")
        manques = " ".join(dit["unverified"])
        for attendu in ("form-capture", "caption1", "caption2", "journal"):
            self.assertIn(attendu, manques)

    def test_temoin_trop_court_refuse_meme_sans_repere(self):
        (self.film / "presence-reference.json").unlink()
        self.base.livrer(image(), mires.VOIX, "-t", "3.5")
        self.reference_refusee("témoin de 3.5", "fiche de 4 s")

    def test_film_deja_rendu_garde_sa_reference(self):
        self.base.fiche["film"]["output_sha256"] = "0" * 64
        self.base.figer()
        self.reference_refusee("fiche d'un film déjà rendu")

    def test_journal_fourni_avec_l_import(self):
        journal = self.film / "moteur.txt"
        option = ("--journal", str(journal))
        journal.write_text(f"debut\n{ABANDON}\nartifact validated\n")
        self.reference_refusee("scene-b", "image 45 (1.500 s)", options=option)
        # Un journal interrompu ne dit pas ce que la suite du rendu a perdu.
        journal.write_text("debut\n")
        _, dit, _ = self.referencer(*option)
        self.assertEqual(
            (dit["status"], dit["unverified"]),
            ("UNVERIFIED", ["abandon de couche : journal sans fin de rendu"]),
        )
        journal.write_text('[INFO] {"message":"artifact validated"}\n')
        code, dit, _ = self.referencer(*option)
        self.assertEqual((code, dit["status"], dit["unverified"]), (0, "PASS", []))

    def test_journal_sans_import_refuse(self):
        fait = subprocess.run(
            [sys.executable, "-B", str(CHAIN / "witness_reference.py"), str(self.film),
             "--journal", "moteur.txt"],
            check=False, capture_output=True, text=True,
        )  # fmt: skip
        self.assertEqual(fait.returncode, 2)
        self.assertIn("qu'avec --from", fait.stdout)


class Perimetre(Mire):
    """Une mesure impossible n'est ni un succès ni une disparition."""

    def presence(self):
        self.declarer()
        return content.presence(self.film, self.film / "film.mp4")

    def test_film_sain_entierement_mesure(self):
        perdus, manques, mesure = self.presence()
        self.assertEqual((perdus, manques), ([], []))
        self.assertIn("scene-1, caption1 images 15 à 53 (0.500 à 1.767 s)", mesure)

    def test_repere_inutilisable_non_verifie(self):
        # Le sous-titre manque vraiment : seul un repère valable permet de l'affirmer.
        self.livrer(premier="1")
        bon = self.reperes[1]
        plat, empreinte = self.dessiner("plat.png", [])
        (self.film / "texte.png").write_text("pas une image")
        for change, raison in (
            ({"fixed_background": False}, "fond mobile"),
            ({"origin": " "}, "origine du repère non déclarée"),
            ({"image_sha256": "0" * 64}, "a changé depuis sa déclaration"),
            ({"image_ref": "texte.png"}, "n'est pas une image PNG"),
            ({"image_ref": "film.mp4"}, "n'est pas une image PNG"),
            ({"image_ref": "absent.png"}, "absent.png"),
            ({"image_ref": plat, "image_sha256": empreinte}, "ne distingue pas"),
            ({"start_s": 1, "end_s": 1}, "fenêtre vide"),
            ({"start_s": -1}, "fenêtre vide ou négative"),
            ({"end_s": float("inf")}, "repère inutilisable"),
            ({"start_s": "1"}, "repère inutilisable"),
        ):
            with self.subTest(change=change):
                self.reperes[1] = {**bon, **change}
                perdus, manques, _ = self.presence()
                self.assertEqual(perdus, [])
                self.assertEqual(len(manques), 2, manques)
                self.assertIn(raison, manques[0])
                self.assertIn("caption1 : sans repère, images 15 à 53", manques[1])
        self.reperes[1] = bon
        self.assertEqual(len(self.presence()[0]), 1)

    def test_repere_d_une_autre_taille_non_verifie(self):
        cible = self.film / "petit.png"
        mires.ffmpeg("-f", "lavfi", "-i", "color=white:s=64x36", "-frames:v", "1",
                     str(cible))  # fmt: skip
        self.reperes[1]["image_ref"] = "petit.png"
        self.reperes[1]["image_sha256"] = hashlib.sha256(cible.read_bytes()).hexdigest()
        perdus, manques, _ = self.presence()
        self.assertEqual((perdus, len(manques)), ([], 2))

    def test_couche_declaree_sans_scene_ou_sans_fenetre(self):
        for champ in ("scene_id", "start_s", "end_s"):
            with self.subTest(champ=champ):
                incomplet = {k: v for k, v in self.reperes[3].items() if k != champ}
                self.reperes, garde = [*self.reperes[:3], incomplet], self.reperes
                perdus, manques, _ = self.presence()
                self.reperes = garde
                self.assertEqual((perdus, len(manques)), ([], 1))
                self.assertIn("pont : repère inutilisable", manques[0])

    def test_reperes_ou_fiche_illisibles(self):
        for texte_lu in ("{", "[]", '{"elements": ["caption1"]}', '{"elements": 1}'):
            with self.subTest(texte=texte_lu):
                (self.film / "presence-reference.json").write_text(texte_lu)
                perdus, manques, _ = content.presence(
                    self.film, self.film / "film.mp4"
                )
                self.assertEqual((perdus, len(manques)), ([], 1))
                self.assertIn("présence non mesurable", manques[0])
        (self.film / "provenance-manifest.json").write_text('{"film": {}, "scenes": []}')
        self.assertIn("illisibles dans la fiche", self.presence()[1][0])

    def test_cadence_irreguliere_non_verifiee(self):
        retard = r",settb=1/15360,setpts=(N+0.5*eq(N\,60))*512"
        self.base.livrer(image() + retard, mires.VOIX, "-fps_mode", "passthrough",
                         "-enc_time_base", "1/15360")  # fmt: skip
        perdus, manques, _ = self.presence()
        self.assertEqual(perdus, [])
        self.assertIn("cadence constante", manques[0])

    def test_film_trop_court(self):
        self.base.livrer(image(), mires.VOIX, "-t", "3.5")
        perdus = self.presence()[0]
        self.assertIn("scene-2, caption2", " ".join(perdus))
        self.assertIn("images 105 à 113", " ".join(perdus))

    def test_fondu_prevu_n_est_pas_une_disparition(self):
        # Le sous-titre monte en opacité sur les images 15 à 20, puis reste plein.
        def voile(n):
            return [f.replace(":t=fill", f"@0.{n - 14}:t=fill") for f in texte(1)]

        montee = [f for n in range(15, 21) for f in pendant(voile(n), f"eq(n,{n})")]
        self.livrer(premier="between(n,15,20)", apres=montee)
        self.reperes[1]["start_s"] = 0.7
        perdus, manques, _ = self.presence()
        self.assertEqual(perdus, [])
        self.assertEqual(
            manques,
            ["scene-1, caption1 : sans repère, images 15 à 20 (0.500 à 0.667 s)"],
        )
        # Un repère par image du fondu : la montée prévue est elle aussi vérifiée.
        for n in range(17, 21):
            self.reperes.append(
                self.repere("caption1", voile(n), [], nom=f"fondu{n}",
                            start_s=n / 30, end_s=(n + 1) / 30)
            )  # fmt: skip
        perdus, manques, _ = self.presence()
        self.assertEqual(perdus, [])
        self.assertIn("images 15 à 16", manques[0])

    def test_chaque_element_affiche_par_la_composition_est_attendu(self):
        vues = set()
        for chemin in sorted(CHAIN.parent.glob("**/provenance-manifest.json")):
            fiche = json.loads(chemin.read_text())
            if mires.recette.check_manifest.schema_problems(fiche):
                continue
            vues.add(fiche["manifest_version"])
            affiches = {
                nom: (float(debut), float(debut) + float(duree))
                for nom, debut, duree in re.findall(
                    r'id="(\S+)" class="clip".*? data-start="(\S+)" data-duration="(\S+)"',
                    build.composition(fiche),
                )
            }
            attendus = content.expected_elements(fiche)
            with self.subTest(film=chemin.parent.name):
                self.assertEqual(set(attendus), set(affiches))
                for nom, (_, debut, fin) in attendus.items():
                    self.assertAlmostEqual(debut, affiches[nom][0], delta=1e-9)
                    self.assertAlmostEqual(fin, affiches[nom][1], delta=1e-9)
        self.assertGreaterEqual(vues, {1, 2, 3})


class FilmLivre(Mire):
    def test_film_sain_sans_echec(self):
        rapport, _ = self.base.lancer()
        echecs = [c for c in rapport["controles"] if c["statut"] == "FAIL"]
        self.assertEqual(echecs, [])

    def test_disparition_d_une_image_entre_deux_releves(self):
        # Image 20, à 0,667 s : entre les relevés de 0,65 et 0,70 s d'un contrôle tous les 50 ms.
        self.livrer(premier="eq(n,20)")
        self.recette_refusee("scene-1", "caption1", "image 20 (0.667 s)")

    def test_disparition_longue(self):
        self.livrer(second="between(n,85,99)")
        self.recette_refusee("scene-2", "caption2", "images 85 à 99 (2.833 à 3.300 s)")

    def test_premiere_et_derniere_images_de_la_fenetre(self):
        self.livrer(premier="eq(n,15)", second="eq(n,113)")
        self.recette_refusee("image 15 (0.500 s)", "image 113 (3.767 s)")

    def test_recouvrement_par_un_element_opaque(self):
        for couleur in ("0x111111", "white", "0x336699"):
            with self.subTest(couleur=couleur):
                cache = f"drawbox=x=100:y=300:w=440:h=60:color={couleur}:t=fill"
                self.livrer(apres=pendant([cache], "between(n,30,44)"))
                self.recette_refusee("caption1", "images 30 à 44 (1.000 à 1.467 s)")

    def test_recouvrement_d_un_seul_trait(self):
        cache = "drawbox=x=184:y=300:w=12:h=60:color=0x111111:t=fill"
        self.livrer(apres=pendant([cache], "eq(n,20)"))
        self.recette_refusee("caption1", "image 20 (0.667 s)")

    def test_alteration_apres_export(self):
        sain = self.film / "film.mp4"
        export = self.film.parent / "export.mp4"
        sain.rename(export)
        mires.ffmpeg(
            "-i", str(export), "-vf", f"{BANDE}:enable='eq(n,100)'", "-c:v", "libx264",
            "-qp", "0", "-pix_fmt", "yuv420p", "-c:a", "copy", str(sain),
        )  # fmt: skip
        self.recette_refusee("scene-2", "caption2", "image 100 (3.333 s)")

    def test_film_sans_repere_non_verifie(self):
        (self.film / "presence-reference.json").unlink()
        rapport, controles = self.base.lancer()
        self.assertIn("presence", controles)
        self.assertEqual(controles["presence"]["statut"], "UNVERIFIED")
        self.assertEqual(rapport["statut"], "UNVERIFIED")


class SecondeRelecture(Mire):
    """Films abîmés acceptés et films sains refusés, relevés par la relecture du 1er janvier 2027."""

    def juger(self, *options):
        """Statut de la présence seule, puis de la commande qui écrit la référence."""
        self.declarer()
        perdus, manques, _ = content.presence(self.film, self.film / "film.mp4")
        (self.film / "output-reference.json").unlink(missing_ok=True)
        code, dit, ecrite = self.referencer(*options)
        return perdus, manques, (code, dit["status"], ecrite), dit

    def refuser(self, *extraits):
        perdus, _, commande, dit = self.juger()
        self.assertEqual(commande, (2, "BLOCKED", False), dit)
        self.assertEqual(len(perdus), 1, perdus)
        for extrait in extraits:
            self.assertIn(extrait, perdus[0])

    def accepter(self):
        perdus, manques, commande, dit = self.juger()
        self.assertEqual((perdus, manques), ([], []))
        self.assertEqual(commande[2], True, dit)

    def traits_bleus(self, perdus=None):
        """Sous-titre dont les traits ont exactement la couleur du fond, sur une bande sombre."""
        traits = [
            f"drawbox=x={x}:y=320:w=20:h=20:color=0x336699:t=fill"
            for x in range(160, 480, 40)
        ]
        self.reperes[1] = self.repere("caption1", [BANDE, *traits], [], nom="bleu")
        self.livrer(
            premier="1",
            apres=[
                *pendant([BANDE], entre(15, 53)),
                *pendant(traits, entre(15, 53, perdus)),
            ],
        )

    def test_traits_de_la_couleur_du_fond_presents(self):
        self.traits_bleus()
        self.accepter()

    def test_traits_de_la_couleur_du_fond_perdus_une_image(self):
        self.traits_bleus("eq(n,37)")
        self.refuser("scene-1, caption1", "perdu image 37 (1.233 s)")

    def test_traits_de_la_couleur_du_fond_perdus_partout(self):
        self.traits_bleus("1")
        self.refuser("scene-1, caption1", "perdu images 15 à 53")

    def test_couche_d_une_autre_couleur(self):
        # Chaque couple ne diffère que par des composantes où la couche voulue vaut le fond.
        for voulue, livree in (
            ("0xff6699", "0xff0000"),
            ("0x33ff99", "0x00ff00"),
            ("0x3366ff", "0x0000ff"),
        ):
            pont = [PONT.replace("yellow", voulue)]
            self.reperes[3] = self.repere(
                "pont", pont, [], scene_id="scene-1", start_s=1, end_s=2
            )
            with self.subTest(voulue=voulue, livree="la même"):
                self.livrer(pont="1", apres=pendant(pont, entre(30, 59)))
                self.accepter()
            with self.subTest(voulue=voulue, livree=livree):
                autre = [PONT.replace("yellow", livree)]
                self.livrer(pont="1", apres=pendant(autre, entre(30, 59)))
                self.refuser("scene-1, pont", "perdu images 30 à 59")

    def test_film_a_une_autre_cadence(self):
        # Le rang d'une image ne vaut un instant qu'à la cadence pour laquelle la fenêtre est prévue.
        for cadence in (31, 25, 60):
            with self.subTest(cadence=cadence):
                self.base.livrer(image().replace("rate=30", f"rate={cadence}"))
                perdus, manques, commande, _ = self.juger()
                self.assertEqual(perdus, [])
                self.assertIn(f"film à {cadence} images par seconde", " ".join(manques))
                self.assertEqual(commande, (2, "BLOCKED", False))
                controles = self.base.lancer()[1]
                self.assertEqual(controles["presence"]["statut"], "UNVERIFIED")

    def test_origine_du_repere_absente_ou_vide(self):
        bon = self.reperes[1]
        for origine in (None, "", "  ", [], 0, False):
            with self.subTest(origine=origine):
                self.reperes[1] = {**bon, "origin": origine}
                perdus, manques, _, dit = self.juger()
                self.assertEqual((perdus, dit["status"]), ([], "UNVERIFIED"))
                self.assertIn("origine du repère non déclarée", " ".join(manques))
        self.reperes[1] = {k: v for k, v in bon.items() if k != "origin"}
        self.assertIn("champ absent 'origin'", " ".join(self.juger()[1]))

    def test_champ_exige_vide_ou_d_un_autre_type(self):
        # « null » converti en texte devient « None » : ce n'est pas une déclaration.
        bon = self.reperes[3]
        for champ, valeurs in (
            ("element", (None, "", " ", 3, [])),
            ("scene_id", (None, "", " ", 3, [])),
            ("start_s", (None, True, "1")),
            ("end_s", (None, True, "2")),
            ("fixed_background", (None, 1, "true")),
            ("image_ref", (None, "", 3)),
            ("without_ref", (None, "", 3)),
            ("image_sha256", (None, "", True)),
            ("without_sha256", (None, "", True)),
        ):
            for valeur in valeurs:
                with self.subTest(champ=champ, valeur=valeur):
                    change = {champ: valeur}
                    # Une fin à « vrai », lue 1, resterait sinon après le début.
                    if champ == "end_s":
                        change["start_s"] = 0.5
                    # Seul repère déclaré : les trois éléments de la fiche restent sans preuve.
                    self.reperes = [{**bon, **change}]
                    self.declarer()
                    perdus, manques, _ = content.presence(
                        self.film, self.film / "film.mp4"
                    )
                    self.assertEqual((perdus, len(manques)), ([], 4))
                    self.assertIn("repère inutilisable", manques[0])

    def test_journal_qui_ne_finit_pas_par_un_succes(self):
        journal = self.film / "moteur.txt"
        suivant = '[INFO] [Render] Pipeline started {"renderJobId":"suivant"}'
        for lignes in (
            "[ERROR] no artifact validated: render aborted",
            '[INFO] [Render:trace] {"message":"no artifact validated"}',
            '[ERROR] [Render:trace] {"message":"artifact validated"}',
            FIN[:-10],
            f"{FIN}\n[ERROR] render aborted",
            f"{FIN}\n{suivant}",
        ):
            with self.subTest(lignes=lignes):
                journal.write_text(f"debut\n{lignes}\n")
                _, _, commande, dit = self.juger("--journal", str(journal))
                self.assertEqual(commande, (0, "UNVERIFIED", True))
                self.assertEqual(
                    dit["unverified"], ["abandon de couche : journal sans fin de rendu"]
                )

    def test_journal_sain_qui_cite_un_fichier_au_nom_trompeur(self):
        journal = self.film / "moteur.txt"
        for lignes in (
            FIN.replace('"phase"', '"path":"skipping overlay.mp4","phase"'),
            f"[INFO] [Render] Output: media/skipping overlay.mp4\n{FIN}",
            f"[INFO] [Render] Output: media/skipping overlay\n{FIN}",
            f"\x1b[?25h{FIN}\n  media/skipping overlay.mp4\n  574.0 KB",
            f"\udcff octet illisible\n{FIN}",
        ):
            with self.subTest(lignes=lignes):
                journal.write_text(lignes, errors="surrogateescape")
                _, _, commande, dit = self.juger("--journal", str(journal))
                self.assertEqual(commande, (0, "PASS", True), dit)

    def test_journaux_reels_du_moteur(self):
        # Deux vrais rendus de HyperFrames 0.8.33, versionnés : l'un interrompu, l'autre mené au bout.
        dossier = CHAIN.parent / "ff10-targeted-resume"
        self.assertEqual(witness.journal_gaps(dossier / "resumed-render.log"), [])
        self.assertEqual(
            witness.journal_gaps(dossier / "interrupted-render.log"),
            ["abandon de couche : journal sans fin de rendu"],
        )

    def test_part_de_l_image_mesuree_annoncee(self):
        # La bande fait 60 lignes sur 360 : 9 rangées de cases sur 54, soit 17 %.
        self.declarer()
        mesure = content.presence(self.film, self.film / "film.mp4")[2]
        self.assertRegex(mesure, r"caption1 images 15 à 53 [^;]*, zone de 17 % de l'image")

    def sous_titre(self, debut, fin):
        self.base.fiche["scenes"][0]["caption"] = {"start_s": debut, "end_s": fin}
        self.base.figer()

    def test_fenetre_arrondie_comme_la_composition(self):
        # La composition écrit 0.5 et 1.3 : le sous-titre quitte l'écran à 1,800 s, image 54 exclue.
        self.sous_titre(0.5, 1.8001)
        self.assertIn(
            'id="caption1" class="clip" data-start="0.5" data-duration="1.3"',
            build.composition(self.base.fiche),
        )
        self.accepter()

    def test_debut_arrondi_comme_la_composition(self):
        # Affiché dès l'image 15 par la composition : sa perte à cette image est un défaut.
        self.sous_titre(0.5004, 1.8)
        self.accepter()
        self.livrer(premier="eq(n,15)")
        self.refuser("perdu image 15 (0.500 s)")

    def test_seuil_de_perte(self):
        # Composante verte du jaune baissée : 10 sur 255 reste sous le seuil de 16, 24 le dépasse.
        for baisse, perdu in ((10, False), (24, True)):
            with self.subTest(baisse=baisse):
                couleur = f"0xff{255 - baisse:02x}00"
                pont = [PONT.replace("yellow", couleur)]
                self.livrer(pont="1", apres=pendant(pont, entre(30, 59)))
                self.refuser("scene-1, pont") if perdu else self.accepter()

    def test_element_peu_contraste(self):
        # Rouge du fond plus 24 : l'élément se mesure. Plus 10 : sa perte resterait sous le seuil.
        for ajout, mesurable in ((24, True), (10, False)):
            with self.subTest(ajout=ajout):
                pont = [PONT.replace("yellow", f"0x{0x33 + ajout:02x}6699")]
                self.reperes[3] = self.repere(
                    "pont", pont, [], scene_id="scene-1", start_s=1, end_s=2
                )
                self.livrer(pont="1")
                if mesurable:
                    self.refuser("scene-1, pont", "perdu images 30 à 59")
                else:
                    perdus, manques, _, _ = self.juger()
                    self.assertEqual(perdus, [])
                    self.assertIn("ne distingue pas", " ".join(manques))

    def test_image_sans_element_verifiee_comme_l_autre(self):
        bon = self.reperes[1]
        cible = self.film / "sans.jpg"
        mires.ffmpeg("-i", str(self.film / bon["without_ref"]), str(cible))
        empreinte = hashlib.sha256(cible.read_bytes()).hexdigest()
        for change, raison in (
            ({"without_sha256": "0" * 64}, "caption1-sans.png a changé depuis"),
            ({"without_ref": "sans.jpg", "without_sha256": empreinte},
             "sans.jpg n'est pas une image PNG"),
        ):  # fmt: skip
            with self.subTest(change=change):
                self.reperes[1] = {**bon, **change}
                perdus, manques, _, _ = self.juger()
                self.assertEqual(perdus, [])
                self.assertIn(raison, " ".join(manques))

    def test_film_absent_ou_illisible_presence_non_verifiee(self):
        film = self.film / "film.mp4"
        for contenu in (b"pas un film", None):
            with self.subTest(contenu=contenu):
                film.write_bytes(contenu) if contenu else film.unlink()
                presence = self.base.lancer()[1].get("presence")
                self.assertEqual(
                    presence and (presence["statut"], presence["detail"]),
                    ("UNVERIFIED", "film absent ou illisible"),
                )


class AbandonDeCouche(unittest.TestCase):
    """Le moteur signale une couche perdue, livre un MP4 décodable et sort avec le code 0."""

    def setUp(self):
        self.garde = rendu.DepositTests()
        self.garde.setUp()
        self.addCleanup(self.garde.doCleanups)
        self.fait = str(self.garde.made)

    def moteur(self, sortie, message=ABANDON):
        script = 'cp "$1" "$2" && printf "%s\\n" "$3" >&2'
        return ["sh", "-c", script, "sh", self.fait, str(sortie), message]

    def rendre_par_le_garde(self, message):
        sortie = self.garde.root / "depose.mp4"
        self.garde.output = sortie
        args = SimpleNamespace(
            project=self.garde.project,
            baseline=self.garde.project / "baseline.html",
            candidate=self.garde.project / "index.html",
            output=sortie,
        )
        with mock.patch.object(
            rendu.wrapper,
            "render_command",
            side_effect=lambda _, rendered: self.moteur(rendered, message),
        ):
            rendu.wrapper.run(
                args,
                preflight_fn=lambda *_: True,
                media=("voice.wav",),
                config=("index.html",),
            )
        return sortie

    def rendre_le_temoin(self, message):
        guard = SimpleNamespace(
            config=("index.html",), media=(), output=Path("media/essai.mp4")
        )
        with (
            mock.patch.object(witness, "load_guard", return_value=guard),
            mock.patch.object(witness.composition_check, "run", return_value=[]),
            mock.patch.object(
                witness,
                "render_command",
                side_effect=lambda _, rendered: self.moteur(rendered, message),
            ),
        ):
            return witness.render_witness(self.garde.project)

    def test_abandon_refuse_avant_le_depot_du_garde(self):
        with self.assertRaisesRegex(
            ValueError, r"scene-b.*image 45 \(1\.500 s\).*decodePng: not a PNG file"
        ):
            self.rendre_par_le_garde(ABANDON)
        self.assertFalse((self.garde.root / "depose.mp4").exists())

    def test_abandon_refuse_avant_le_depot_du_temoin(self):
        with self.assertRaisesRegex(
            ValueError, r"scene-b.*image 45 \(1\.500 s\).*decodePng: not a PNG file"
        ):
            self.rendre_le_temoin(ABANDON)
        self.assertEqual(list((self.garde.project / "media").iterdir()), [])

    def test_autres_formes_du_message(self):
        # Seconde forme du moteur, sans numéro d'image ; puis un message tronqué.
        for suite, extrait in (
            (' {"layerIds":["titre"],"error":"vide"}', "titre, image inconnue"),
            (' {"layerIds":["titre"],"error":"[INFO] vide"}', "titre, image inconnue"),
            (' {"layerIds":', "scène inconnue, image inconnue"),
            ("", "scène inconnue, image inconnue"),
        ):
            with (
                self.subTest(suite=suite),
                self.assertRaisesRegex(ValueError, extrait),
            ):
                rendu.wrapper.refuse_layer_loss("skipping overlay" + suite)

    def test_moteur_en_echec_toujours_refuse(self):
        with (
            mock.patch.object(self, "moteur", return_value=["false"]),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            self.rendre_le_temoin("")

    def test_journal_sans_abandon_accepte(self):
        # « skipped » figure dans le journal de tout rendu sain.
        sain = '[INFO] [Render:trace] {"phase":"capture_calibration","message":"skipped"}'
        self.assertTrue(self.rendre_par_le_garde(sain).is_file())
        self.assertTrue(self.rendre_le_temoin(sain).is_file())

    def test_sortie_du_moteur_visible_pendant_le_rendu(self):
        # Le moteur écrit une ligne, puis attend au plus 5 s que quelqu'un l'ait lue.
        vue, a_temps = self.garde.root / "vue", self.garde.root / "a-temps"
        script = (
            'printf "Capturing frame 30/485\\n" >&2; n=0; '
            'while [ ! -e "$3" ] && [ $n -lt 50 ]; do sleep 0.1; n=$((n+1)); done; '
            '[ -e "$3" ] && touch "$4"; cp "$1" "$2"'
        )

        class Ecran(io.StringIO):
            def write(self, texte):
                if "Capturing frame 30/485" in texte:
                    vue.touch()
                return super().write(texte)

        def moteur(sortie, _):
            return ["sh", "-c", script, "sh", self.fait, str(sortie), str(vue), str(a_temps)]

        with (
            mock.patch.object(self, "moteur", side_effect=moteur),
            contextlib.redirect_stderr(Ecran()) as ecran,
        ):
            self.rendre_le_temoin("")
        self.assertEqual(ecran.getvalue(), "Capturing frame 30/485\n")
        self.assertTrue(a_temps.exists(), "ligne affichée seulement après la fin du moteur")

    def test_journal_lu_jusqu_au_bout_malgre_un_affichage_lent(self):
        class Lent(io.StringIO):
            def write(self, texte):
                time.sleep(0.5)
                return super().write(texte)

        with (
            contextlib.redirect_stderr(Lent()),
            self.assertRaisesRegex(ValueError, "scene-b"),
        ):
            self.rendre_le_temoin(f"debut\nsuite\n{ABANDON}")

    def test_octet_illisible_le_journal_reste_lu_en_entier(self):
        script = 'printf "\\377\\n%s\\n" "$1" >&2'
        with (
            mock.patch.object(self, "moteur", return_value=["sh", "-c", script, "sh", ABANDON]),
            self.assertRaisesRegex(ValueError, "scene-b"),
        ):
            self.rendre_le_temoin("")

    def test_rendu_fini_rien_a_attendre_telemetrie_coupee(self):
        script = 'cp "$1" "$2"; echo "$HYPERFRAMES_NO_TELEMETRY$DO_NOT_TRACK" >&2'

        def moteur(sortie, _):
            return ["sh", "-c", script, "sh", self.fait, str(sortie)]

        depart = time.monotonic()
        with (
            mock.patch.object(self, "moteur", side_effect=moteur),
            mock.patch.object(witness, "END_OF_LOG", 30),
            contextlib.redirect_stderr(io.StringIO()) as ecran,
        ):
            self.rendre_le_temoin("")
        self.assertEqual(ecran.getvalue(), "11\n")
        self.assertLess(time.monotonic() - depart, 15)

    def test_terminal_ferme_le_journal_reste_lu_en_entier(self):
        class Ferme(io.StringIO):
            def write(self, _):
                raise BrokenPipeError

        with (
            contextlib.redirect_stderr(Ferme()),
            self.assertRaisesRegex(ValueError, "scene-b"),
        ):
            self.rendre_le_temoin(f"debut\n{ABANDON}")

    def test_rendu_sans_fin_arrete(self):
        with (
            mock.patch.object(self, "moteur", return_value=["sleep", "20"]),
            mock.patch.object(rendu.wrapper, "RENDER_TIMEOUT", 0.3),
            self.assertRaises(subprocess.TimeoutExpired),
        ):
            self.rendre_le_temoin("")
        self.assertEqual(list((self.garde.project / "media").iterdir()), [])

    def test_sortie_gardee_ouverte_apres_le_moteur(self):
        # Un navigateur resté vivant ne bloque pas le rendu, et le journal déjà écrit est lu.
        script = '(sleep 20) & printf "%s\\n" "$1" >&2'
        depart = time.monotonic()
        with (
            mock.patch.object(self, "moteur", return_value=["sh", "-c", script, "sh", ABANDON]),
            mock.patch.object(witness, "END_OF_LOG", 0.5),
            self.assertRaisesRegex(ValueError, "scene-b"),
        ):
            self.rendre_le_temoin("")
        self.assertLess(time.monotonic() - depart, 15)


if __name__ == "__main__":
    unittest.main()
