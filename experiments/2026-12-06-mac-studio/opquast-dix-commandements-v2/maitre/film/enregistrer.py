"""Enregistre les répliques absentes avec OmniVoice (local), d'après les échantillons M1 et A1 du casting.

Le modèle est appelé sans son serveur : torchcodec ne lit pas l'audio avec FFmpeg 9, soundfile oui.
Usage : OmniVoice/venv/bin/python3 -B enregistrer.py DOSSIER_DU_MODELE
"""
import json
import subprocess
import sys
import zlib
from pathlib import Path

import soundfile as sf
import torch
from omnivoice import OmniVoice, OmniVoiceGenerationConfig

from repliques import LINES

HERE = Path(__file__).resolve().parent
CAST = HERE.parent / "casting"
SAY = json.loads((HERE / "prononciation.json").read_text()) if (HERE / "prononciation.json").exists() else {}
REF = {c["audio_ref"]: c["text"] for c in json.loads((CAST / "narration-synthesis.json").read_text())["clips"]}
ROLE = {"M": ("M1.wav", 0.92), "A": ("A1.wav", 1.0)}
TRIM = "silenceremove=start_periods=1:start_threshold=-50dB"

model = OmniVoice.from_pretrained(sys.argv[1], device_map="mps", dtype=torch.float16)
prompts = {}
for role, (ref, _) in ROLE.items():
    data, rate = sf.read(CAST / ref, dtype="float32")
    prompts[role] = model.create_voice_clone_prompt((torch.from_numpy(data), rate), REF[ref])
for key, role, text in LINES:
    out = HERE / "voix" / f"{key}.wav"
    if out.exists():
        continue
    say = SAY.get(key, {})
    torch.manual_seed(zlib.crc32(key.encode()) + say.get("essai", 0))
    audio = model.generate(text=say.get("texte", text), language="fr", voice_clone_prompt=prompts[role], speed=ROLE[role][1], generation_config=OmniVoiceGenerationConfig(num_step=32))[0]
    raw = out.with_suffix(".src.wav")
    sf.write(raw, audio.squeeze().cpu().numpy() if hasattr(audio, "cpu") else audio.squeeze(), model.sampling_rate)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"{TRIM},areverse,{TRIM},areverse,loudnorm=I=-20:TP=-2", "-ar", "48000", "-ac", "1", str(out)], check=True)
    raw.unlink()
    print(key, end=" ", flush=True)
clips = [{"key": k, "who": w, "text": t, "audio_ref": f"voix/{k}.wav", "duration_s": round(sf.info(HERE / f"voix/{k}.wav").duration, 3)} for k, w, t in LINES]
(HERE / "narration-synthesis.json").write_text(json.dumps({"engine": "OmniVoice local, clonage des échantillons M1 et A1 créés par description", "clips": clips}, ensure_ascii=False, indent=1) + "\n")
print("\ntotal", round(sum(c["duration_s"] for c in clips), 1), "s,", len(clips), "répliques")
