"""Vérifie le contrôle de narration par la commande réelle, avec un faux moteur d'écoute local."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import controler_narration

SCRIPT = Path(__file__).with_name("controler_narration.py")
PHRASE = "La règle numéro 102 est essentielle pour les personnes qui utilisent un lecteur d'écran."


class Moteur(BaseHTTPRequestHandler):
    entendu = None
    appels = 0
    reponse = None

    def do_POST(self):
        corps = self.rfile.read(int(self.headers["Content-Length"]))
        type(self).appels += 1
        modele = "nano" if b"\r\n\r\nnano\r\n" in corps else "full"
        texte = self.entendu[modele]
        mots = [
            {"text": mot, "start": float(i), "end": i + 0.5}
            for i, mot in enumerate(texte.split())
        ]
        reponse = json.dumps({"text": texte, "words": mots}).encode()
        statut = 200
        if self.reponse:
            statut, reponse = self.reponse
        self.send_response(statut)
        self.end_headers()
        self.wfile.write(reponse)

    def log_message(self, *args):
        pass


class ControlerNarration(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.dossier = Path(dossier.name)
        self.serveur = ThreadingHTTPServer(("127.0.0.1", 0), Moteur)
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()
        self.addCleanup(self.serveur.server_close)
        self.addCleanup(self.serveur.shutdown)
        Moteur.appels = 0
        (self.dossier / "clip.wav").write_bytes(b"son")
        self.rapport = self.dossier / "rapport.json"

    def lancer(self, full, nano=None, texte=PHRASE, moteur=None, options=()):
        Moteur.entendu = {"full": full, "nano": full if nano is None else nano}
        paires = self.dossier / "paires.json"
        paires.write_text(
            json.dumps([{"nom": "clip", "audio": "clip.wav", "texte": texte}])
        )
        port = self.serveur.server_address[1]
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--paires", str(paires)]
            + ["--moteur", moteur or f"http://127.0.0.1:{port}"]
            + ["--rapport", str(self.rapport), *options],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def ecarts(self):
        return json.loads(self.rapport.read_text())["clips"][0]["ecarts"]

    def test_narration_fidele(self):
        resultat = self.lancer(PHRASE)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        self.assertEqual(json.loads(self.rapport.read_text())["status"], "PASS")
        self.assertEqual(self.ecarts(), [])

    def test_accord_muet_ignore(self):
        self.assertEqual(
            self.lancer(PHRASE.replace("essentielle", "essentiel")).returncode, 0
        )

    def test_passage_manquant_signale_au_bon_moment(self):
        self.assertEqual(
            self.lancer("La règle numéro 102 est essentielle d'écran.").returncode, 2
        )
        (ecart,) = self.ecarts()
        self.assertEqual(ecart["prevu"], "pour les personnes qui utilisent un lecteur")
        self.assertEqual(ecart["entendu"], "")
        self.assertEqual(ecart["instant_s"], 6.0)
        self.assertEqual(ecart["niveau"], "confirme")

    def test_mot_repete_signale(self):
        self.assertEqual(
            self.lancer(PHRASE.replace("personnes", "personnes personnes")).returncode,
            2,
        )
        self.assertEqual(self.ecarts()[0]["entendu"], "personnes")

    def test_un_seul_modele_ne_suffit_pas(self):
        self.assertEqual(
            self.lancer(PHRASE.replace("lecteur", "facteur"), PHRASE).returncode, 0
        )
        self.assertEqual(self.ecarts()[0]["niveau"], "isole")

    def test_nombre_mal_entendu_par_un_seul_modele_reste_a_ecouter(self):
        self.assertEqual(self.lancer(PHRASE.replace("102", "92"), PHRASE).returncode, 2)
        self.assertEqual(self.ecarts()[0]["niveau"], "nombre")

    def test_nombre_en_chiffres_ou_en_lettres(self):
        texte = "Il y a 1 275 pages, 71 % en 2,5 jours, et 80 règles."
        entendu = (
            "Il y a mille deux cent soixante-quinze pages, soixante et onze pour cent "
            "en deux virgule cinq jours, et quatre-vingts règles."
        )
        self.assertEqual(self.lancer(entendu, texte=texte).returncode, 0)

    def test_version_avec_un_point(self):
        texte = "Les WCAG deux point zéro et la licence quatre point zéro."
        entendu = "Les WCAG 2.0 et la licence 4.0."
        self.assertEqual(self.lancer(entendu, texte=texte).returncode, 0)

    def test_singulier_entendu_pour_un_pluriel(self):
        for texte, entendu in (
            ("Ouvrez les fichiers.", "Ouvrez le fichier."),
            ("Choisissez des options.", "Choisissez de options."),
        ):
            with self.subTest(texte=texte):
                self.rapport.unlink(missing_ok=True)
                self.assertEqual(self.lancer(entendu, texte=texte).returncode, 2)

    def test_nombre_proche_d_un_autre_mot(self):
        for texte, entendu in (
            ("Il en reste six ici.", "Il en reste si ici."),
            ("Il en reste dix ici.", "Il en reste dit ici."),
        ):
            with self.subTest(texte=texte):
                self.rapport.unlink(missing_ok=True)
                self.assertEqual(self.lancer(entendu, texte=texte).returncode, 2)
                self.assertEqual(self.ecarts()[0]["niveau"], "nombre")

    def test_homophones_ignores(self):
        texte = (
            "Les données indiquées nécessitent un contrôle + des fichiers compressés."
        )
        entendu = (
            "Les données indiquer nécessite un contrôle plus des fichier compresser."
        )
        self.assertEqual(self.lancer(entendu, texte=texte).returncode, 0)

    def test_nombre_abime_en_deux_morceaux_fait_un_seul_ecart(self):
        texte = "La règle 199 concerne le transport."
        self.assertEqual(
            self.lancer(texte.replace("199", "1980"), texte=texte).returncode, 2
        )
        (ecart,) = self.ecarts()
        self.assertEqual(ecart["prevu"], "cent quatre vingt dix neuf")
        self.assertEqual(ecart["entendu"], "mille neuf cent quatre vingt")

    def test_mot_recurrent_annonce_une_fois(self):
        texte = "Avec Opquast on avance. " * 6
        resultat = self.lancer(texte.replace("Opquast", "Upquest"), texte=texte)
        self.assertEqual(resultat.returncode, 2)
        self.assertEqual(resultat.stdout.count("prévu « opquast »"), 1)
        rapport = json.loads(self.rapport.read_text())
        self.assertEqual(rapport["recurrents"], {"opquast": 6})
        self.assertEqual(rapport["passages_a_ecouter"], 1)
        self.assertEqual(len(self.ecarts()), 6)

    def test_silence_signale(self):
        self.assertEqual(self.lancer("").returncode, 2)
        self.assertEqual(self.ecarts()[0]["entendu"], "")

    def test_ecoutes_reprises_puis_refaites_si_le_son_change(self):
        options = ("--ecoutes", str(self.dossier / "ecoutes"))
        self.lancer(PHRASE, options=options)
        self.rapport.unlink()
        self.lancer(PHRASE, options=options)
        self.assertEqual(Moteur.appels, 2)
        self.rapport.unlink()
        (self.dossier / "clip.wav").write_bytes(b"autre son")
        self.lancer(PHRASE, options=options)
        self.assertEqual(Moteur.appels, 4)

    def test_dossier_de_film(self):
        Moteur.entendu = {"full": "Bonjour.", "nano": "Bonjour."}
        clips = {"clips": [{"audio_ref": "clip.wav", "text": "Bonjour à tous."}]}
        (self.dossier / "narration-synthesis.json").write_text(json.dumps(clips))
        port = self.serveur.server_address[1]
        resultat = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(self.dossier)]
            + ["--moteur", f"http://127.0.0.1:{port}", "--rapport", str(self.rapport)],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(resultat.returncode, 2, resultat.stdout + resultat.stderr)
        self.assertEqual(self.ecarts()[0]["prevu"], "a tous")
        # Le rapport dit quel son a été entendu : un clip remplacé ensuite se reconnaît.
        self.assertEqual(
            json.loads(self.rapport.read_text())["clips"][0]["sha256"],
            hashlib.sha256((self.dossier / "clip.wav").read_bytes()).hexdigest(),
        )

    def test_refus(self):
        cas = {
            "moteur_non_local": {"moteur": "http://exemple.test:8777"},
            "texte_vide": {"texte": " "},
        }
        for motif, arguments in cas.items():
            with self.subTest(motif):
                resultat = self.lancer(PHRASE, **arguments)
                self.assertEqual(resultat.returncode, 1)
                self.assertIn(motif, resultat.stdout)
                self.assertFalse(self.rapport.exists())
        self.assertEqual(Moteur.appels, 0)

    def test_reponse_inutilisable_refusee(self):
        for statut, corps, motif in (
            (500, b"panne", "moteur_en_erreur:clip.wav:panne"),
            (200, b'{"text": "Bonjour"}', "ecoute_sans_horodatage:clip.wav"),
            # Ni une liste de mots vide, ni même un objet : rien n'a été entendu.
            (200, b'{"words": {}}', "ecoute_sans_horodatage:clip.wav"),
            (200, b'{"words": ""}', "ecoute_sans_horodatage:clip.wav"),
            (200, b"[]", "ecoute_sans_horodatage:clip.wav"),
        ):
            with (
                self.subTest(motif, corps=corps),
                mock.patch.object(Moteur, "reponse", (statut, corps)),
            ):
                self.rapport.unlink(missing_ok=True)
                resultat = self.lancer(PHRASE)
                self.assertIn(motif, resultat.stdout)
                self.assertEqual(resultat.returncode, 1)
                self.assertFalse(self.rapport.exists())

    def test_paires_vides_ou_son_absent_refuses(self):
        paires = self.dossier / "autres.json"
        for contenu, motif in (
            ([], "aucun_clip"),
            ([{"nom": "a", "audio": "absent.wav", "texte": "Oui."}], "audio_absent:a"),
        ):
            paires.write_text(json.dumps(contenu))
            with self.subTest(motif), self.assertRaisesRegex(ValueError, motif):
                controler_narration.lire_paires(None, paires)

    def test_le_son_ne_passe_pas_par_un_proxy(self):
        proxy = {"http_proxy": "http://127.0.0.1:9", "no_proxy": "", "NO_PROXY": ""}
        with mock.patch.dict(os.environ, proxy):
            resultat = self.lancer(PHRASE)
        self.assertEqual(resultat.returncode, 0, resultat.stdout)

    def test_moteur_arrete(self):
        resultat = self.lancer(PHRASE, moteur="http://127.0.0.1:9")
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("moteur_injoignable", resultat.stdout)
        self.assertFalse(self.rapport.exists())

    def test_rapport_existant_conserve(self):
        self.rapport.write_text("ancien")
        self.assertEqual(self.lancer(PHRASE).returncode, 1)
        self.assertEqual(self.rapport.read_text(), "ancien")


if __name__ == "__main__":
    unittest.main()
