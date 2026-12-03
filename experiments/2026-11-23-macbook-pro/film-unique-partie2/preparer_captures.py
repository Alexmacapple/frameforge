"""Recadre les captures Outlook de la VM et masque les données personnelles (nom, adresse,
aperçus de messages, notification), pour le chapitre 5 du film unique.

Entrée : captures-brutes/*.png (1785 × 1147, VM pac-windows, 30 novembre 2026). Sortie : un PNG
par capture à côté de ce script, jamais versionné. Chaque masque est un aplat gris clair, signalé
dans le bandeau de la page filmée. Les coordonnées sont relevées sur les captures du jour : une
nouvelle prise demande de les relever de nouveau.
"""

from pathlib import Path

from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
MASQUE = (225, 225, 225)

# nom : (recadrage x0, y0, x1, y1), [rectangles masqués, en coordonnées de la capture brute]
PLAN = {
    "oc-format-html": ((0, 0, 1060, 330), []),
    "oc-colle-haut": ((0, 0, 1785, 1100), []),
    "oc-texte": ((560, 420, 1200, 1000), []),
    "oc-pret": ((0, 0, 1785, 1100), [(170, 166, 700, 200)]),
    "oc-recu": (
        (0, 0, 1785, 1100),
        [(70, 212, 760, 258), (1400, 860, 1785, 1090), (14, 210, 70, 262)],
    ),
    "no-menu-coller": ((0, 0, 640, 345), [(352, 236, 640, 345)]),
    "no-reglage": ((232, 196, 1392, 1017), []),
    "no-colle-haut": ((625, 196, 1776, 1090), []),
    "no-pret": ((625, 196, 1776, 1090), [(690, 262, 900, 294), (1395, 860, 1776, 1090)]),
    "no-recu": ((625, 196, 1776, 1090), [(680, 262, 860, 294), (636, 264, 682, 310)]),
}
SOURCE = {"oc-texte": "oc-colle-haut"}


def main():
    for nom, (cadre, masques) in PLAN.items():
        image = Image.open(
            ICI / "captures-brutes" / f"{SOURCE.get(nom, nom)}.png"
        ).convert("RGB")
        dessin = ImageDraw.Draw(image)
        for rect in masques:
            dessin.rectangle(rect, fill=MASQUE)
        image.crop(cadre).save(ICI / f"{nom}.png")
        print(nom, image.crop(cadre).size)


if __name__ == "__main__":
    main()
