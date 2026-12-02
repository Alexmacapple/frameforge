"""Dessine photo-atelier.png : une image fictive très détaillée (aplats, dégradés et grain), à charger
dans l'atelier pour le film sur le courriel trop lourd. Son grain la garde lourde une fois réduite et
compressée par l'atelier. Dessin original, aucun média tiers ; graine fixe, fichier reproductible.
Usage : python3 photo.py DOSSIER_DE_SORTIE
"""
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

W, H = 2400, 1350
rng = random.Random(20261128)
img = Image.new("RGB", (W, H))
px = img.load()
for y in range(H):
    for x in range(W):
        base = (40 + 150 * x // W, 60 + 120 * y // H, 150 + 80 * (x + y) // (W + H))
        n = rng.randint(-45, 45)
        px[x, y] = tuple(max(0, min(255, c + n)) for c in base)
img = img.filter(ImageFilter.GaussianBlur(0.6))
d = ImageDraw.Draw(img)
for _ in range(60):
    x, y, r = rng.randint(0, W), rng.randint(0, H), rng.randint(40, 220)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255), width=rng.randint(2, 8))
d.rounded_rectangle((800, 420, 1600, 930), radius=40, fill=(255, 255, 255), outline=(0, 0, 145), width=14)
d.rounded_rectangle((900, 540, 1500, 600), radius=12, fill=(0, 0, 145))
for row in range(3):
    d.rounded_rectangle((900, 660 + row * 70, 1500 - row * 140, 700 + row * 70), radius=10, fill=(202, 202, 251))
out = Path(sys.argv[1]) / "photo-atelier.png"
img.save(out)
print(out, out.stat().st_size)
