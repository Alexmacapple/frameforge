"""Dessine logo-clair.png et logo-sombre.png : un logo de service fictif (un cadre et trois barres),
en deux versions, pour fond clair et pour fond sombre. Dessin original, aucun emblème officiel.
Usage : python3 logo.py DOSSIER_DE_SORTIE
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

W, H = 480, 240
for name, ink, accent in (("logo-clair.png", "#000091", "#e1000f"), ("logo-sombre.png", "#ffffff", "#ff8d7e")):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((20, 20, 220, 220), radius=28, outline=ink, width=14)
    d.ellipse((85, 85, 155, 155), fill=accent)
    for i, w in enumerate((200, 150, 180)):
        d.rounded_rectangle((260, 55 + i * 55, 260 + w, 85 + i * 55), radius=15, fill=ink)
    img.save(Path(sys.argv[1]) / name)
