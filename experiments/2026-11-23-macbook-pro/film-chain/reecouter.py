"""Réécoute au clavier les alertes de parole d'un rapport de recette.

Usage :
  python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json                           liste les alertes
  python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json ecouter 3 --contexte 5    joue l'alerte 3
  python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json decider 3 accepter        ou corriger, ou revoir
  python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json ecouter                   reprend la revue

Le rapport vient de `recette.py --ecouter`, passé sur ce fichier de film. Les décisions et la place
où reprendre vont dans `reecoute-EMPREINTE.json`, dans le dossier du film : une autre version du
film a un autre carnet. Accepter une alerte n'approuve pas le film et ne change pas la recette.

Le passage est joué par `afplay`, le lecteur de macOS, avant tout texte. Sortie : 0 commande faite,
ce qui ne dit rien du film ; 1 refus ; 2 passage non mesuré ou non entendu, commande interrompue
(UNVERIFIED) ou mal écrite.
"""

import argparse
import contextlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import recette
from atomic_text import write_text
from check_manifest import is_number, is_ref, is_sha, sha
from controler_narration import A_ECOUTER

CONTEXTE = "5"
CONTEXTE_MINIMAL = 1
DECISIONS = {
    "accepter": "accepter cet écart",
    "corriger": "demander une correction",
    "revoir": "à revoir",
}
RENOMMER = "Le renommer pour repartir d'un carnet neuf."
MOTS = re.compile(r"([a-z]+( [a-z]+)*)?")
IMPOSSIBLE = re.compile(
    r"impossible : (la forme du fichier est illisible|le fichier n'est pas un MP4"
    r"|le film a \d+ pistes son|le film ne commence pas à zéro|instant annoncé hors de l'extrait"
    r"|la fiche place ce passage hors de tout film)"
)


class NonVerifieError(ValueError):
    """Le passage n'a pas été mesuré ou entendu : l'alerte reste UNVERIFIED."""


def est_mesure(valeur):
    return is_number(valeur) and abs(valeur) < math.inf


# Ce que la recette écrit pour une alerte, champ par champ ; `lisible` compare les champs entre eux.
FORME = {
    "id": re.compile(r"phrase-[1-9][0-9]*-mot-[1-9][0-9]*").fullmatch,
    "statut": lambda valeur: valeur == "UNVERIFIED",
    "scene": str.strip,
    "prevu": MOTS.fullmatch,
    "entendu": MOTS.fullmatch,
    "niveau": lambda valeur: valeur in A_ECOUTER,
    "instant_extrait_s": est_mesure,
    "instant_film_s": lambda valeur: valeur is None or est_mesure(valeur),
    "repere": str.strip,
}


def lisible(alerte, empreinte):
    """Vrai si l'alerte est de celles que la recette écrit pour ce fichier de film."""
    try:
        if (
            set(alerte) != {*FORME, "film_sha256"}
            or alerte["film_sha256"] != empreinte
            or not all(juste(alerte[champ]) for champ, juste in FORME.items())
            or alerte["prevu"] == alerte["entendu"]
        ):
            return False
    except TypeError:
        return False
    # La nature du repère suit de l'instant et du texte entendu.
    if alerte["instant_film_s"] is None:
        return IMPOSSIBLE.fullmatch(alerte["repere"]) is not None
    nature = "mesuré" if alerte["entendu"] else "estimé"
    return alerte["repere"] == nature and (
        0
        <= alerte["instant_extrait_s"]
        <= alerte["instant_film_s"]
        < recette.INSTANT_MAXIMAL
    )


def en_une_ligne(texte):
    """Texte court et sans caractère de commande, pour un terminal lu à voix haute."""
    return "".join(c if c.isprintable() else " " for c in str(texte))[:200]


def sans_repetition(paires):
    """Refuse une clé répétée : Python n'en garderait que la dernière valeur."""
    if len(dict(paires)) < len(paires):
        raise ValueError("clé répétée")
    return dict(paires)


def lire(chemin, sortie):
    """Objet JSON d'un fichier entier ; `sortie` dit quoi faire s'il ne se lit pas."""
    with contextlib.suppress(ValueError, RecursionError):
        lu = json.loads(chemin.read_bytes(), object_pairs_hook=sans_repetition)
        if isinstance(lu, dict):
            return lu
    raise ValueError(
        f"{chemin.name} est tronqué, illisible ou répète une clé. Rien n'est repris. {sortie}"
    )


def alertes_du_rapport(rapport, empreinte):
    """Alertes d'un rapport écrit pour ce film ; un rapport qui se contredit est refusé en entier."""
    lu = lire(rapport, "Repasser la recette.")
    if lu.get("film_sha256") != empreinte:
        raise ValueError(
            "ce rapport décrit un autre fichier que le film présent. Repasser la recette."
        )
    if "alertes_parole" not in lu:
        raise NonVerifieError(
            "ce rapport ancien ne garde pas les repères. Repasser la recette avec --ecouter."
        )
    alertes, controles = lu["alertes_parole"], lu.get("controles")
    paroles = [
        controle
        for controle in (controles if isinstance(controles, list) else ())
        if isinstance(controle, dict) and controle.get("controle") == "parole"
    ]
    if not isinstance(alertes, list):
        detail = paroles[0].get("detail") if paroles else None
        raison = en_une_ligne(detail or "raison absente du rapport")
        raise NonVerifieError(f"parole du film non mesurée : {raison}.")
    for numero, alerte in enumerate(alertes, 1):
        if not lisible(alerte, empreinte):
            raise NonVerifieError(
                f"alerte {numero} illisible dans le rapport. Repasser la recette."
            )
    # Le contrôle se déduit des alertes : une liste tronquée, vidée ou jamais mesurée s'en écarte.
    attendu = {
        "controle": "parole",
        "statut": "UNVERIFIED" if alertes else "PASS",
        "detail": " ; ".join(recette.annonces(alertes)),
    }
    if paroles != [attendu]:
        raise NonVerifieError(
            "le contrôle « parole » du rapport et sa liste d'alertes ne disent pas la même chose."
            " Repasser la recette."
        )
    if len({alerte["id"] for alerte in alertes}) < len(alertes):
        raise NonVerifieError(
            "deux alertes portent le même identifiant. Repasser la recette."
        )
    phrases = {}
    for alerte in alertes:
        phrase = alerte["id"].split("-")[1]
        scene, debuts = phrases.setdefault(phrase, (alerte["scene"], set()))
        if alerte["instant_film_s"] is not None:
            debut = alerte["instant_film_s"] - alerte["instant_extrait_s"]
            debuts.add(round(debut * 1000))
        # L'instant du film est arrondi au millième : deux débuts sains diffèrent d'un au plus.
        if alerte["scene"] != scene or (debuts and max(debuts) - min(debuts) > 1):
            raise NonVerifieError(
                "les alertes d'une même phrase n'ont pas la même scène ou le même début."
                " Repasser la recette."
            )
    return alertes


def lire_carnet(carnet, empreinte):
    """Décisions prises sur ce fichier de film ; refuse un carnet abîmé ou venu d'un autre film."""
    if not carnet.exists():
        return {"film_sha256": empreinte, "position": None, "alertes": []}
    etat = lire(carnet, RENOMMER)
    if is_sha(etat.get("film_sha256")) and etat["film_sha256"] != empreinte:
        raise ValueError(
            f"{carnet.name} porte les décisions d'un autre fichier de film. Rien n'est repris."
        )
    if not carnet_lisible(etat, empreinte):
        raise ValueError(
            f"{carnet.name} est abîmé. Rien n'est repris ni écrit. {RENOMMER}"
        )
    return etat


def carnet_lisible(etat, empreinte):
    """Vrai si la commande a pu écrire ce carnet : une entrée par alerte, la place sur l'une d'elles."""
    try:
        alertes = [suivi["alerte"] for suivi in etat["alertes"]]
        return (
            set(etat) == {"film_sha256", "position", "alertes"}
            and etat["film_sha256"] == empreinte
            and all(suivi_lisible(suivi, empreinte) for suivi in etat["alertes"])
            and all(alertes.count(alerte) == 1 for alerte in alertes)
            and etat["position"] in [alerte["id"] for alerte in alertes]
        )
    except (KeyError, TypeError):
        return False


def suivi_lisible(suivi, empreinte):
    """Une décision connue sur une alerte lisible ; ni accord sans écoute, ni écoute sans repère."""
    return (
        set(suivi) == {"alerte", "ecoutee", "decision"}
        and lisible(suivi["alerte"], empreinte)
        and isinstance(suivi["ecoutee"], bool)
        and suivi["decision"] in (None, *DECISIONS.values())
        and (suivi["ecoutee"] or suivi["decision"] != DECISIONS["accepter"])
        and not (suivi["ecoutee"] and suivi["alerte"]["instant_film_s"] is None)
    )


def suivi_de(etat, alerte):
    """Ce qui a été noté pour cette alerte, à condition que rien n'en ait changé."""
    return next((s for s in etat["alertes"] if s["alerte"] == alerte), None)


def inscrire(carnet, empreinte, alerte, **faits):
    """Relit le carnet, y porte ces faits et la place de l'alerte, puis le remplace d'un coup."""
    etat = lire_carnet(carnet, empreinte)
    suivi = suivi_de(etat, alerte)
    if suivi is None:
        suivi = {"alerte": alerte, "ecoutee": False, "decision": None}
        etat["alertes"].append(suivi)
    suivi.update(faits)
    etat["position"] = alerte["id"]
    write_text(carnet, recette.en_json(etat))
    return etat


def decision_de(etat, alerte):
    suivi = suivi_de(etat, alerte)
    return suivi and suivi["decision"]


def a_reprendre(alertes, etat):
    """Numéro de la première alerte sans décision, depuis la dernière place, puis depuis le début."""
    places = [alerte["id"] for alerte in alertes]
    depart = places.index(etat["position"]) if etat["position"] in places else 0
    for rang in (*range(depart, len(alertes)), *range(depart)):
        if not decision_de(etat, alertes[rang]):
            return rang + 1
    return None


def en_clair(instant):
    minutes, centiemes = divmod(round(instant * 100), 6000)
    secondes = f"{centiemes // 100},{centiemes % 100:02d} s"
    return f"{minutes} min {secondes}" if minutes else secondes


def decrire(numero, alertes, etat):
    """Une alerte en une ligne, à lire par un lecteur d'écran."""
    alerte = alertes[numero - 1]
    if alerte["instant_film_s"] is None:
        lieu = f"repère {alerte['repere']}"
    elif alerte["repere"] == "estimé":
        lieu = f"vers {en_clair(alerte['instant_film_s'])} du film, repère estimé"
    else:
        lieu = f"à {en_clair(alerte['instant_film_s'])} du film"
    scene = en_une_ligne(alerte["scene"])
    morceaux = [
        f"Alerte {numero}. Scène {scene}, {lieu}. Niveau {alerte['niveau']}.",
        f"Prévu : {alerte['prevu'] or 'rien'}. Entendu : {alerte['entendu'] or 'rien'}.",
    ]
    memes = [
        rang
        for rang, autre in enumerate(alertes, 1)
        if alerte["prevu"] and autre["prevu"] == alerte["prevu"]
    ]
    if len(memes) > 1:
        morceaux.append(f"Occurrence {memes.index(numero) + 1} sur {len(memes)}.")
    decision = decision_de(etat, alerte)
    morceaux.append(f"Décision : {decision or 'aucune'}.")
    return " ".join(morceaux)


def bilan(alertes, etat):
    if not alertes:
        return "Aucune alerte : les écoutes n'ont relevé aucun écart de parole à réécouter."
    decisions = [decision_de(etat, alerte) for alerte in alertes]
    faites = sum(decision is not None for decision in decisions)
    phrases = [f"Alertes : {len(alertes)}. Avec une décision : {faites}."]
    if suivante := a_reprendre(alertes, etat):
        phrases.append(f"La revue reprend à l'alerte {suivante}.")
    else:
        rangs = [n for n, d in enumerate(decisions, 1) if d == DECISIONS["revoir"]]
        phrases.append(f"À revoir : {', '.join(map(str, rangs)) or 'aucune'}.")
    return " ".join(phrases)


def non_repris(carnet, alertes, etat):
    """Dit ce qui est laissé de côté : carnets d'un autre film, décisions sans objet ici."""
    carnets = carnet.parent.glob(f"reecoute-{'[0-9a-f]' * 16}.json")
    autres = sum(autre.name != carnet.name for autre in carnets)
    changees = sum(
        bool(suivi["decision"]) and suivi["alerte"] not in alertes
        for suivi in etat["alertes"]
    )
    return [
        f"{raison} : {nombre}."
        for raison, nombre in (
            ("Carnets d'un autre fichier de film, non repris", autres),
            (
                "Décisions sur un écart absent de ce rapport ou changé, non reprises",
                changees,
            ),
        )
        if nombre
    ]


def jouer(extrait):
    """Fait entendre l'extrait ; vrai si le lecteur est allé au bout."""
    return subprocess.run(["afplay", str(extrait)], check=False).returncode == 0


def faire_entendre(video, empreinte, alerte, contexte):
    """Joue le passage autour du repère, borné au film ; rend son début et sa fin dans le film."""
    instant = alerte["instant_film_s"]
    if instant is None:
        raise NonVerifieError(
            f"repère {alerte['repere']}. Choisir corriger ou revoir pour passer à la suite."
        )
    debut = round(max(0.0, instant - contexte), 3)
    with tempfile.TemporaryDirectory(prefix="reecoute-") as temporaire:
        extrait = Path(temporaire) / "passage.wav"
        duree = round(instant + contexte - debut, 3)
        if recette.extrait_son(video, debut, duree, extrait).returncode:
            raise NonVerifieError("le son de ce passage est illisible.")
        fin = debut + recette.longueur(extrait)
        if round(fin * 1000) <= round(instant * 1000):
            raise NonVerifieError("le son du film s'arrête avant ce repère.")
        if sha(video) != empreinte:
            raise ValueError("le film a changé entre-temps. Rien n'est joué.")
        if not jouer(extrait):
            raise NonVerifieError("la lecture n'est pas allée au bout.")
    return debut, fin


def en_secondes(texte):
    """Contexte demandé, écrit avec une virgule ou un point."""
    if re.fullmatch(r"\d{1,6}([.,]\d+)?", texte):
        contexte = float(texte.replace(",", "."))
        if contexte >= CONTEXTE_MINIMAL:
            return contexte
    raise ValueError(
        f"contexte refusé : un nombre de secondes, de {CONTEXTE_MINIMAL} à 999 999."
    )


def revoir(options):
    """Fait ce qui est demandé et rend les lignes à écrire, après la lecture du passage."""
    film = options.film.resolve()
    fiche = lire(film / "provenance-manifest.json", "Rétablir la fiche du film.")
    declares = fiche.get("film")
    nom = declares.get("output_ref") if isinstance(declares, dict) else None
    if not is_ref(nom):
        raise ValueError("la fiche ne nomme pas le fichier du film.")
    video = film / nom
    empreinte = sha(video)
    alertes = alertes_du_rapport(options.rapport, empreinte)
    carnet = film / f"reecoute-{empreinte[:16]}.json"
    etat = lire_carnet(carnet, empreinte)
    avis = non_repris(carnet, alertes, etat)
    if etat["position"] not in (None, *(alerte["id"] for alerte in alertes)):
        options.place_perdue = True
    if options.commande == "liste":
        numeros = range(1, len(alertes) + 1)
        lignes = [decrire(numero, alertes, etat) for numero in numeros]
        return [bilan(alertes, etat), *avis, *lignes]
    # Redits à chaque geste, mais seulement avant la première décision sur ce rapport.
    if any(decision_de(etat, alerte) for alerte in alertes):
        avis = []
    numero = options.numero
    if numero is None:
        numero = a_reprendre(alertes, etat)
    if numero is None:
        return [bilan(alertes, etat), *avis]
    if not 1 <= numero <= len(alertes):
        raise ValueError(
            f"numéro d'alerte inconnu, le rapport en compte {len(alertes)}."
        )
    alerte = alertes[numero - 1]
    if options.commande == "ecouter":
        contexte = en_secondes(options.contexte)
        # La place est gardée avant la lecture : une interruption ne la perd pas.
        inscrire(carnet, empreinte, alerte)
        debut, fin = faire_entendre(video, empreinte, alerte, contexte)
        etat = inscrire(carnet, empreinte, alerte, ecoutee=True)
        passage = f"Passage joué : de {en_clair(debut)} à {en_clair(fin)}."
        return [decrire(numero, alertes, etat), passage, *avis]
    suivi = suivi_de(etat, alerte)
    if options.decision == "accepter" and not (suivi and suivi["ecoutee"]):
        raise ValueError(f"écouter l'alerte {numero} en entier avant de l'accepter.")
    etat = inscrire(carnet, empreinte, alerte, decision=DECISIONS[options.decision])
    suite = f"{bilan(alertes, etat)} Cette décision n'approuve pas le film."
    return [decrire(numero, alertes, etat), suite, *avis]


def main():
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyseur.add_argument("film", type=Path)
    analyseur.add_argument("rapport", type=Path)
    commandes = analyseur.add_subparsers(dest="commande")
    analyseur.set_defaults(commande="liste")
    commandes.add_parser("liste")
    ecouter = commandes.add_parser("ecouter")
    ecouter.add_argument("numero", type=int, nargs="?")
    ecouter.add_argument("--contexte", default=CONTEXTE)
    decider = commandes.add_parser("decider")
    decider.add_argument("numero", type=int)
    decider.add_argument("decision", choices=DECISIONS)
    options = analyseur.parse_args()
    options.place_perdue = False
    try:
        print("\n".join(revoir(options)))
    except NonVerifieError as manque:
        print(f"UNVERIFIED : {manque}")
        return 2
    except KeyboardInterrupt:
        print("UNVERIFIED : commande interrompue. La liste dit ce qui est déjà noté.")
        return 2
    except OSError as erreur:
        nom = en_une_ligne(Path(erreur.filename or "fichier").name)
        print(f"Refus : {nom} absent ou inaccessible.")
        return 1
    except ValueError as erreur:
        print(f"Refus : {erreur}")
        return 1
    finally:
        # Dit même si rien n'a été joué : le geste a pu remplacer la place.
        if options.place_perdue:
            print("Place gardée sur une alerte absente de ce rapport, non reprise : 1.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
