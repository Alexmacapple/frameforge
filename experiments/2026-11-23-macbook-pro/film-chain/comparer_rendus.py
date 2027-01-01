"""Compare deux rendus d'un film, scène par scène, sans exiger des MP4 identiques.

Usage :
  python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport R.json [--changee SCENE]

Sont comparés : durée, nombre d'images, image et son de chaque scène, repères et textes. Une scène
nommée par `--changee` peut différer, et son image ou son son doit différer : sinon le nouveau rendu
est l'ancien. Les textes des autres scènes restent comparés. Une scène va du début de sa phrase au début de la suivante ; la première commence avec le film.

Tolérances mesurées le 26 décembre 2026 sur le film de réservation. Chaque image est réduite à
96 × 54 cases ; l'écart est celui de la pire case et de la pire couleur, sur 255. Même Mac : 0. Deux
Mac différents : 4. Réencodage fort (CRF 28) : 12. Image décalée d'un pixel : 116. Le seuil est à 16 :
un détail plus petit qu'une case, comme un chiffre changé en petits caractères, peut passer. Le son est
la différence des deux pistes, en moyenne quadratique par dixième de seconde. Réencodage AAC : -40 dBFS.
AAC à 96 kbit/s : -33, refusé. Volume baissé de 3 dB : -28. Mot coupé : -19. Le seuil est à -34 ; un écart
de volume de 1 dB passe donc.

Synchronisation (#126). Une scène annoncée changée peut l'être, pas se désynchroniser. Le fichier
synchronisation-reference.json du film donne la tolérance, son origine, les coupes et les images
attendues. Les voix de la fiche sont cherchées dans le son du MP4, puis retranchées : ce qui reste
n'est pas expliqué. Chaque passage de 50 ms est daté là où il s'entend, et un repère prouve le côté
d'une coupe où il est mesuré. Sans déclaration, sans repère exploitable, avec un reste audible ou un
son ni mono ni stéréo : `UNVERIFIED`.

Seuils relevés le 1er janvier 2027, avant le correctif, sur les 47 films du dépôt dont le MP4 et les
voix sont en local. Les 46 films sains : chaque voix à sa place à 0,02 ms près, ressemblance de 0,9989
au moins, reste audible à -23,4 dB au plus de la voix qui l'entoure, silences à -66 dBFS au plus. Les
seuils gardent une marge, car un autre codage laisse davantage : 0,9 de ressemblance, -13 dB (5 % de
l'énergie), -50 dBFS. Le film révoqué s'écarte de 50 ms.

Sortie : 0 (`PASS`), 1 (`FAIL`), 2 (`UNVERIFIED`, synchronisation sans preuve). Un `PASS` dit que les
rendus se valent, pas qu'ils sont bons.
"""

import argparse
import array
import json
import math
import subprocess
import sys
from itertools import accumulate, groupby, pairwise
from operator import itemgetter, mul
from pathlib import Path
from statistics import median

from atomic_text import write_text
from check_manifest import cues, inputs_fingerprint, is_ref, is_time, list_of, sha

COLONNES, LIGNES = 96, 54
VALEURS = 3 * COLONNES * LIGNES
CADENCE = 30
ECHANTILLONS = 48000
ECART_IMAGE = 16
TRANCHE = ECHANTILLONS // 10
ECART_SON_DBFS = -34.0
ECART_DUREE = 0.08
SYNCHRO = "synchronisation-reference.json"
# Les voix se cherchent à 2 kHz et se posent au 48 000e de seconde. Les places sont des entiers.
HERTZ, FINESSE = 2000, 24
UNITE = HERTZ * FINESSE
MORCEAU, RECHERCHE, PAS = HERTZ // 2, HERTZ, HERTZ // 20
AUDIBLE = 10 ** (-50 / 10)
RESSEMBLANCE, RESTE = 0.9, 0.05
# Part d'une voix encore à sa place qui interdit de la dire ailleurs. Relevé du 1er janvier 2027, 2 812
# morceaux de voix des 46 films sains : à sa place sous une autre voix, 0,52 au moins. Plus haut, un film
# sain serait refusé ; plus bas, un décalage prouvé deviendrait plus souvent un doute. Jamais un succès.
PRESENTE = 0.5
# Au-delà, la recette refuse déjà un son hors de son créneau : une tolérance plus large cacherait tout.
TOLERANCE_MAX = 0.1
# Une image à 30 images par seconde : en dessous, une tolérance ne cache rien que l'image puisse montrer.
UNE_IMAGE = 0.034
# Plus que les 0,3 s après lesquels la recette cherche un résultat : un retard plus court se voit ici.
AUTOUR = 0.5
# Les filtres de mesure étalent un son sur près de 16 ms : plus près d'une coupe, il peut venir de l'autre côté.
ETALEMENT = UNITE // 50
# Une coupe s'écrit à la milliseconde, une image commence entre deux.
ARRONDI = UNITE // 2000


def ffmpeg(*arguments):
    lu = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", *arguments],
        check=False,
        capture_output=True,
        timeout=1800,
    )
    if lu.returncode:
        raise ValueError("film_illisible")
    return lu.stdout


def duree_et_images(video):
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
             "-show_entries", "format=duration:stream=nb_read_frames", "-of", "json",
             str(video)],
            timeout=600,
        )
    )  # fmt: skip
    if not lu["streams"]:
        raise ValueError(f"piste_video_absente:{video.name}")
    return float(lu["format"]["duration"]), int(lu["streams"][0]["nb_read_frames"])


def ecarts_image(avant, apres):
    """Pire case de chaque image, de 0 à 255 : rouge, vert et bleu sont comptés à part."""
    filtre = (
        "[0:v]format=gbrp[a];[1:v]format=gbrp[b];[a][b]blend=all_mode=difference,"
        f"scale={COLONNES}:{LIGNES}:flags=area,format=rgb24"
    )
    brut = ffmpeg("-i", str(avant), "-i", str(apres), "-lavfi", filtre,
                  "-f", "rawvideo", "-")  # fmt: skip
    return [max(brut[i : i + VALEURS]) for i in range(0, len(brut), VALEURS)]


def ecart_son(avant, apres, duree):
    """Différence des deux pistes, échantillon par échantillon.

    La plus courte est prolongée par du silence : une voix coupée doit donner un écart.
    """
    mono = (
        f"aformat=channel_layouts=mono:sample_rates={ECHANTILLONS},"
        f"apad=whole_dur={duree + 1:.3f}"
    )
    filtre = f"[0:a]{mono}[a];[1:a]{mono}[b];[a][b]amerge,pan=mono|c0=c0-c1"
    return array.array(
        "h",
        ffmpeg("-i", str(avant), "-i", str(apres), "-filter_complex", filtre,
               "-f", "s16le", "-"),
    )  # fmt: skip


def dbfs(valeurs):
    """Niveau de la tranche la plus différente."""
    pire = max(
        (
            sum(v * v for v in valeurs[i : i + TRANCHE]) / TRANCHE
            for i in range(0, len(valeurs), TRANCHE)
        ),
        default=0,
    )
    return 10 * math.log10(pire / 32768**2) if pire else -math.inf


def lire(film):
    fiche = json.loads((film / "provenance-manifest.json").read_text("utf-8"))
    video = film / fiche["film"]["output_ref"]
    if not video.is_file():
        raise ValueError(f"film_absent:{film.name}")
    return fiche, video


def hors_scenes(film, fiche, nom, changees):
    """Contenu d'un fichier de texte, sans ce qui revient aux scènes annoncées changées."""
    if not (film / nom).is_file():
        raise ValueError(f"texte_absent:{film.name}/{nom}")
    contenu = (film / nom).read_text("utf-8")
    scenes = [s for s in fiche["scenes"] if s["scene_id"] in changees]
    if not scenes:
        return contenu
    if nom == fiche["film"]["transcript_ref"]:
        lignes = contenu.splitlines()
        for scene in scenes:
            if scene["narration"]["text"] in lignes:
                lignes.remove(scene["narration"]["text"])
        return lignes
    fenetres = [(s["caption"]["start_s"], s["caption"]["end_s"]) for s in scenes]
    return [
        repere
        for repere in cues(contenu)
        if not any(
            a - 0.002 <= repere[0] <= repere[1] <= b + 0.002 for a, b in fenetres
        )
    ]


def unites(secondes):
    return round(secondes * UNITE)


def visible(texte):
    """Vrai pour un texte d'au moins une lettre ou un chiffre : ni null, ni espaces, ni invisibles."""
    return isinstance(texte, str) and any(c.isalnum() for c in texte)


def declaration(film):
    """Ce que le film déclare, chaque champ ayant la forme attendue."""
    plan = json.loads((film / SYNCHRO).read_text("utf-8"))
    plan = {"removed_refs": [], **plan}
    instants = list_of(is_time)
    if type(plan["version"]) is not int or plan["version"] != 1:
        raise ValueError("version de la déclaration inconnue")
    if (
        not is_time(plan["tolerance_s"])
        or not instants(plan["cuts_s"])
        or not instants(plan["images_s"])
    ):
        raise ValueError("instant ou tolérance illisible")
    if not 0 < plan["tolerance_s"] <= TOLERANCE_MAX:
        raise ValueError(f"tolérance hors de 0 à {TOLERANCE_MAX} s")
    if not visible(plan["tolerance_origin"]) or not visible(plan["images_origin"]):
        raise ValueError("origine de la tolérance ou des images non déclarée")
    if not list_of(is_ref)(plan["removed_refs"]):
        raise ValueError("voix retirées illisibles")
    return plan


def figee(film, video):
    """Vrai si les empreintes de la fiche, des entrées, de la déclaration et du MP4 se tiennent.

    Une modification accidentelle se voit ainsi. Une réécriture voulue, qui les recalcule toutes, non.
    """
    try:
        fiche = json.loads((film / "provenance-manifest.json").read_text("utf-8"))
        pins = json.loads((film / fiche["pins_ref"]).read_text("utf-8"))
        return (
            pins[SYNCHRO] == sha(film / SYNCHRO)
            and fiche["film"]["inputs_sha256"] == inputs_fingerprint(pins)
            and fiche["film"]["output_sha256"] == sha(video)
        )
    except (KeyError, TypeError, ValueError, OSError):
        return False


def une_piste_de_chaque(video):
    """Un lecteur peut jouer une autre piste que la première : avec plusieurs, rien n'est jugé (#131).

    La mesure écoute le milieu des deux côtés : un son en opposition de phase s'y annule, et celui des
    autres canaux s'y perd.
    """
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,channels,channel_layout",
             "-of", "json", str(video)],
            timeout=60,
        )
    )  # fmt: skip
    genres = [s["codec_type"] for s in lu["streams"]]
    for genre, nom in (("video", "vidéo"), ("audio", "son")):
        if genres.count(genre) != 1:
            raise ValueError(
                f"{genres.count(genre)} piste(s) {nom}, une seule attendue"
            )
    son = lu["streams"][genres.index("audio")]
    disposition = son.get("channel_layout", "disposition inconnue")
    if son["channels"] != 1 and disposition != "stereo":
        raise ValueError(
            f"son en {disposition}, seuls le mono et la stéréo sont mesurés"
        )
    filtre = (
        f"aformat=channel_layouts=stereo,pan=mono|c0=0.5*c0-0.5*c1,aresample={HERTZ}"
    )
    ecart = array.array(
        "f",
        # ffprobe décrit la première image sonore : si une autre change de disposition, FFmpeg s'arrête.
        ffmpeg("-reinit_filter", "0", "-i", str(video), "-map", "0:a:0", "-af", filtre,
               "-f", "f32le", "-"),
    )  # fmt: skip
    if any(puissance(ecart[i : i + PAS]) > AUDIBLE for i in range(0, len(ecart), PAS)):
        raise ValueError("son différent à gauche et à droite")


def son_date(media, finesse=1):
    """Son mono où l'échantillon n est à n / (HERTZ * finesse) seconde, selon les horodatages."""
    filtre = (
        "aresample=async=1:min_hard_comp=0.001:first_pts=0,"
        f"aformat=channel_layouts=mono,aresample={HERTZ},aresample={HERTZ * finesse}"
    )
    if finesse > 1:
        # Un clip qui s'arrête net n'a pas la même fin que dans le film, où le silence le suit.
        filtre = f"apad=pad_dur=0.05,{filtre}"
    brut = ffmpeg("-copyts", "-i", str(media), "-map", "0:a:0", "-af", filtre,
                  "-f", "f32le", "-")  # fmt: skip
    return list(array.array("f", brut))


def puissance(valeurs):
    return math.sumprod(valeurs, valeurs) / max(1, len(valeurs))


def grille(morceau, place):
    """Morceau (clip, début, fin) posé à cette place : premier échantillon du film couvert, et valeurs."""
    clip, debut, fin = morceau
    rang = -(-place // FINESSE)
    return rang, clip[(debut + rang) * FINESSE - place : fin * FINESSE : FINESSE]


def morceaux(clip):
    """Le clip en morceaux d'une demi-seconde à une seconde, sans trou ni recouvrement."""
    longueur = len(clip) // FINESSE
    combien = max(1, longueur // MORCEAU)
    bornes = [longueur * n // combien for n in range(combien + 1)]
    return [(clip, a, b) for a, b in pairwise(bornes)]


def audibles(clip):
    return [m for m in morceaux(clip) if puissance(grille(m, 0)[1]) > AUDIBLE]


def attaque(morceau):
    """Rang où le morceau commence à s'entendre, compté depuis son début."""
    clip, debut, fin = morceau
    rangs = range(0, fin - debut, PAS)
    return next(
        a
        for a in rangs
        if puissance(grille((clip, debut + a, min(debut + a + PAS, fin)), 0)[1])
        > AUDIBLE
    )


class Bande:
    """Son du film. Chaque voix retrouvée est retranchée de `reste`, qui garde ce que rien n'explique."""

    def __init__(self, son, longueur):
        # Après sa dernière image sonore, le film est muet : une voix absente doit y manquer.
        self.son = [*son, *[0.0] * (longueur - len(son))]
        self.reste = list(self.son)

    def poser(self, morceau, place, gain):
        depart, voix = grille(morceau, place)
        for rang, valeur in enumerate(voix, depart):
            if 0 <= rang < len(self.reste):
                self.reste[rang] -= gain * valeur

    def rendre(self, morceau, place, gain):
        """Reprend un passage retranché sans preuve, s'il manque au film : sa trace masquerait un autre son."""
        rang, voix = grille(morceau, place)
        ici = slice(max(0, rang), max(0, rang + len(voix)))
        retranche = puissance(self.reste[ici])
        self.poser(morceau, place, -gain)
        if puissance(self.reste[ici]) >= retranche:
            self.poser(morceau, place, gain)

    def note(self, morceau, place):
        """Ressemblance du reste avec ce morceau posé là, place, et gain du morceau."""
        rang, voix = grille(morceau, place)
        ici = self.reste[max(0, rang) : max(0, rang + len(voix))]
        voix = voix[max(0, -rang) :][: len(ici)]
        force, energie = math.sumprod(voix, voix), math.sumprod(ici, ici)
        if not force * energie:
            return 0.0, place, 0.0
        produit = math.sumprod(ici, voix)
        return produit / math.sqrt(force * energie), place, produit / force

    def affiner(self, morceau, rang):
        """Meilleure note à moins d'un demi-échantillon de ce rang."""
        autour = range(-(FINESSE // 2), FINESSE // 2 + 1)
        return max(self.note(morceau, rang * FINESSE + ecart) for ecart in autour)

    def chercher(self, morceau, bas, haut, ecart):
        """Place et gain du morceau dans le reste, ou None si aucune place ou plusieurs conviennent."""
        voix = grille(morceau, 0)[1]
        n, force, bas = len(voix), math.sumprod(voix, voix), max(0, bas)
        ici = self.reste[bas : max(0, haut + n)]
        cumul = [0, *accumulate(map(mul, ici, ici))]
        notes = []
        for rang in range(len(ici) - n + 1):
            energie = cumul[rang + n] - cumul[rang]
            if energie > n * AUDIBLE:
                produit = math.sumprod(ici[rang : rang + n], voix)
                notes.append((produit / math.sqrt(force * energie), bas + rang))
        if not notes:
            return None
        note, place, gain = self.affiner(morceau, max(notes)[1])
        loin = [x for x in notes if abs(x[1] * FINESSE - place) > ecart]
        rivale = self.affiner(morceau, max(loin)[1])[0] if loin else 0
        return None if note < RESSEMBLANCE or rivale >= RESSEMBLANCE else (place, gain)

    def autour(self, morceau, place, ecart):
        rang = place // FINESSE
        return self.chercher(morceau, rang - RECHERCHE, rang + RECHERCHE, ecart)

    def part(self, morceau, place, ecart):
        """Plus grand gain du morceau dans le reste, à moins de la tolérance de cette place."""
        rangs = range((place - ecart) // FINESSE, (place + ecart) // FINESSE + 1)
        return max(abs(self.note(morceau, rang * FINESSE)[2]) for rang in rangs)

    def reste_et_voix(self, rang, n):
        """Puissance du reste sur cet intervalle, et de la plus forte voix jusqu'à 50 ms autour."""
        ici = slice(max(0, rang - PAS), max(0, rang + n + PAS))
        voix = [s - r for s, r in zip(self.son[ici], self.reste[ici])]
        tranches = [voix[i : i + PAS] for i in range(0, len(voix), PAS)]
        reste = self.reste[max(0, rang) : max(0, rang + n)]
        return puissance(reste), max(map(puissance, tranches), default=0)

    def inexplique(self, rang, n):
        """Vrai si le reste s'entend, et dépasse ce que le codage ajoute autour d'une voix."""
        reste, voix = self.reste_et_voix(rang, n)
        return reste > AUDIBLE and reste > RESTE * voix

    def inexpliques(self):
        """Intervalles où le film fait entendre autre chose que les voix de la fiche à leur place."""
        suites = []
        for rang in range(0, len(self.reste), PAS):
            if self.inexplique(rang, PAS):
                if suites and suites[-1][1] == rang:
                    suites[-1][1] = rang + PAS
                else:
                    suites.append([rang, rang + PAS])
        return suites


def dater(bande, voix, ecart):
    """Cherche chaque voix (clip, place prévue) et la retranche du son.

    Rend, pour chaque voix, ses passages vérifiés (début et fin prévus, décalage), puis les voix qu'aucun
    morceau ne date, celles trouvées ailleurs sans être absentes de leur place, et les intervalles que
    rien n'explique.
    """
    lieux = [{} for _ in voix]
    passages = []

    def poser(numero, decoupe, decalage, gain, datee):
        clip, debut, fin = decoupe
        place = voix[numero][1] + decalage
        bande.poser(decoupe, place + debut * FINESSE, gain)
        for a in range(debut, fin, PAS):
            passages.append(
                (numero, datee, decalage, gain, (clip, a, min(a + PAS, fin)))
            )

    # À moins d'une seconde d'abord ; puis, pour une voix introuvable, partout dans ce qui reste.
    for partout in (False, True):
        for numero, (clip, debut) in enumerate(voix):
            vers, forts = debut, audibles(clip)
            if lieux[numero] or not forts:
                continue
            if partout:
                fort = max(forts, key=lambda m: puissance(grille(m, 0)[1]))
                trouve = bande.chercher(fort, 0, len(bande.reste), ecart)
                vers = trouve[0] - fort[1] * FINESSE if trouve else debut
            for m in forts:
                trouve = bande.autour(m, vers + m[1] * FINESSE, ecart)
                if trouve:
                    lieux[numero][m[1]] = trouve[0] - debut - m[1] * FINESSE, trouve[1]
            # Un morceau trop faible ou ambigu suit le plus proche morceau daté ; le reste dira s'il y est.
            for m in morceaux(clip) if lieux[numero] else ():
                proche = min(lieux[numero], key=lambda a: abs(a - m[1]))
                poser(numero, m, *lieux[numero][proche], True)
    commun = median([gain for lieu in lieux for _, gain in lieu.values()] or [1.0])
    for numero, (clip, _) in enumerate(voix):
        if not lieux[numero]:
            poser(numero, (clip, 0, len(clip) // FINESSE), 0, commun, False)

    def altere(passage):
        numero, _, decalage, gain, (clip, a, b) = passage
        rang, valeurs = grille((clip, a, b), voix[numero][1] + decalage + a * FINESSE)
        return gain**2 * puissance(valeurs) > AUDIBLE and bande.inexplique(
            rang, len(valeurs)
        )

    def prouve(passage):
        """Un passage audible et daté. À sa place, il doit en plus être entier : le reste y est faible."""
        numero, datee, decalage, gain, (clip, a, b) = passage
        rang, valeurs = grille((clip, a, b), voix[numero][1] + decalage + a * FINESSE)
        attendu = gain**2 * puissance(valeurs)
        reste = puissance(bande.reste[max(0, rang) : max(0, rang + len(valeurs))])
        return (
            datee
            and attendu > AUDIBLE
            and (abs(decalage) > ecart or reste <= RESTE * attendu)
        )

    # Un passage qui manque là où le reste de sa voix se trouve : il est cherché seul, autour de sa place.
    suites = [
        (cle, [p[4] for p in suite])
        for cle, suite in groupby(list(passages), key=lambda p: (altere(p), *p[:4]))
    ]
    passages.clear()
    for (a_chercher, numero, datee, decalage, gain), bouts in suites:
        clip, debut, fin = bouts[0][0], bouts[0][1], bouts[-1][2]
        fragment, prevu = (clip, debut, fin), voix[numero][1] + debut * FINESSE
        bande.poser(fragment, prevu + decalage, -gain)
        trouve = bande.autour(fragment, prevu, ecart) if a_chercher else None
        if trouve:
            decalage, gain, datee = trouve[0] - prevu, trouve[1], True
        poser(numero, fragment, decalage, gain, datee)

    verifies, doubles = [[] for _ in voix], []
    surs = [p for p in passages if prouve(p)]
    for (numero, _, decalage, gain), suite in groupby(surs, key=itemgetter(0, 1, 2, 3)):
        bouts = [p[4] for p in suite]
        debut = voix[numero][1]
        entier = bouts[0][0], bouts[0][1], bouts[-1][2]
        if (
            abs(decalage) > ecart
            and bande.part(entier, debut + entier[1] * FINESSE, ecart)
            >= PRESENTE * gain
        ):
            doubles.append(numero)
            continue
        verifies[numero] += [
            (debut + a * FINESSE, debut + b * FINESSE, decalage) for _, a, b in bouts
        ]
    datees = {p[0] for p in passages if p[1]}
    inexpliques = bande.inexpliques()
    for passage in passages:
        if altere(passage):
            numero, _, decalage, gain, decoupe = passage
            bande.rendre(
                decoupe, voix[numero][1] + decalage + decoupe[1] * FINESSE, gain
            )
    return (
        verifies,
        [n for n in range(len(voix)) if n not in datees],
        doubles,
        inexpliques,
    )


def instants_des_images(video):
    lu = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "frame=best_effort_timestamp_time", "-of", "json", str(video)],
            timeout=600,
        )
    )  # fmt: skip
    return [float(i["best_effort_timestamp_time"]) for i in lu["frames"]]


def changements(video, instants):
    """Instants où l'image change, n'importe où dans l'image."""
    filtre = (
        "format=gbrp,tblend=all_mode=difference,"
        f"scale={COLONNES}:{LIGNES}:flags=area,format=rgb24"
    )
    brut = ffmpeg("-i", str(video), "-map", "0:v:0", "-vf", filtre, "-fps_mode",
                  "passthrough", "-f", "rawvideo", "-")  # fmt: skip
    if len(brut) != VALEURS * (len(instants) - 1):
        raise ValueError("images et horodatages en nombre différent")
    return [
        instant
        for rang, instant in enumerate(instants[1:])
        if max(brut[rang * VALEURS : (rang + 1) * VALEURS]) > ECART_IMAGE
    ]


def reglage(film, video, reference=None):
    """Déclaration du film, tolérance retenue, ce qui manque pour s'y fier, et la mesure à afficher.

    Le film jugé ne peut ni élargir la tolérance de sa référence, ni en perdre un repère. Plus d'une
    image demande une déclaration figée avec un film rendu : celui de la référence s'il y en a une, car
    le film jugé peut récrire la sienne.
    """
    plan, manques = declaration(film), []
    fixee = plan["tolerance_s"]
    temoin = "le film de référence" if reference else "un film rendu"
    if reference and (reference[0] / SYNCHRO).is_file():
        avant = declaration(reference[0])
        fixee = min(fixee, avant["tolerance_s"])
        for champ in ("cuts_s", "images_s", "removed_refs"):
            perdus = [str(x) for x in avant[champ] if x not in plan[champ]]
            if perdus:
                manques.append(
                    f"{champ} : {', '.join(perdus)} déclaré par la référence, plus par ce film"
                )
    fixe = figee(*(reference or (film, video)))
    dite = f"tolérance de {fixee * 1000:.0f} ms"
    if fixee > UNE_IMAGE and not fixe:
        manques.append(f"{dite}, plus d'une image, non figée avec {temoin}")
    etat = f"figée avec {temoin}" if fixe else "non figée"
    return plan, fixee, manques, f"{dite}, {etat} ({plan['tolerance_origin']})"


def synchronisation(film, video, reference=None):
    """Défauts, manques et mesures : où le MP4 livré fait entendre et voir ce qui était prévu.

    `reference` : dossier et MP4 du film d'avant, dont la déclaration borne celle du film jugé.
    """
    problemes, sons, images = [], [], []
    film = Path(film)
    if not (film / SYNCHRO).is_file():
        return [], [f"{SYNCHRO} absent : ni tolérance ni repère déclaré"], ""
    try:
        plan, fixee, manques, mesure = reglage(film, video, reference)
        mesures = [mesure]
        tolerance = unites(fixee)
        coupes, vues = ([unites(t) for t in plan[c]] for c in ("cuts_s", "images_s"))
        une_piste_de_chaque(video)
        instants = instants_des_images(video)
        depart = unites(instants[0])
        fiche = json.loads((film / "provenance-manifest.json").read_text("utf-8"))
        scenes = [(s["scene_id"], s["narration"]) for s in fiche["scenes"]]
        if not all(is_ref(n["audio_ref"]) and is_time(n["start_s"]) for _, n in scenes):
            raise ValueError("voix ou instant illisible dans la fiche")
        places = [unites(n["start_s"]) + depart for _, n in scenes]
        son = son_date(video)
    except (
        KeyError,
        IndexError,
        TypeError,
        ValueError,
        OverflowError,
        OSError,
        subprocess.SubprocessError,
    ) as erreur:
        raison = f"champ absent {erreur}" if isinstance(erreur, KeyError) else erreur
        return [], [f"synchronisation non mesurable : {raison}"], ""

    def noter(nom, prevu, ecart):
        sens = (
            "écart"
            if abs(ecart) < FINESSE
            else "en retard de"
            if ecart > 0
            else "en avance de"
        )
        dit = (
            f"{nom} prévu {prevu / UNITE:.3f} s, mesuré {(prevu + ecart) / UNITE:.3f} s, "
            f"{sens} {abs(ecart) / UNITE * 1000:.0f} ms, tolérance {fixee * 1000:.0f} ms"
        )
        mesures.append(dit)
        if abs(ecart) > tolerance:
            problemes.append(dit)

    def clip(ref):
        try:
            return son_date(film / ref, FINESSE)
        except ValueError:
            return []

    voix = [(clip(n["audio_ref"]), place) for (_, n), place in zip(scenes, places)]
    fins = [place // FINESSE + len(c) // FINESSE for c, place in voix]
    bande = Bande(son, max([len(son), *fins]))
    verifies, perdues, doubles, inexpliques = dater(bande, voix, tolerance)
    for numero, passages in enumerate(verifies):
        nom = scenes[numero][0]
        if numero in perdues:
            manques.append(f"{nom} : voix sans repère fiable à aucun instant")
        if numero in doubles:
            manques.append(
                f"{nom} : voix trouvée ailleurs, mais quelque chose lui ressemble à sa place"
            )
        if passages:
            debut, _, ecart = max(passages, key=lambda p: abs(p[2]))
            noter(f"{nom} : voix", debut - depart, ecart)
        sons += [(a - depart, b - depart, ecart) for a, b, ecart in passages]

    for ref in plan["removed_refs"]:
        forts = audibles(clip(ref))
        # Sans limite de doute : présente deux fois, elle est encore là.
        lieux = [(m, bande.chercher(m, 0, len(bande.reste), math.inf)) for m in forts]
        restes = [
            f"{(lieu[0] + attaque(m) * FINESSE - depart) / UNITE:.3f} s"
            for m, lieu in lieux
            if lieu
        ]
        if restes:
            problemes.append(
                f"{ref} : voix retirée encore présente à {', '.join(restes)}"
            )
        elif not forts:
            manques.append(f"{ref} : voix retirée illisible ou muette")
        else:
            mesures.append(f"{ref} : voix retirée absente")
    autres = [
        f"{a / HERTZ - depart / UNITE:.3f} à {b / HERTZ - depart / UNITE:.3f} s"
        for a, b in inexpliques
    ]
    if autres:
        suite = f" et {len(autres) - 5} autre(s)" if len(autres) > 5 else ""
        manques.append(
            f"son différent des voix de la fiche : {', '.join(autres[:5])}{suite}"
        )

    try:
        tous = [unites(d) - depart for d in changements(video, instants)]
    except ValueError as erreur:
        tous = []
        manques.append(f"image : {erreur}")
    proches = [[d for d in tous if abs(d - prevu) <= unites(AUTOUR)] for prevu in vues]
    for prevu, trouves in zip(vues, proches):
        if len(trouves) != 1:
            manques.append(
                f"image : {len(trouves)} changement(s) autour de {prevu / UNITE:.3f} s, un seul attendu"
            )
        elif proches.count(trouves) > 1:
            manques.append(
                f"image : un seul changement pour plusieurs instants déclarés, dont {prevu / UNITE:.3f} s"
            )
        else:
            noter("image :", prevu, trouves[0] - prevu)
            images.append((prevu, prevu + 1, trouves[0] - prevu))

    # Chaque côté d'une coupe, puis chaque scène de la fiche : une coupe oubliée se voit ainsi.
    coupees = [0, *sorted(coupes), math.inf]
    jouees = [0, *(place - depart for place in places[1:]), math.inf]
    zones = [*pairwise(coupees), *pairwise(jouees)]
    for debut, fin in dict.fromkeys(zones):
        # Un repère prouve le côté où il est mesuré, pas celui où il était prévu ; à cheval, aucun.
        voix_ici = any(
            debut + ETALEMENT <= a + e and b + e <= fin - ETALEMENT for a, b, e in sons
        )
        image_ici = any(debut <= a + e + ARRONDI < fin for a, _, e in images)
        for quoi, mesure_ici in (("de voix", voix_ici), ("d'image", image_ici)):
            if not mesure_ici:
                jusque = "la fin" if fin == math.inf else f"{fin / UNITE:.3f} s"
                manques.append(
                    f"aucun repère {quoi} mesuré entre {debut / UNITE:.3f} s et {jusque}"
                )
        # Le son et l'image prévus du même côté doivent rester ensemble.
        ici = [
            [e for a, b, e in reperes if debut <= a and b <= fin]
            for reperes in (sons, images)
        ]
        seuls = all(abs(e) <= tolerance for e in (*ici[0], *ici[1]))
        pire = max((abs(a - b) for a in set(ici[0]) for b in ici[1]), default=0)
        if seuls and pire > tolerance:
            problemes.append(
                f"son et image séparés de {pire / UNITE * 1000:.0f} ms après {debut / UNITE:.3f} s, "
                f"tolérance {fixee * 1000:.0f} ms"
            )
    return problemes, manques, " ; ".join(mesures)


def comparer(avant, apres, changees=()):
    (fiche_a, video_a), (fiche_b, video_b) = lire(avant), lire(apres)
    noms = [s["scene_id"] for s in fiche_a["scenes"]]
    for nom in changees:
        if nom not in noms:
            raise ValueError(f"scene_inconnue:{nom}")
    ecarts, scenes = [], []
    duree_a, images_a = duree_et_images(video_a)
    duree_b, images_b = duree_et_images(video_b)
    if abs(duree_a - duree_b) > ECART_DUREE or images_a != images_b:
        ecarts.append(
            f"durée : {duree_a:.3f} s et {images_a} images, "
            f"puis {duree_b:.3f} s et {images_b} images"
        )
    debuts = [s["narration"]["start_s"] for s in fiche_a["scenes"]]
    if noms != [s["scene_id"] for s in fiche_b["scenes"]] or debuts != [
        s["narration"]["start_s"] for s in fiche_b["scenes"]
    ]:
        ecarts.append("scènes : liste ou débuts différents")
    if not ecarts:
        images, son = (
            ecarts_image(video_a, video_b),
            ecart_son(video_a, video_b, duree_a),
        )
        bornes = [0, *debuts[1:], duree_a + 1]
        for rang, nom in enumerate(noms):
            debut, fin = bornes[rang], bornes[rang + 1]
            image = max(images[round(debut * CADENCE) : round(fin * CADENCE)])
            niveau = dbfs(son[round(debut * ECHANTILLONS) : round(fin * ECHANTILLONS)])
            a, b = fiche_a["scenes"][rang], fiche_b["scenes"][rang]
            differences = []
            if image > ECART_IMAGE:
                differences.append(f"{nom} : image différente ({image} sur 255)")
            if niveau > ECART_SON_DBFS:
                differences.append(f"{nom} : son différent ({niveau:.0f} dBFS)")
            if any(a[cle] != b[cle] for cle in ("narration", "caption")):
                differences.append(f"{nom} : texte ou repères différents")
            # La fiche dit ce qui était voulu ; seul le film dit ce qui a été rendu.
            rendue = image > ECART_IMAGE or niveau > ECART_SON_DBFS
            if nom not in changees:
                ecarts += differences
            elif not rendue:
                ecarts.append(
                    f"{nom} : annoncée changée, aucun changement dans le film"
                )
            scenes.append(
                {
                    "scene": nom,
                    "annoncee_changee": nom in changees,
                    "ecart_image": image,
                    "ecart_son_dbfs": None if niveau == -math.inf else round(niveau, 1),
                    "differences": differences,
                }
            )
    textes_a, textes_b = (
        [f["film"]["transcript_ref"], *f["film"]["caption_refs"]]
        for f in (fiche_a, fiche_b)
    )
    if textes_a != textes_b:
        ecarts.append("sous-titres ou transcription : liste différente")
    else:
        ecarts += [
            f"{nom} : contenu différent"
            for nom in textes_a
            if hors_scenes(avant, fiche_a, nom, changees)
            != hors_scenes(apres, fiche_b, nom, changees)
        ]
    decales, non_verifies, mesures = [], [], ""
    # Un défaut présent des deux côtés ne fait aucune différence : un film qui déclare ses repères, ou
    # dont la référence les déclare, est toujours mesuré.
    if changees or (apres / SYNCHRO).is_file() or (avant / SYNCHRO).is_file():
        decales, non_verifies, mesures = synchronisation(
            apres, video_b, (avant, video_a)
        )
        ecarts += decales
    return {
        "statut": "FAIL" if ecarts else "UNVERIFIED" if non_verifies else "PASS",
        "duree_s": [duree_a, duree_b],
        "images": [images_a, images_b],
        "scenes": scenes,
        "ecarts": ecarts,
        "synchronisation": {"non_verifie": non_verifies, "mesures": mesures},
    }


def main():
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyseur.add_argument("avant", type=Path)
    analyseur.add_argument("apres", type=Path)
    analyseur.add_argument("--rapport", type=Path, required=True)
    analyseur.add_argument("--changee", action="append", default=[], metavar="SCENE")
    options = analyseur.parse_args()
    try:
        if options.rapport.exists():
            raise ValueError("rapport_deja_present")
        rapport = comparer(
            options.avant.resolve(), options.apres.resolve(), options.changee
        )
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as erreur:
        print(json.dumps({"statut": "FAIL", "raison": str(erreur)}, ensure_ascii=False))
        return 1
    write_text(
        options.rapport, json.dumps(rapport, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
    return {"FAIL": 1, "UNVERIFIED": 2, "PASS": 0}[rapport["statut"]]


if __name__ == "__main__":
    sys.exit(main())
