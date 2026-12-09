# Série vidéo du catalogue de courriels

Les 52 entrées du catalogue de l’atelier renvoient à 41 capsules locales. Trois vidéos viennent du lot pilote. Les variantes de couleur qui partagent les mêmes champs utilisent la même vidéo. L’image paysage et l’image carrée ont chacune leur démonstration. La correspondance exacte est conservée dans `correspondance.json`.

Ouvrir [le catalogue](<Catalogue/Ouvrir le catalogue.html>) dans un navigateur. Les vidéos, sous-titres SRT et transcriptions sont regroupés dans son dossier. La [recette](Catalogue/RECETTE.md) contient les empreintes des fichiers livrés.

## Provenance

- Atelier portable au commit `e41c3bf97684c31f0714b742f2bb157025d93c24`, le même que pour les pilotes. Le catalogue et les libellés de champs proviennent de ce fichier local.
- L’aperçu et les champs sont ceux de l’interface réelle recadrée. Le script renseigne chaque valeur dans le champ associé, vérifie le document actif, puis lit le résultat dans l’aperçu. Pour les fichiers, il sélectionne le champ puis fournit directement le fichier original au navigateur.
- Les adresses de démonstration sont fictives. Les illustrations dérivent du calendrier original et des logos d’exercice des [pilotes](../README.md) et du [film des en-têtes](../../essai-builder-entetes). Les vidéos qui manipulent les variantes claire et sombre affichent une mention « Logos d’exercice ».
- Les 38 nouveaux MP4 sont des brouillons témoins HyperFrames 0.8.33, avec voix Libra-TTS Nina, format 1 920 × 1 080 et sous-titres incrustés. Chaque capsule conserve le SRT, le VTT, la transcription, le journal de capture, les mesures et la planche de vérification. La revue éditoriale demeure à faire.

## Reprise locale

Utiliser Python 3.12 pour FrameForge, la voix locale déjà installée, Node 24.22.1, Chromium avec Playwright 1.64.1 et FFmpeg 9.0.2. Ces étapes produisent des brouillons locaux.

1. Préparer les fichiers d’exercice `local/paysage.png`, `local/carre.png`, `local/logo-clair.png`, `local/logo-sombre.png` et `local/operateur.png`. Le carré est le calendrier paysage centré sur un canevas de 1 440 px de côté. Le logo d’opérateur est la partie carrée gauche du logo clair, avec une teinte différente.
2. Depuis le dépôt, lancer `.venv-libra/bin/python CHEMIN_DE_LA_SERIE/preparer.py --voix`.
3. Définir `FF_PLAYWRIGHT` avec le chemin du module Playwright 1.64.1. Lancer `python3 fabriquer.py` depuis ce dossier. `--composant 46` permet par exemple de reprendre une seule capsule.
4. Lancer `python3 livrer.py`. L’index est généré après vérification des 41 vidéos et de leur couverture. Les liens physiques gardent un seul fichier vidéo par capsule sur le volume local.
