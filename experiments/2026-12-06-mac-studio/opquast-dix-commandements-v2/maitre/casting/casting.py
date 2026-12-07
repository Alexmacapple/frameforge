"""Casting des voix du maître et de l'apprenti : mêmes répliques, voix de France ou conçues par description."""
import json, subprocess, sys, urllib.request
from pathlib import Path
K = Path(__file__).resolve().parent
M = "Intuitive, la navigation doit être ? Le prouver, comment vas-tu ? Des bonnes pratiques vérifiables en ligne tu proposeras."
A = "Maître ! J'ai écrit une règle : la navigation doit être intuitive ! Mais enfin, ça se voit tout de suite !"
LIST = [
    ("M1", M, "omni", "male, elderly, very low pitch", 0.9),
    ("M2", M, "omni", "male, elderly, low pitch", 0.9),
    ("M3", M, "omni", "male, elderly, moderate pitch", 0.9),
    ("M4", M, "omni", "male, middle-aged, low pitch", 0.9),
    ("M5", M, "say", "Thomas (Français (France))", 150),
    ("M6", M, "say", "Grandpa (Français (France))", 150),
    ("A1", A, "omni", "male, child, high pitch", 1.0),
    ("A2", A, "omni", "female, child, high pitch", 1.0),
    ("A3", A, "omni", "male, teenager, high pitch", 1.0),
    ("A4", A, "omni", "female, young adult, high pitch", 1.0),
]
for name, text, engine, voice, speed in LIST:
    out = K / f"{name}.wav"
    if out.exists():
        continue
    if engine == "omni":
        body = json.dumps({"text": text, "instruct": voice, "language": "fr", "speed": speed}).encode()
        req = urllib.request.Request("http://localhost:8070/design", body, {"Content-Type": "application/json"})
        raw = urllib.request.urlopen(req, timeout=300).read()
        out.with_suffix(".src").write_bytes(raw)
    else:
        (K / "t.txt").write_text(text)
        subprocess.run(["say", "-v", voice, "-r", str(speed), "-f", str(K / "t.txt"), "-o", str(K / "t.aiff")], check=True)
        (K / "t.aiff").rename(out.with_suffix(".src"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out.with_suffix(".src")), "-af", "loudnorm=I=-20:TP=-2", "-ar", "48000", "-ac", "1", str(out)], check=True)
    out.with_suffix(".src").unlink()
    print(name, engine, voice, flush=True)
(K / "t.txt").unlink(missing_ok=True)
probe = lambda p: round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)])), 3)
(K / "narration-synthesis.json").write_text(json.dumps({"clips": [{"audio_ref": f"{n}.wav", "text": t, "engine": e, "voice": v, "duration_s": probe(K / f"{n}.wav")} for n, t, e, v, _ in LIST]}, ensure_ascii=False, indent=1))
