# Trois capsules pilotes du catalogue

La [série complète](<serie/Catalogue/Ouvrir le catalogue.html>) couvre les 52 entrées du catalogue.

Les trois capsules suivent la même lettre fictive sur des permanences de janvier. Chacune montre le résultat rempli, puis les champs utiles dans l’atelier, puis le résultat obtenu. Le bloc Image part du visuel d’exemple du catalogue, qu’on remplace par un calendrier. Le pré-en-tête termine sur deux vues côte à côte, le corps du courriel dans l’atelier et une ligne de réception simulée, signalée à l’écran.

## Capsules

| Capsule | Durée | Contenu observé |
|---|---:|---|
| [Bouton primaire](bouton-primaire/media/bouton-primaire.mp4) | 29 s | Intitulé visible dans l’aperçu et adresse HTTPS saisie dans l’atelier. |
| [Image 16:9 et source](image-16-9/media/image-16-9.mp4) | 51 s | Remplacement du visuel, alternative textuelle, légende et lien source. |
| [Pré-en-tête masqué](pre-en-tete/media/pre-en-tete.mp4) | 25 s | Texte saisi puis masqué dans le corps de l’aperçu. La ligne simulée lit ce texte observé. |

Chaque dossier contient le MP4, les sous-titres SRT et VTT, la transcription, le journal de capture et la fiche de provenance. La [recette](RECETTE.md) identifie les fichiers pour la revue humaine.

## Sources et reprise locale

- Atelier portable de `builder-mail-dsfr` à `e41c3bf97684c31f0714b742f2bb157025d93c24`, copié sous `local/portable.html` dans chaque capsule. L’empreinte est inscrite dans la fiche. Le dépôt du builder contient la licence Etalab 2.0 et les conditions du DSFR embarqué dans `reference/dsfr-web/LICENSE.txt`. Aucune licence générale distincte n’a été relevée à la racine du builder.
- Calendrier d’origine produit par [illustration.py](../essai-builder-commun/illustration.py), adapté par ajout de marges à 1 440 × 810. Pour le reproduire, générer `illustration-permanence.png`, puis appliquer `ffmpeg -vf 'pad=1440:810:(ow-iw)/2:(oh-ih)/2:color=0xe3e3fd'` pour obtenir `local/calendrier-permanences.png` dans ce dossier.
- Narration Libra-TTS, voix Nina. Production sur le Mac Studio sous macOS 27.0, Node 24.22.1, Chromium via Playwright 1.64.1, HyperFrames 0.8.33 (Apache-2.0, comme Playwright) et FFmpeg 9.0.2.
- La [chaîne de fabrication](../film-chain/README.md) fournit la synthèse, la pose des repères, la génération des sous-titres, la capture et le rendu. Lancer `node capture.cjs ID_DE_LA_CAPSULE` avec `FF_CAPTURE_LANG=fr-FR` et `FF_PLAYWRIGHT` pointant sur Playwright 1.64.1. Pour une nouvelle prise, donner à `FF_CAPTURE_OUT` un dossier vide. Le sélecteur natif de fichier est représenté par la visée du champ, puis le script remet le fichier à l’atelier.
