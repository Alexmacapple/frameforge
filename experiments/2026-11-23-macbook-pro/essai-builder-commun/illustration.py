"""Dessine illustration-permanence.png : une illustration fictive (un calendrier stylisé) à charger
dans l'atelier pour les films. Dessin original, formes simples, aucun média tiers.
Usage : python3 illustration.py DOSSIER_DE_SORTIE
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

W, H = 1200, 800
img = Image.new("RGB", (W, H), "#e3e3fd")
d = ImageDraw.Draw(img)
d.ellipse((760, -160, 1320, 400), fill="#cacafb")
d.ellipse((-200, 520, 360, 1080), fill="#cacafb")
d.rounded_rectangle((330, 170, 870, 660), radius=36, fill="#ffffff", outline="#000091", width=10)
d.rounded_rectangle((330, 170, 870, 290), radius=36, fill="#000091")
d.rectangle((330, 250, 870, 290), fill="#000091")
for x in (450, 750):
    d.rounded_rectangle((x - 16, 120, x + 16, 220), radius=16, fill="#000091")
for row in range(3):
    for col in range(4):
        x, y = 395 + col * 115, 335 + row * 100
        mark = (row, col) == (1, 2)
        d.rounded_rectangle((x, y, x + 80, y + 70), radius=12, fill="#e1000f" if mark else "#f5f5fe",
                            outline=None if mark else "#cacafb", width=3)
out = Path(sys.argv[1]) / "illustration-permanence.png"
img.save(out, optimize=True)
print(out, out.stat().st_size)
