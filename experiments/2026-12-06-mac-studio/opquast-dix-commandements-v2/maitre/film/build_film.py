"""Monte le film du maître de la qualité : plans, textes, sous-titres et bande sonore."""

import importlib.util
import json
import re
import wave
from pathlib import Path

import numpy as np
import soundfile as sf

from repliques import CMD

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extrait", HERE.parents[1] / "extrait/build_extrait.py")
extrait = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extrait)
RATE = 48000
clips = json.loads((HERE / "narration-synthesis.json").read_text())["clips"]
times = json.loads((HERE / "word-times.json").read_text())

# Silence après chaque réplique, en secondes : par défaut 0,4.
PAUSE = {"o3": 3.5, "o4": 0.5, "o5": 1.3, "o7": 1.6, "c1d": 1.0, "c2b": 0.7, "c2d": 1.0, "k1": 0.9, "k3": 1.4, "e3": 1.0, "z1": 1.8, "f1": 1.0, "q2": 0.8, "q3": 1.6, "x1": 1.3, "x2": 1.2}
PAUSE |= {f"c{n}": 0.75 for n in range(1, 11)} | {f"c{n}b": 1.0 for n in range(3, 11)} | {k: 0.9 for k in ("s4", "m4", "a3", "r3", "t2")}
BEFORE = {f"c{n}": 0.35 for n in range(1, 11)}
T, END, t = {}, {}, 1.6
for clip in clips:
    t += BEFORE.get(clip["key"], 0)
    T[clip["key"]] = round(t, 2)
    t += clip["duration_s"]
    END[clip["key"]] = t
    t += PAUSE.get(clip["key"], 0.4)
REPRISE = round(t, 2)
CREDITS = REPRISE + 3.2
DURATION = round(CREDITS + 6.5, 1)
T |= {"debut": 0, "reprise": REPRISE, "generique": CREDITS, "fin": DURATION}


def word(key, start):
    """Instant, dans le film, du premier mot entendu qui commence par `start`."""
    for heard, begin, _ in times[f"voix/{key}.wav"]:
        if re.sub(r"\W", "", heard.lower()).startswith(start):
            return T[key] + begin
    raise SystemExit(f"mot introuvable : {key} {start}")


def focus(x, y, s):
    """Cadre l'image sur le point (x, y), sans montrer ses bords."""
    edge = (s - 1) * 50
    return (s, *(max(-edge, min(edge, (0.5 - v) * s * 100)) for v in (x, y)))


W = focus(0.5, 0.5, 1.0)
NEAR = focus(0.5, 0.45, 1.08)
# Réplique ou instant, image, cadre de départ, cadre d'arrivée. Un plan dure jusqu'au suivant.
PLAN = [
    ("debut", "m01", focus(0.5, 0.1, 1.5), W),
    ("o1", "m01", focus(0.72, 0.5, 1.5), focus(0.77, 0.5, 1.95)),
    ("o2", "m02", focus(0.45, 0.4, 1.02), focus(0.35, 0.36, 1.35)),
    ("o3", "f01", W, focus(0.5, 0.35, 1.25)),
    (END["o3"] + 0.2, "f01", focus(0.6, 0.45, 1.3), focus(0.7, 0.55, 1.6)),
    ("o4", "f02", focus(0.3, 0.6, 1.5), focus(0.3, 0.6, 1.6)),
    (word("o4", "non"), "f02", focus(0.72, 0.35, 1.5), focus(0.72, 0.35, 1.6)),
    (word("o4", "raison"), "f02", NEAR, W),
    ("o5", "f03", focus(0.55, 0.45, 1.6), W),
    ("o6", "m01", focus(0.77, 0.5, 2.1), focus(0.77, 0.5, 1.8)),
    ("o7", "m01", focus(0.45, 0.4, 1.35), W),
    ("c1", "m03", focus(0.4, 0.45, 1.12), W),
    ("c1a", "m04", focus(0.85, 0.45, 1.7), focus(0.6, 0.45, 1.05)),
    ("c1b", "m04", focus(0.25, 0.4, 1.35), focus(0.27, 0.36, 1.85)),
    ("c1c", "m01", focus(0.77, 0.5, 1.8), focus(0.77, 0.5, 2.0)),
    ("c1d", "m01", focus(0.37, 0.38, 1.8), focus(0.37, 0.38, 1.6)),
    ("c2a", "f04", focus(0.5, 0.4, 1.5), W),
    ("c2", "m03", focus(0.4, 0.45, 1.12), W),
    ("c2b", "f04", focus(0.22, 0.55, 1.7), focus(0.22, 0.55, 1.85)),
    (word("c2b", "le") + 0.01, "f04", focus(0.22, 0.55, 1.7), focus(0.22, 0.55, 1.85)),
    (word("c2b", "moteur") - 0.15, "f04", focus(0.75, 0.55, 1.7), focus(0.75, 0.55, 1.85)),
    (word("c2b", "quel"), "f04", NEAR, W),
    ("c2c", "f04", focus(0.5, 0.4, 1.9), focus(0.5, 0.36, 2.2)),
    ("c2d", "m02", focus(0.6, 0.4, 1.3), focus(0.5, 0.4, 1.05)),
    ("c3a", "f05", W, focus(0.53, 0.47, 1.5)),
    ("c3", "m03", focus(0.4, 0.45, 1.12), W),
    ("c3b", "f06", focus(0.4, 0.4, 1.35), W),
    ("c4a", "f07", focus(0.42, 0.45, 1.6), W),
    ("c4", "m03", focus(0.4, 0.45, 1.12), W),
    ("c4b", "f07", focus(0.6, 0.5, 1.5), focus(0.7, 0.45, 1.7)),
    (word("c4b", "dans"), "f08", focus(0.63, 0.33, 1.8), W),
    ("c5a", "f09", focus(0.43, 0.45, 1.6), W),
    ("c5", "m03", focus(0.4, 0.45, 1.12), W),
    ("c5b", "f09", W, focus(0.43, 0.45, 1.3)),
    (word("c5b", "trop"), "f09", focus(0.85, 0.55, 1.7), focus(0.87, 0.55, 2.0)),
    ("c6a", "f10", focus(0.5, 0.35, 1.3), W),
    ("c6", "m03", focus(0.4, 0.45, 1.12), W),
    ("c6b", "f10", focus(0.18, 0.45, 1.6), focus(0.18, 0.45, 1.75)),
    (word("c6b", "les") + 1.15, "f10", focus(0.83, 0.45, 1.6), focus(0.83, 0.42, 1.8)),
    (word("c6b", "sans"), "f10", NEAR, W),
    ("c7a", "f11", focus(0.4, 0.2, 1.8), focus(0.4, 0.25, 1.4)),
    ("c7", "m03", focus(0.4, 0.45, 1.12), W),
    ("c7b", "f11", focus(0.2, 0.6, 1.8), focus(0.25, 0.55, 1.5)),
    (word("c7b", "ces"), "f11", focus(0.5, 0.5, 1.2), W),
    ("c8a", "f12", focus(0.8, 0.45, 1.9), focus(0.75, 0.5, 1.6)),
    ("c8", "m03", focus(0.4, 0.45, 1.12), W),
    ("c8b", "f12", focus(0.35, 0.4, 1.5), W),
    ("c9a", "f13", focus(0.8, 0.4, 1.7), focus(0.6, 0.4, 1.2)),
    ("c9", "m03", focus(0.4, 0.45, 1.12), W),
    ("c9b", "f13", focus(0.4, 0.5, 1.15), focus(0.12, 0.6, 1.8)),
    ("c10a", "f14", focus(0.27, 0.6, 1.45), focus(0.27, 0.5, 1.2)),
    ("c10", "m03", focus(0.4, 0.45, 1.12), W),
    ("c10b", "f14", focus(0.27, 0.5, 1.2), W),
    ("k1", "f15", W, W),
    ("k2", "m01", focus(0.77, 0.5, 1.8), focus(0.77, 0.5, 2.0)),
    ("k3", "f16", W, W),
    ("s1", "f01", focus(0.5, 0.4, 1.1), focus(0.5, 0.36, 1.3)),
    ("s2", "f26", NEAR, W),
    ("s3", "f17", W, W),
    ("s4", "f17", focus(0.42, 0.35, 1.4), focus(0.42, 0.33, 1.7)),
    ("m1", "f18", W, focus(0.45, 0.4, 1.2)),
    ("m2", "f26", focus(0.6, 0.5, 1.1), W),
    ("m3", "f18", focus(0.75, 0.55, 1.6), focus(0.45, 0.35, 1.2)),
    ("m4", "m02", focus(0.35, 0.36, 1.3), focus(0.5, 0.4, 1.02)),
    ("a1", "f19", focus(0.85, 0.5, 1.7), focus(0.85, 0.5, 1.5)),
    ("a2", "f19", focus(0.82, 0.5, 1.5), focus(0.7, 0.5, 1.2)),
    ("a3", "f19", focus(0.2, 0.5, 1.5), W),
    ("r1", "f01", W, focus(0.65, 0.5, 1.3)),
    ("r2", "f20", focus(0.3, 0.55, 1.6), W),
    ("r3", "f08", focus(0.63, 0.33, 1.6), W),
    ("t1", "f21", focus(0.1, 0.4, 1.4), focus(0.8, 0.4, 1.4)),
    ("t2", "f26", NEAR, W),
    ("e1", "m01", W, focus(0.4, 0.4, 1.3)),
    ("e2", "f26", W, W),
    ("e3", "f22", focus(0.5, 0.6, 1.5), W),
    ("z1", "f23", W, W),
    ("f1", "f24", W, W),
    ("q1", "f01", focus(0.5, 0.35, 1.25), W),
    ("q2", "f24", W, W),
    ("q3", "f25", focus(0.45, 0.4, 1.3), W),
    ("x1", "f26", focus(0.7, 0.45, 1.3), W),
    ("x2", "f27", W, focus(0.5, 0.4, 1.2)),
    ("reprise", "m03", focus(0.4, 0.45, 1.12), W),
    ("generique", "m01", W, focus(0.5, 0.2, 1.15)),
]
LEAD = {f"c{n}": 0.5 for n in range(1, 11)}
at = lambda k: k if isinstance(k, float) else max(0, round(T[k] - (LEAD.get(k, 0.15) if k not in ("reprise", "generique", "debut") else 0), 2))
marks = [(at(k), image, a, b) for k, image, a, b in PLAN]
marks = [m for i, m in enumerate(marks) if i + 1 == len(marks) or marks[i + 1][0] - m[0] > 0.3]
SHOTS = [(m[1], m[0], marks[i + 1][0] if i + 1 < len(marks) else DURATION, m[2], m[3]) for i, m in enumerate(marks)]
assert all(a[2] == b[1] and a[2] > a[1] for a, b in zip(SHOTS, SHOTS[1:]))


def cut(key):
    """Fin du plan qui montre la réplique `key`."""
    return min(s[1] for s in SHOTS if s[1] > T[key])


def after(key, following):
    return at(following)


TEXTS = []
TOP_RIGHT = "left:auto;right:70px;top:54px;"


def typo(s):
    """Apostrophe courbe et espaces insécables de la typographie française."""
    s = re.sub(r" ([?!:;»=])", "\u00a0\\1", s.replace("'", "’"))
    return re.sub(r"([«✓✕]|n°) ", "\\1\u00a0", s)


def text(kind, start, stop, html, words=None, style=""):
    TEXTS.append((kind, round(start, 2), round(stop, 2), typo(html), words, style))


def box(x, y, width, size=None):
    return f"left:{x - width / 2:.0f}px;top:{y}px;width:{width}px;" + (f"font-size:{size}px;" if size else "")


text("plate", word("o1", "la"), at("o2"), "« La navigation doit être intuitive. »")
for i, n in enumerate("321"):
    text("count", END["o3"] + 0.3 + i, END["o3"] + 1.25 + i, n)
text("plate good", T["o4"], word("o4", "non"), "Oui !")
text("plate bad", word("o4", "non"), word("o4", "raison"), "Non !")
text("plate bad", T["o5"] + 0.2, at("o6"), "✕ « La navigation doit être intuitive. »")
text("title small", T["o7"] + 0.2, at("c1"), "Les dix commandements d'une règle Opquast", None, "width:1400px;margin-left:-700px")

for n, (_, quote) in CMD.items():
    key, quote = f"c{n}", quote.rstrip(".")
    nxt = clips[[c["key"] for c in clips].index(key) + 1]["key"]
    heard = []
    for w, begin, _ in times[f"voix/{key}.wav"]:
        heard += [begin] * len(re.findall(r"\w+", w))
    tokens, begins = 2, []
    for w in quote.split():
        begins.append(heard[min(tokens, len(heard) - 1)])
        tokens += len(re.findall(r"\w+", w))
    text("numeral", T[key] - 0.1, at(nxt), str(n))
    text("stone", T[key] + begins[0], at(nxt), quote, [round(b - begins[0], 2) for b in begins], f"font-size:{84 if len(quote) < 62 else 68}px")

text("plate", T["c1a"] + 1.0, at("c1b"), "« Les liens sont vérifiés chaque semaine. »")
text("plate bad", word("c1b", "le"), at("c1c"), "✕ Impossible à voir en ligne")
text("plate", T["c1c"] + 0.85, at("c1d"), "« Le site est exempt de liens morts. »")
text("plate good", T["c1d"] + 0.9, at("c2a"), "✓ Tout le monde peut le constater")
text("plate", T["c2a"] + 0.4, at("c2"), "« Un plan du site et un moteur de recherche. »")
text("plate good", T["c2b"] + 0.3, word("c2b", "moteur") - 0.15, "✓ Plan du site")
text("plate bad", word("c2b", "moteur"), word("c2b", "quel"), "✕ Moteur de recherche")
text("plate", T["c2c"] + 0.6, at("c2d"), "À moitié respectée ?")
text("plate good", T["c2d"] + 0.3, at("c3a"), "Une règle = un seul objectif")
text("plate", T["c3a"] + 0.2, at("c3"), "« Fluidifier la synergie de l'expérience. »")
text("plate good", T["c3b"] + 0.1, at("c4a"), "Claire, précise et simple")
text("plate", T["c4a"] + 0.2, at("c4"), "« C'est la loi de mon pays ! »")
text("plate good", word("c4b", "dans"), at("c5a"), "Une règle pour le monde entier")
text("plate", T["c5a"] + 0.2, at("c5"), "« Tous les sites en hologramme ! »")
text("plate bad", word("c5b", "trop"), at("c6a"), "Bonne idée, mais trop tôt")
text("plate", T["c6a"] + 0.2, at("c6"), "« Tous les liens dans une nouvelle fenêtre ! »")
text("plate bad", word("c6b", "sans"), at("c7a"), "Pas de consensus, pas de règle")
text("plate right", T["c7a"] + 1.2, at("c7"), "« Premier niveau,<br>pour tout le monde ! »")
text("plate right", word("c7b", "ces"), at("c8a"), "Niveaux supprimés depuis<br>de la liste principale")
text("plate bad", T["c8a"] + 0.2, at("c8"), "« Cette règle est nulle ! »")
text("plate good", word("c8b", "mieux"), at("c9a"), "Que proposes-tu de mieux ?")
text("plate", T["c9a"] + 0.2, at("c9"), "« Les experts seront impressionnés ! »")
text("plate right", T["c9b"] + 0.4, at("c10a"), "Que gagne la personne<br>qui utilise le site ?")
text("plate right", T["c10a"] + 0.2, at("c10"), "« Sur mon site, ça marche ! »")
text("plate", word("c10b", "à"), at("k1"), "Et sur tous les autres ?")

pillars = [("Universelle", "univers"), ("Utile", "utile"), ("Vérifiable", "vérif"), ("Réaliste", "réal"), ("Unique", "uniq"), ("Sans chiffre arbitraire", "chiffre")]
for x, (label, w) in zip((0.142, 0.286, 0.427, 0.572, 0.72, 0.859), pillars):
    text("label", word("k1", w), at("k2"), label, None, box(x * 1920, 150 if len(label) > 12 else 190, 262, 38))
text("title small", T["k1"] + 1.4, at("k2"), "Six critères")
smart = word("k3", "smart")
NAMES = ["Spécifique", "Mesurable", "Atteignable", "Pertinente", "Tenable dans le temps"]
for i, (x, letter, name) in enumerate(zip((0.122, 0.307, 0.495, 0.681, 0.873), "SMART", NAMES)):
    text("letter", smart + 0.14 * i, at("s1"), letter, None, box(x * 1920, 330, 280))
    text("engraved", smart + 0.7 + 0.14 * i, at("s1"), name, None, box(x * 1920, 640, 290, 42))
for letter, name, first, following in zip("SMART", ["Spécifique", "Mesurable", "Atteignable", "Pertinente <small>(« relevant » en anglais)</small>", "Tenable dans le temps"], ("s1", "m1", "a1", "r1", "t1"), ("m1", "a1", "r1", "t1", "e1")):
    text("step", T[first] + 0.1, at(following), f"<b>{letter}</b>{name}")
RULE = "« Il est possible de revenir<br>à la page d'accueil<br>depuis toutes les pages. »"
text("rule", T["s2"] + 0.1, at("s3"), "« La navigation<br>doit être intuitive. »")
for label, w, x, y in (("Les liens", "les", 0.13, 440), ("L'accueil", "accueil", 0.51, 235), ("La position", "position", 0.75, 440)):
    heard = [b for h, b, _ in times["voix/s3.wav"] if w in h.lower()][0]
    text("label", T["s3"] + heard, at("s4"), label, None, box(x * 1920, y, 290, 46))
text("rule", T["s4"] + 0.2, at("m1"), "« On retrouve facilement l'accueil. »")
text("rule bad", word("m1", "facil"), at("m2"), "« Facilement » : une opinion, pas un fait", None, TOP_RIGHT)
text("rule", T["m2"] + 0.1, at("m3"), RULE)
text("rule bad", T["m3"] + 0.2, at("m4"), "Une page sans retour = non respectée", None, TOP_RIGHT)
text("rule", T["m4"] + 0.3, at("a1"), "Un chiffre ? Seulement s'il vient<br>d'un standard international", None, TOP_RIGHT)
text("rule", T["a2"] + 0.1, at("a3"), "Un lien vers l'accueil sur chaque page")
text("rule good", T["a3"] + 0.2, at("r1"), "✓ Boutique, journal, service public")
text("rule", T["r2"] + 0.1, at("r3"), "Aider la personne perdue", None, TOP_RIGHT)
text("rule good", T["r3"] + 0.1, at("t1"), "✓ Utile dans tous les pays", None, TOP_RIGHT)
text("rule", word("t1", "dans") + 1.5, at("t2"), "Encore valable dans cinq ans ?")
text("rule good", T["t2"] + 0.4, at("e1"), "✓ Un résultat,<br>pas une technologie")
text("plate", T["e1"] + 0.2, at("e2"), "La contre-épreuve")
text("plate good", T["e2"] + 0.2, at("e3"), "Toutes les pages : ✓ respectée", None, "font-size:50px")
text("plate bad", word("e2", "une"), at("e3"), "Une page oubliée : ✕ non respectée", None, "top:220px;font-size:50px")
text("plate good", T["e3"] + 0.1, at("z1"), "Deux personnes,<br>un seul verdict", None, "left:50px;font-size:54px")
text("stone", T["z1"], at("f1"), "Il est possible de revenir à la page d'accueil depuis toutes les pages.", None, "left:470px;width:980px;top:215px;font-size:70px")
text("stamp", word("z1", "mot"), at("f1"), "Règle Opquast n° 155")
columns = (0.153, 0.385, 0.617, 0.848)
for x, label, w in zip(columns, ("Libellé", "Objectif", "Mise en œuvre", "Contrôle"), ("libell", "objectif", "mise", "contr")):
    begin = [b for h, b, _ in times["voix/f1.wav"] if w in h.lower()][0]
    text("engraved", T["f1"] + begin, at("q1"), label, None, box(x * 1920, 420, 340, 54))
text("title small", T["f1"] + 0.3, at("q1"), "La fiche d'une règle")
text("title small", T["q1"] + 0.8, at("q2"), "Quatre questions")
for x, label, w in zip(columns, ("Quel préjudice évité ?", "Quel résultat observable ?", "Quel contrôle pour un même verdict ?", "Quelle objection a changé la règle ?"), ("préjudice", "résultat", "contr", "objection")):
    text("engraved", word("q2", w), at("q3"), label, None, box(x * 1920, 360, 330, 46))
text("plate good", word("q3", "partag"), at("x1"), "✓ Une règle partageable")
text("plate", word("x1", "le"), at("x2"), "« Le site doit être joli ! »")
text("numeral", REPRISE + 0.1, CREDITS, "1")
text("stone", REPRISE + 0.5, CREDITS, CMD[1][1].rstrip("."), None, "font-size:84px")
text("credits", CREDITS + 0.2, DURATION, "Les dix commandements : « Le côté Opquast de la force », Opquast, 12\u00a0juillet\u00a02005.<br>Critères et règle n° 155 : checklists.opquast.com.<br>SMART : aide-mémoire ajouté pour ce film.<br>Images et voix de synthèse.")


def soundtrack(path):
    n = int(DURATION * RATE)
    bed, voice = np.zeros(n), np.zeros(n)

    def add(track, when, sound):
        i = int(when * RATE)
        m = min(len(sound), n - i)
        if m > 0:
            track[i : i + m] += sound[:m]

    def note(freq, level, length=1.1, decay=5):
        x = np.arange(int(length * RATE)) / RATE
        return level * np.exp(-x * decay) * np.minimum(1, x / 0.004) * (np.sin(2 * np.pi * freq * x) + 0.35 * np.sin(2 * np.pi * freq * 4 * x) * np.exp(-x * 22))

    # Musique : quatre accords qui tournent, mélodie tirée au sort une fois pour toutes, silences réguliers.
    rng = np.random.default_rng(12)
    chords = [(146.83, (293.66, 369.99, 440.0)), (123.47, (293.66, 369.99, 493.88)), (98.0, (293.66, 392.0, 493.88)), (110.0, (329.63, 440.0, 554.37))]
    for bar in range(int((DURATION - 3) / 2.4)):
        root, tones = chords[bar % 4]
        start = 0.2 + 2.4 * bar
        add(bed, start, note(root, 0.035, 2.2, 1.6))
        for k in range(4):
            if bar % 16 < 12 and rng.random() < 0.72:
                add(bed, start + 0.6 * k, note(tones[rng.integers(3)] * rng.choice([1, 1, 2]), 0.02))
    x = np.arange(int(3.5 * RATE)) / RATE
    gong = 0.11 * np.exp(-x * 1.5) * np.minimum(1, x / 0.01) * sum(np.sin(2 * np.pi * f * x) * a for f, a in ((98, 1), (147.6, 0.6), (211, 0.4), (329, 0.2)))
    for k in [*(at(f"c{i}") for i in range(1, 11)), REPRISE, at("z1")]:
        add(bed, k, gong)
    for i in range(3):
        add(bed, END["o3"] + 0.3 + i, note(440, 0.12, 0.6, 9))
    for kind, start, *_ in TEXTS:
        tones = (220, 174.6) if "bad" in kind else (587.33, 880) if "good" in kind else (740,) if kind in ("letter", "label", "engraved") else ()
        for i, f in enumerate(tones):
            add(bed, start + 0.14 * i, note(f, 0.07 if len(tones) > 1 else 0.035))
    crash = rng.standard_normal(int(0.9 * RATE)) * np.exp(-np.arange(int(0.9 * RATE)) / RATE * 7) * 0.10
    add(bed, T["o5"] - 0.1, np.convolve(crash, np.ones(8) / 8, "same"))
    for clip in clips:
        data, rate = sf.read(HERE / clip["audio_ref"])
        assert rate == RATE and data.ndim == 1
        add(voice, T[clip["key"]], data)
    bed *= np.minimum(1, (DURATION - np.arange(n) / RATE) / 2)
    mix = 1.25 * (voice + bed)
    peak = np.abs(mix).max()
    mix *= min(1, 0.84 / peak)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(np.int16(mix * 32767).tobytes())


extrait.STARTS = [T[c["key"]] for c in clips]
cues = extrait.captions([{"narration": c} for c in clips], times)
for cue in cues:
    cue["who"] = [c["who"] for c in clips if cue["start"] >= T[c["key"]] - 0.01][-1]
    cue["lines"] = [typo(line) for line in cue["lines"]]
for a, b in zip(cues, cues[1:]):
    a["end"] = min(a["end"], b["start"])
assert all(c["end"] > c["start"] for c in cues), [c for c in cues if c["end"] <= c["start"]]
(HERE / "captions.srt").write_text("\n".join(f"{i}\n{extrait.clock(c['start'], ',')} --> {extrait.clock(c['end'], ',')}\n" + "\n".join(c["lines"]) + "\n" for i, c in enumerate(cues, 1)))
soundtrack(HERE / "bande-son.wav")
page = (HERE / "index.template.tpl").read_text()
for key, value in {
    "__DURATION__": str(DURATION),
    "__AUDIO__": f'<audio id="mix" src="bande-son.wav" data-start="0" data-duration="{DURATION}" data-track-index="1"></audio>',
    "__SHOTS__": json.dumps(SHOTS),
    "__TEXTS__": json.dumps(TEXTS, ensure_ascii=False),
    "__CUES__": json.dumps(cues, ensure_ascii=False),
    "__IMAGES__": "\n".join(f'<img class="shot" id="{n}" src="images/{n}.png" alt="">' for n in sorted({s[0] for s in SHOTS})),
}.items():
    page = page.replace(key, value)
(HERE / "index.html").write_text(page)
(HERE / "reperes.json").write_text(json.dumps(T, indent=1))
print(json.dumps({"status": "PASS", "duration_s": DURATION, "plans": len(SHOTS), "textes": len(TEXTS), "sous_titres": len(cues)}))
