"""Monte l'extrait : place les voix, les plans, les textes, les sous-titres et la bande sonore."""

import json
import re
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STARTS = [1.5, 15.9, 26.0, 33.2, 53.6, 74.0]
DURATION = 95.5
RATE = 48000
A, B, C, D, E, F = STARTS

# image, début, fin, (échelle, x, y) de départ et d'arrivée en pour cent ; « shake » secoue la caméra
SHOTS = [
    ("p01", 0, A + 4.55, (1.0, 0, 0), (1.5, 0, -8)),
    ("p02", A + 4.55, A + 7.9, (1.25, 4, 0), (1.12, -4, 0)),
    ("p03", A + 7.9, 15.8, (1.02, 0, 0), (1.45, 0, -2)),
    ("p02", 15.8, B + 4.0, (1.35, 6, -4), (1.2, -6, -4)),
    ("p03", B + 4.0, B + 7.3, (1.18, 0, 0), (1.0, 0, 0)),
    ("p13", B + 7.3, C - 0.1, (1.0, 0, 0), (1.35, 0, 0), "shake"),
    ("p04", C - 0.1, C + 4.3, (1.25, -12.4, 4), (1.28, -13.9, 1)),
    ("p06", C + 4.3, D - 0.3, (1.05, 0, 0), (1.3, 3, 0)),
    ("p05", D - 0.3, D + 5.5, (1.0, 0, 0), (1.07, 0, 0)),
    ("p07", D + 5.5, D + 11.6, (1.3, 9, 0), (1.3, -9, 0)),
    ("p08", D + 11.6, E - 0.4, (1.0, 0, 0), (1.35, 0, 0)),
    ("p05", E - 0.4, E + 5.75, (1.07, 0, 0), (1.0, 0, 0)),
    ("p09", E + 5.75, E + 12.6, (1.0, 0, 0), (1.22, 0, 0)),
    ("p09", E + 12.6, E + 14.4, (1.5, 0, 0), (1.7, 0, 0)),
    ("p10", E + 14.4, F - 0.4, (1.25, 0, 0), (1.02, 0, 0)),
    ("p11", F - 0.4, F + 9.4, (1.08, 2, 0), (1.25, -3, 0)),
    ("p06", F + 9.4, F + 11.4, (1.3, 3, 0), (1.05, 0, 0)),
    ("p12", F + 11.4, DURATION, (1.9, 0, 30), (1.15, 0, 5)),
]

# classe, début, fin, texte ; les mots « a|b » apparaissent un à un, à partir des instants donnés
TEXTS = [
    ("carve center", A, A + 4.4, "« La navigation doit être intuitive. »", [0, 0.5, 1.06, 1.3, 1.62, 1.62, 1.62]),
    ("small top", A + 4.8, A + 7.8, "Le dernier site visité ?", None),
    ("carve band", A + 8.0, 12.4, "Règle respectée ?", None),
    ("count", 12.5, 13.5, "3", None),
    ("count", 13.5, 14.5, "2", None),
    ("count", 14.5, 15.5, "1", None),
    ("verdict left yes", B + 0.85, B + 7.3, "OUI", None),
    ("verdict right no", B + 3.4, B + 7.3, "NON", None),
    ("small top", B + 4.1, B + 7.3, "Deux verdicts. Aucune preuve.", None),
    ("title low", C + 2.8, C + 4.3, "Les dix commandements", None),
    ("numeral", D, D + 5.5, "I", None),
    ("stone", D + 2.0, D + 5.5, "Des bonnes pratiques vérifiables en ligne tu proposeras", [0, .1, .5, .86, 1.5, 1.8, 2.0, 2.28]),
    ("plate top", D + 6.6, D + 11.6, "« Le site est exempt de liens morts. »", None),
    ("mark good", D + 9.6, D + 11.6, "✓ On peut le constater", None),
    ("plate top", D + 13.0, E - 0.5, "« Les liens sont vérifiés chaque semaine. »", None),
    ("mark bad", D + 17.1, E - 0.5, "✕ Personne ne peut le voir", None),
    ("numeral", E, E + 5.75, "II", None),
    ("stone", E + 2.08, E + 5.75, "L’évaluation de la conformité tu anticiperas", [0, .6, .82, 1.04, 2.02, 2.14]),
    ("half left good", E + 9.7, E + 12.6, "✓ Respectée", None),
    ("half right bad", E + 11.2, E + 12.6, "✕ Non respectée", None),
    ("title center", E + 12.7, E + 14.4, "Quel verdict ?", None),
    ("half left", E + 15.2, F - 0.5, "Règle 1 : un objectif", None),
    ("half right", E + 15.6, F - 0.5, "Règle 2 : un objectif", None),
    ("letter", F + 0.3, F + 3.2, "M", None),
    ("lettername", F + 2.0, F + 3.2, "mesurable", None),
    ("plate top", F + 4.5, F + 9.4, "« On retrouve <s>facilement</s> l’accueil. »", None),
    ("mark bad", F + 7.9, F + 9.4, "Une opinion", None),
    ("plate top wide", F + 11.5, DURATION - 1.2, "« Il est possible de revenir à la page d’accueil <b>depuis toutes les pages.</b> »", None),
    ("mark good low", F + 15.6, DURATION - 1.2, "✓ Un fait, vérifiable par tout le monde", None),
]
STRIKE = F + 7.06
HITS = [0.4, B + 0.85, B + 3.4, D - 0.3, E - 0.4, F - 0.4, F + 11.4]
BOOM = B + 7.3


def pieces(text):
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        words, lines = sentence.split(), [""]
        # Les deux-points et points d'interrogation ne commencent jamais une ligne.
        joined = re.sub(r" ([:?!;])", " \\1", " ".join(words)).split(" ")
        for word in joined:
            trial = f"{lines[-1]} {word}".strip()
            if len(trial) > 42:
                lines.append(word)
            else:
                lines[-1] = trial
        out += [lines[i : i + 2] for i in range(0, len(lines), 2)]
    return out


def captions(scenes, times):
    cues = []
    for scene, start in zip(scenes, STARTS):
        ref = scene["narration"]["audio_ref"]
        heard = [w for w in times[ref] if re.search(r"\w", w[0])]
        parts = pieces(scene["narration"]["text"])
        counts = [len(re.findall(r"\w+", " ".join(p))) for p in parts]
        heard_count = [max(1, len(re.findall(r"\w+", w[0]))) for w in heard]
        marks = []
        for w, n in zip(heard, heard_count):
            marks += [w[1]] * n
        done = 0
        begins = []
        for n in counts:
            begins.append(marks[min(done, len(marks) - 1)])
            done += n
        for i, part in enumerate(parts):
            stop = begins[i + 1] if i + 1 < len(parts) else scene["narration"]["duration_s"] + 0.2
            cues.append({"start": round(start + begins[i], 3), "end": round(start + stop, 3), "lines": part})
    return cues


def soundtrack(path):
    t = np.arange(int(DURATION * RATE)) / RATE
    rng = np.random.default_rng(7)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 17)
    mix = 0.012 * swell * (np.sin(2 * np.pi * 55 * t) + 0.7 * np.sin(2 * np.pi * 82.5 * t) + 0.4 * np.sin(2 * np.pi * 110.4 * t))

    def add(at, sound):
        i = int(at * RATE)
        n = min(len(sound), len(mix) - i)
        mix[i : i + n] += sound[:n]

    def thud(length, level, low):
        x = np.arange(int(length * RATE)) / RATE
        body = np.sin(2 * np.pi * (low * x + 12 * (1 - np.exp(-9 * x)) / 9 * 4))
        dust = np.convolve(rng.normal(size=len(x)), np.ones(40) / 40, "same")
        return level * np.exp(-x * 5 / length) * (body + 1.6 * dust) * np.minimum(1, x / 0.004)

    def chisel():
        x = np.arange(int(0.16 * RATE)) / RATE
        ring = sum(np.sin(2 * np.pi * f * x) for f in (2310, 3720, 5180)) / 3
        return 0.05 * np.exp(-x * 45) * (ring + 0.8 * rng.normal(size=len(x)))

    for at in HITS:
        add(at, thud(1.6, 0.20, 46))
    add(BOOM, thud(3.2, 0.36, 34))
    for at in (12.5, 13.5, 14.5):
        add(at, thud(0.35, 0.22, 90))
    for at in (C + 4.5, C + 5.1, C + 5.7, F + 9.6, F + 10.2, F + 10.8):
        add(at, chisel())
    for kind, begin, _, _, words in TEXTS:
        if kind == "stone":
            for w in words:
                add(begin + w, chisel() * 0.6)
    fade = np.minimum(1, (DURATION - t) / 2) * np.minimum(1, t / 0.3)
    data = np.int16(np.clip(mix * fade, -0.9, 0.9) * 32767)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(data.tobytes())


def clock(value, sep):
    ms = round(value * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}"


def main():
    path = HERE / "provenance-manifest.json"
    manifest = json.loads(path.read_text())
    synthesis = {c["audio_ref"]: c for c in json.loads((HERE / "narration-synthesis.json").read_text())["clips"]}
    for scene, start in zip(manifest["scenes"], STARTS):
        scene["narration"]["start_s"] = start
        scene["narration"]["duration_s"] = synthesis[scene["narration"]["audio_ref"]]["duration_s"]
    manifest["film"]["duration_s"] = DURATION
    manifest["film"]["output_ref"] = "media/extrait.mp4"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    cues = captions(manifest["scenes"], json.loads((HERE / "word-times.json").read_text()))
    (HERE / "captions.srt").write_text(
        "\n".join(
            f"{i}\n{clock(c['start'], ',')} --> {clock(c['end'], ',')}\n" + "\n".join(c["lines"]) + "\n"
            for i, c in enumerate(cues, 1)
        )
    )
    soundtrack(HERE / "bande-son.wav")
    audio = "\n".join(
        f'<audio id="voice{i}" src="{s["narration"]["audio_ref"]}" data-start="{s["narration"]["start_s"]}" '
        f'data-duration="{s["narration"]["duration_s"]}" data-track-index="{i}"></audio>'
        for i, s in enumerate(manifest["scenes"], 1)
    )
    audio += f'\n<audio id="bed" src="bande-son.wav" data-start="0" data-duration="{DURATION}" data-track-index="20"></audio>'
    page = (HERE / "index.template.tpl").read_text()
    for key, value in {
        "__DURATION__": str(DURATION),
        "__AUDIO__": audio,
        "__SHOTS__": json.dumps(SHOTS),
        "__TEXTS__": json.dumps(TEXTS, ensure_ascii=False),
        "__CUES__": json.dumps(cues, ensure_ascii=False),
        "__STRIKE__": str(STRIKE),
        "__BOOM__": str(BOOM),
        "__HITS__": json.dumps(HITS),
        "__IMAGES__": "\n".join(f'<img class="shot" id="{n}" src="images/{n}.png" alt="">' for n in sorted({s[0] for s in SHOTS})),
    }.items():
        page = page.replace(key, value)
    (HERE / "index.html").write_text(page)
    print(json.dumps({"status": "PASS", "duration_s": DURATION, "plans": len(SHOTS), "sous_titres": len(cues)}))


if __name__ == "__main__":
    main()
