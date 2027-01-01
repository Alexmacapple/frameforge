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

import hashlib
import importlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
mires = importlib.import_module("test_recette")
rendu = importlib.import_module("test_rendu_garde")
witness = importlib.import_module("witness_reference")

BANDE = "drawbox=x=0:y=300:w=640:h=60:color=0x111111:t=fill"
PONT = "drawbox=x=280:y=120:w=80:h=80:color=yellow:t=fill"
COIN = "drawbox=x=0:y=0:w=80:h=40:color=black:t=fill"
# Message réel de HyperFrames 0.8.33, relevé pendant l'étude #124 ; le moteur sort avec le code 0.
ABANDON = (
    "[WARN] DOM layer decode/blit failed; skipping overlay for transition scene "
    '{"renderJobId":"essai","frameIndex":45,"sceneIds":["scene-b"],'
    '"error":"decodePng: not a PNG file"}'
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

    def test_journal_sans_abandon_accepte(self):
        # « skipped » figure dans le journal de tout rendu sain.
        sain = '[INFO] [Render:trace] {"phase":"capture_calibration","message":"skipped"}'
        self.assertTrue(self.rendre_par_le_garde(sain).is_file())
        self.assertTrue(self.rendre_le_temoin(sain).is_file())


if __name__ == "__main__":
    unittest.main()
