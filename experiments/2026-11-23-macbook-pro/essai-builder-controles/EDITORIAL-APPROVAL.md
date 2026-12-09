# La vérification : ce qu'elle voit, ce qu'elle ne voit pas — validation éditoriale

Date : 9 décembre 2026, Mac Studio.

## Décision consignée

Nouvelle version du film. La version approuvée le 30 novembre 2026 (`20642c44…6cf4`) montrait une limite de l'atelier au commit `8442667` : une image d'exemple copiée sans avertissement (ticket 260 du builder). La correction #274 (`afa4adc`) signale désormais cette image avant la copie ; le film décrivait donc un comportement disparu. Il n'avait jamais été diffusé.

Cette version pilote l'atelier au commit `19d047c`. Seule la cinquième phrase change ; les quatre premières, leurs clips et leurs instants sont ceux de la version précédente.

Après avoir regardé la nouvelle version, Alex a écrit « je valide ». Ce retour est consigné comme **approbation éditoriale de cette version exacte, image et voix**. Il ne constitue **aucune autorisation de diffusion**.

Le visionnage et l'écoute ne sont pas observables par l'agent : l'approbation est enregistrée telle que déclarée. L'agent n'a écouté aucun son.

## Version exacte

- Fichier : `media/builder-controles.mp4`, local, non versionné.
- SHA-256 relevé au moment de la consignation : `7a541af05a35e61a0e886b470f3c0d47e0706c28e123d36c22f85856427490ec`.
- 55.000 s, 30 images par seconde, 1920×1080.
- Voix libra-tts `nina` ; clips consignés dans `narration-synthesis.json`. Les clips 1 à 4 ressortent identiques à l'octet à ceux de la version du 30 novembre ; le clip 5 est nouveau.
- Produit par le rendu gardé de ce dossier : deux rendus successifs de même empreinte, sur le Mac Studio (macOS 27.2.1, FFmpeg 9.0.2).
- Le brouillon témoin, `media/builder-controles-draft.mp4`, est identique à l'octet à ce fichier.
- Mesure audio du fichier livré : −19,5 LUFS intégré, LRA 8,5 LU, crête vraie −5,2 dBTP.

## Portée

- L'approbation couvre le film tel que vu et entendu. Aucune feuille d'écoute n'a été remplie. Les points ouverts de la fiche restent ouverts.
- Écart connu, accepté : dans la dernière scène, la fenêtre de vérification apparaît environ une seconde après les mots « l'atelier la signale ».
- Tout nouveau rendu d'empreinte différente exige une nouvelle approbation. Une nouvelle synthèse de la narration aussi : elle peut produire un autre son.

Statut au sens de PUBLICATION-POLICY.md : **REVIEWED**. Aucune publication autorisée.

## Fiche de référence

Empreinte SHA-256 de la fiche : `d26c47ef283c15a472ce96fd736bc92a7d586c595bcba8c9f27a5e7a693455ce`
