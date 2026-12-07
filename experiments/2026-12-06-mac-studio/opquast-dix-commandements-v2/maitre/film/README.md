# Le maître de la qualité : les dix commandements d'une règle Opquast

Film de 6 min 13 s, 1920 × 1080, 30 images par seconde. Un vieux maître axolotl apprend à un petit robot à écrire une règle Opquast.

## Sources

- Commandements : [« Le côté Opquast de la force », 12 juillet 2005](https://www.opquast.com/2005071239-les-dix-regles-du-contributeur-connaitre-il-te-faut/), comparés mot pour mot le 6 décembre 2026. « Rejeteras » garde l'orthographe du billet.
- Critères : [atelier Opquast](https://checklists.opquast.com/workshops/assurance-qualite-web/).
- Résultat de la construction : [règle 155](https://checklists.opquast.com/fr/qualite-numerique/155).
- SMART est un aide-mémoire ajouté pour ce film, absent des sources.

## Fichiers

- `repliques.py` : texte dit et sous-titré, seule référence des dialogues.
- `enregistrer.py` : voix OmniVoice en local, d'après les échantillons M1 et A1 de `../casting/` choisis par Alex.
- `transcrire.py` : contrôle de prononciation et horodatage des mots (`word-times.json`).
- `build_film.py` et `index.template.tpl` : plans, textes, sous-titres et bande sonore.
- `rendre.py` : contrôle de composition puis rendu HyperFrames hors réseau.
- Images : `../images/BRIEFS.md`, `BRIEFS-FILM.md` et les fichiers `PROMPTS`, générées par Codex.

## Publication

Film public depuis le 7 décembre 2026 : [vidéo](https://youtu.be/Vb7hVMnj8sQ), [playlist Opquast](https://www.youtube.com/playlist?list=PLCgYjeSoclTs). Titre et description : `youtube/`.

## Absents du dépôt

- Les images, les voix, la bande sonore et le film (`media/film-maitre.mp4`, 439 Mo, SHA-256 `3e01a2e8e6d4e322a35fad377d5f3f2685379763bd66dff1ffaff3b90fe58317`) : le dépôt ne versionne pas les médias.
- `fonts/Marianne-Bold.woff2` et `fonts/Marianne-Medium.woff2` : police de l'État, à usage réservé.

`build_film.py` lit les voix et `rendre.py` lit aussi les images et les polices : sans ces fichiers, ni le montage ni le rendu ne se relancent.

## Limites

- **Licence de la voix à confirmer.** La copie d'OmniVoice utilisée (avril 2026) se déclare sous Apache 2.0. Relevé le 7 décembre 2026, la [page du modèle](https://huggingface.co/k2-fsa/OmniVoice) annonce CC-BY-NC pour le modèle, sans usage commercial. Non établi : la licence qui vaut pour cette copie, et son effet sur les voix produites. D'ici là, ne pas monétiser le film. La description YouTube crédite OmniVoice depuis le 7 décembre 2026.
- Les voix `c8` et `c9` viennent de prises choisies (graines 13 et 12). Plusieurs autres ont été coupées au début : voir `coupe_debut_s` dans `narration-synthesis.json`. Relancer `enregistrer.py` après suppression d'une voix ne refait pas ces choix.
- Le rendu long demande `PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS=900` et `--workers=1`, posés par `rendre.py`. Sans cela, HyperFrames passe par une capture sur disque trop volumineuse.
- Les personnages sont des images fixes : la caméra et les textes bougent, pas les bouches.
