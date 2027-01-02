"""Compare le texte prévu à ce que deux modèles locaux entendent dans l'audio.

Usage :
  python3 controler_narration.py DOSSIER_DU_FILM --rapport RAPPORT.json
  python3 controler_narration.py --paires PAIRES.json --rapport RAPPORT.json

Un film se lit dans `narration-synthesis.json`. PAIRES.json sert à tout autre audio : une liste
de {"nom", "audio", "texte"}, chemins relatifs au fichier. `--ecoutes DOSSIER` garde les
transcriptions pour ne pas refaire une écoute interrompue.

Le moteur est l'interface locale cohere-transcribe-ui, lancée avec `--full`. Rien n'est corrigé :
les passages listés sont à écouter. Sortie : 0 rien à écouter, 1 refus, 2 passages à écouter.
"""

import argparse
import difflib
import hashlib
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
import uuid
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from atomic_text import write_text

MODELES = ("full", "nano")
A_ECOUTER = ("nombre", "confirme", "incertain")
RECURRENT = 5
UNITES = (
    "zero",
    "un",
    "deux",
    "trois",
    "quatre",
    "cinq",
    "six",
    "sept",
    "huit",
    "neuf",
    "dix",
    "onze",
    "douze",
    "treize",
    "quatorze",
    "quinze",
    "seize",
    "dix-sept",
    "dix-huit",
    "dix-neuf",
)
DIZAINES = ("vingt", "trente", "quarante", "cinquante", "soixante")
NOMBRES = {m for mot in UNITES for m in mot.split("-")} | {*DIZAINES, "cent", "mille"}
NOMBRES |= {"vingts", "cents"}
PLURIELS = {"les", "des", "mes", "tes", "ses", "ces"}


def en_lettres(n):
    if n < 20:
        return UNITES[n]
    if n < 100:
        dizaine = min(n // 10, 6) if n < 80 else 8
        reste = n - dizaine * 10
        tete = "quatre-vingt" if dizaine == 8 else DIZAINES[dizaine - 2]
        lien = " et " if reste in (1, 11) and dizaine != 8 else " "
        return tete + (lien + UNITES[reste] if reste else "")
    for valeur, nom in ((1_000_000, "million"), (1000, "mille"), (100, "cent")):
        if n >= valeur:
            tete, reste = divmod(n, valeur)
            debut = nom if tete == 1 else f"{en_lettres(tete)} {nom}"
            return debut + (" " + en_lettres(reste) if reste else "")


def mots(texte):
    texte = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", texte)
    texte = (
        texte.replace("%", " pour cent ")
        .replace("+", " plus ")
        .replace("œ", "oe")
        .replace("Œ", "oe")
    )
    texte = re.sub(r"(?<=\d),(?=\d)", " virgule ", texte)
    texte = re.sub(r"(?<=\d)\.(?=\d)", " point ", texte)
    texte = re.sub(r"\d+", lambda m: f" {en_lettres(int(m[0]))} ", texte)
    texte = unicodedata.normalize("NFD", texte.lower())
    return re.findall(
        r"[a-z]+", "".join(c for c in texte if not unicodedata.combining(c))
    )


def son(mot):
    """Approche le son d'un mot : accords muets, lettres doubles et c doux ne comptent pas.

    Les accents sont déjà perdus : « indiquer », « indiqué » et « indiquent » sont confondus.
    La finale d'un nombre et le s de « les » s'entendent : « six » n'est pas « si », « les » pas « le ».
    """
    if mot in ("vingts", "cents"):
        mot = mot[:-1]
    finale_dite = mot in NOMBRES or mot in PLURIELS
    mot = re.sub(r"c(?=[eiy])", "s", mot)
    for muettes, longueur in ((r"(ent|[sxt]+)$", 2), (r"e[rz]$", 4), (r"e+$", 2)):
        if len(mot) > longueur and not (finale_dite and "sxt" in muettes):
            mot = re.sub(muettes, "", mot)
    return re.sub(r"(.)\1", r"\1", mot)


def comparer(prevus, entendus):
    """Rend (début, fin, prévu, entendu, instant) pour chaque écart audible."""
    sons_prevus = [son(m) for m in prevus]
    sons_entendus = [son(m) for m, _ in entendus]
    ecarts = []

    def ajouter(i, j, k, m):
        instant = entendus[min(k, len(entendus) - 1)][1] if entendus else 0.0
        if isinstance(instant, bool):
            raise ValueError("instant_illisible")  # noqa: TRY004
        dits = [mot for mot, _ in entendus[k:m]]
        ecarts.append((i, j, prevus[i:j], dits, round(instant, 2)))

    en_cours = None
    blocs = difflib.SequenceMatcher(None, sons_prevus, sons_entendus, False)
    for nature, i, j, k, m in blocs.get_opcodes():
        # Un mot coupé en deux à l'écrit (« bas-débit », « basdébit ») se dit pareil.
        if nature == "equal" or "".join(sons_prevus[i:j]) == "".join(
            sons_entendus[k:m]
        ):
            continue
        # Un nombre mal dit laisse des morceaux justes : ils font un seul écart.
        if (
            en_cours
            and prevus[en_cours[1] : i]
            and set(prevus[en_cours[1] : i]) <= NOMBRES
        ):
            en_cours = (en_cours[0], j, en_cours[2], m)
            continue
        if en_cours:
            ajouter(*en_cours)
        en_cours = (i, j, k, m)
    if en_cours:
        ajouter(*en_cours)
    return ecarts


def classer(par_modele):
    """Croise les deux écoutes. Un nombre douteux reste à écouter même vu par un seul modèle."""
    premier, second = par_modele
    sortie = []
    for source, autres in ((premier, second), (second, premier)):
        for ecart in source:
            i, j, prevu, entendu, instant = ecart
            voisins = [a for a in autres if a[0] <= j and a[1] >= i]
            if source is second and voisins:
                continue
            if NOMBRES & {*prevu, *entendu} - {"un"}:
                niveau = "nombre"
            elif any(a[:4] == ecart[:4] for a in voisins):
                niveau = "confirme"
            else:
                niveau = "incertain" if voisins else "isole"
            sortie.append(
                {
                    "instant_s": instant,
                    "niveau": niveau,
                    "prevu": " ".join(prevu),
                    "entendu": " ".join(entendu),
                    "position": i,
                }
            )
    return sorted(sortie, key=lambda e: e["position"])


def ecouter(moteur, audio, modele, ecoutes):
    contenu = audio.read_bytes()
    garde = None
    if ecoutes:
        garde = ecoutes / f"{hashlib.sha256(contenu).hexdigest()}-{modele}.json"
        if garde.is_file():
            return json.loads(garde.read_text(encoding="utf-8"))["words"]
    borne = uuid.uuid4().hex
    champs = {"language": "fr", "timestamps": "1", "model": modele}
    corps = b"".join(
        f'--{borne}\r\nContent-Disposition: form-data; name="{nom}"\r\n\r\n{valeur}\r\n'.encode()
        for nom, valeur in champs.items()
    )
    corps += (
        f'--{borne}\r\nContent-Disposition: form-data; name="audio"; filename="audio"\r\n\r\n'
    ).encode()
    corps += contenu + f"\r\n--{borne}--\r\n".encode()
    requete = urllib.request.Request(
        f"{moteur}/transcribe",
        corps,
        {"Content-Type": f"multipart/form-data; boundary={borne}"},
    )
    # Sans proxy : l'audio ne doit pas quitter la machine.
    sans_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with sans_proxy.open(requete, timeout=600) as reponse:
            resultat = json.load(reponse)
    except urllib.error.HTTPError as erreur:
        detail = erreur.read().decode(errors="replace")[:200]
        raise ValueError(f"moteur_en_erreur:{audio.name}:{detail}") from erreur
    except OSError as erreur:
        raise ValueError(f"moteur_injoignable:{moteur}") from erreur
    if not isinstance(resultat, dict) or not isinstance(resultat.get("words"), list):
        raise ValueError(f"ecoute_sans_horodatage:{audio.name}")  # noqa: TRY004
    if garde:
        write_text(garde, json.dumps(resultat, ensure_ascii=False))
    return resultat["words"]


def lire_paires(film, paires):
    if film:
        clips = json.loads((film / "narration-synthesis.json").read_text("utf-8"))
        lues = [
            (c["audio_ref"], film / c["audio_ref"], c["text"]) for c in clips["clips"]
        ]
    else:
        entrees = json.loads(paires.read_text("utf-8"))
        lues = [(e["nom"], paires.parent / e["audio"], e["texte"]) for e in entrees]
    if not lues:
        raise ValueError("aucun_clip")
    for nom, audio, texte in lues:
        if not mots(texte):
            raise ValueError(f"texte_vide:{nom}")
        if not audio.is_file():
            raise ValueError(f"audio_absent:{nom}")
    return lues


def controler(options):
    if urlsplit(options.moteur).hostname not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("moteur_non_local")
    if options.rapport.exists():
        raise ValueError("rapport_deja_present")
    lues = lire_paires(options.film, options.paires)
    if options.ecoutes:
        options.ecoutes.mkdir(parents=True, exist_ok=True)
    clips = []
    for nom, audio, texte in lues:
        prevus = mots(texte)
        par_modele = []
        for modele in MODELES:
            entendus = [
                (mot, w["start"])
                for w in ecouter(options.moteur, audio, modele, options.ecoutes)
                for mot in mots(w["text"])
            ]
            par_modele.append(comparer(prevus, entendus))
        ecarts = classer(par_modele)
        clips.append(
            {
                "nom": nom,
                "sha256": hashlib.sha256(audio.read_bytes()).hexdigest(),
                "mots_prevus": len(prevus),
                "ecarts": ecarts,
            }
        )
    a_ecouter = [
        (clip["nom"], e)
        for clip in clips
        for e in clip["ecarts"]
        if e["niveau"] in A_ECOUTER
    ]
    # Un mot signalé partout (un nom propre, un terme anglais) s'écoute une fois, pas quarante.
    compte = Counter(e["prevu"] for _, e in a_ecouter if e["niveau"] != "nombre")
    recurrents = {p: n for p, n in compte.most_common() if p and n >= RECURRENT}
    annonces = set()
    for nom, e in a_ecouter:
        fois = recurrents.get(e["prevu"]) if e["niveau"] != "nombre" else None
        if fois and e["prevu"] in annonces:
            continue
        annonces.add(e["prevu"])
        minutes, secondes = divmod(int(e["instant_s"]), 60)
        print(
            f"{nom} {minutes}:{secondes:02d} [{e['niveau']}] "
            f"prévu « {e['prevu']} », entendu « {e['entendu']} »"
            + (f" ({fois} fois)" if fois else "")
        )
    nombre = len(a_ecouter) - sum(recurrents.values()) + len(recurrents)
    rapport = {
        "status": "UNVERIFIED" if nombre else "PASS",
        "passages_a_ecouter": nombre,
        "recurrents": recurrents,
        "modeles": list(MODELES),
        "clips": clips,
    }
    write_text(
        options.rapport, json.dumps(rapport, ensure_ascii=False, indent=2) + "\n"
    )
    return rapport


def main():
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = analyseur.add_mutually_exclusive_group(required=True)
    source.add_argument("film", nargs="?", type=Path)
    source.add_argument("--paires", type=Path)
    analyseur.add_argument("--rapport", type=Path, required=True)
    analyseur.add_argument("--ecoutes", type=Path)
    analyseur.add_argument("--moteur", default="http://127.0.0.1:8777")
    try:
        rapport = controler(analyseur.parse_args())
    except (ValueError, KeyError, OSError) as erreur:
        print(json.dumps({"status": "FAIL", "raison": str(erreur)}, ensure_ascii=False))
        return 1
    print(
        json.dumps(
            {"status": rapport["status"], "a_ecouter": rapport["passages_a_ecouter"]}
        )
    )
    return 2 if rapport["passages_a_ecouter"] else 0


if __name__ == "__main__":
    sys.exit(main())
