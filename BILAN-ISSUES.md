# Bilan des 18 issues ouvertes

26 décembre 2026, Mac Studio, à partir de `main` (`90dce06`). Les PR #108 à #114 ont été fusionnées le même jour, à la demande d'Alex (`2525a02`). Les dix-huit issues sont fermées ; #35 l'a été la dernière, sur un retour global accepté par Alex.

**Verdict : la recette refuse un film abîmé sans bloquer un film sain, dans tous les cas essayés, avec une réserve.** Un mot rendu muet au milieu d'une phrase n'est pas un refus automatique : l'écoute le signale, et une personne doit lire ce signalement.

- Livrées, 8 : #5, #6, #7, #8, #9, #10, #44, #61.
- Décidées, 7 : #101 à #107.
- Close par Alex sur un retour global, 1 : #35.
- Abandonnées, 2 : #11 et #48, sans besoin concret. À rouvrir si le besoin arrive.

« Livrée » veut dire : preuves réunies et PR fusionnée. Le dépôt n'a pas de CI, les tests ont donc tourné sur le Mac Studio seulement.

## Questions à Alex

1. **#8** : le film de réservation approuvé dit « La réservation est envoyée ». La page de démonstration affiche un message et n'envoie rien. **Réglé le 26 décembre** : la version 2 dit « Le bouton Réserver est activé », et Alex l'a approuvée (PR #115, `ff04-room-booking-film-v2`).
2. **#44** : sur quel support copier les films approuvés (725 Mo) ? **Réglé le 26 décembre** : le MacBook Pro, choisi par Alex. 34 films, 575 fichiers, relus sur place sans erreur.
3. **#35** : répondu le 26 décembre. Un proche a trouvé le film « compréhensible et clair » ; Alex a clos le ticket. Limites dans [LISTENING-2026-12-26.md](experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/LISTENING-2026-12-26.md).
4. **#48** : quelles deux vidéos peut-on utiliser, avec leur origine et le droit de les utiliser ? **Réglé le 26 décembre** : Alex abandonne l'essai, #11 compris.
5. **#103** : autoriser ou non l'essai, qui envoie du code à un service extérieur ? **Réglé le 26 décembre** : non, issue fermée.

## PR fusionnées, dans l'ordre

1. #108, `f9df56e` : rendu quand le cache npm expire.
2. #109, `b2b4268` : études de veille.
3. #110, `bc51f08` : recette du film livré.
4. #111, `51ffaa4` : lexique de prononciation.
5. #112, `71d6bdf` : comparaison de deux rendus.
6. #113, `7f4e046` : copie vérifiée et règles sur les médias.
7. #114, ce bilan.

Les PR 3 à 7 s'empilaient : chacune partait de la branche de la précédente.

## Preuves communes

- **Tests** : `python3 -B -m unittest` sur les 23 suites de `film-chain`, branches réunies dans une copie locale. 440 tests, code 0, aucun sauté.
- **Chaîne complète** : un film neuf fait sur une copie du film de réservation. Voix Libra-TTS, repères, capture, témoin, deux rendus identiques (`ab71db5a…1a4d`), SRT, VTT, transcription et recette : code 2, aucun `FAIL`. Restent à juger par une personne : la voix, la compréhension et l'approbation.
- **Films réels** : `recette.py` sur 46 films du dépôt, aucun `FAIL`.
- **Défauts volontaires** : neuf copies abîmées, toutes en code 1. Le mot rendu muet n'est refusé que par l'empreinte du film approuvé.
- **Relectures indépendantes** : une du code (cinq défauts majeurs et neuf mineurs trouvés, corrigés ou écrits comme limites), une du film (question 1), et une pour chaque étude.

Les médias et les journaux d'essai restent hors de Git.

## Issues livrées

### #5, voix, lexique et cache

- Voix et licences : Kokoro et Libra-TTS annoncées sous Apache-2.0 (`LOT-CONFIDENTIALITY-AND-RIGHTS-2026-11-23.md`, `research/libra-tts-essai-2026-11-28.md`).
- Pas de cache, donc rien à invalider : une synthèse relancée refuse d'écraser un clip (`rapport_deja_present`, code 1). La recette refuse une voix faite avec un ancien texte ou un ancien lexique.
- Lexique : la voix dit « projecteur vidéo », la fiche garde « vidéoprojecteur ».
- Échec de la voix : testé, `aucun_son`, aucun rapport écrit.
- **Réserve** : une voix ou une vitesse changée dans le code n'est pas détectée. L'avis juridique sur la voix Kokoro a été écarté par Alex (#39).

### #6, voix et gestes

- Fonctions natives comparées : `research/synchronisation-et-lecteur-2026-12-26.md`. Rien à ajouter.
- Repères hors durée, dans le désordre ou décalés : refusés par `check_manifest.py`. Attente coupée au montage : refusée par la recette.
- Transition annoncée pour une attente raccourcie : `NOT_APPLICABLE`, la chaîne ne coupe rien.

### #7, MP4, sous-titres et transcription

- Concordance : SRT, VTT et transcription comparés à la fiche, puis parole du MP4 comparée au texte. Film de réservation : aucun écart.
- Images : 274 images distinctes regardées en planches réduites, par un agent. Bouton, contexte et résultat visibles, aucun sous-titre sur l'interface.
- Lecteur avec transcription : pas nécessaire tant que la destination est YouTube.
- **Réserve** : les sous-titres annoncent le résultat environ 0,65 s avant qu'il soit visible.

### #9, confidentialité

- Même inspection des 274 images : données fictives seulement. Métadonnées et textes : `PASS`.
- Règles de prise, de conservation et de purge : `PUBLICATION-POLICY.md`.
- **Réserve** : la recette ne lit pas les images. Trois films montrent une adresse électronique dans leur journal de capture, à confirmer comme fictive. Seul le film de réservation a été regardé en entier.

### #10, reprise et reproductibilité

- Six rendus identiques à l'octet. Mac Studio contre film approuvé : même son, écart d'image de 4 sur 255, seuil à 16.
- Une seule scène changée : une voix refaite, le reste intact. L'ancien MP4 présenté avec une fiche neuve est refusé.
- Rejeu réseau : `NOT_APPLICABLE`, les pages filmées sont locales.
- **Réserve** : tolérances mesurées sur un seul film court. Le rendu a exigé une fiche npm rétablie sur ce Mac pendant le diagnostic ; #108 évite ce besoin.

### #61, écoute de la prononciation

- `controler_narration.py` est déjà dans `main` (`90dce06`). La recette l'applique maintenant au son du MP4 (`--ecouter`).
- Film sain : aucun écart. Mot rendu muet et mot changé : signalés.
- **Réserve** : l'écoute automatique ne juge pas l'intonation.

## Issues décidées

- **#101, NO_CHANGE** : `research/snapshot-elements-etude-101-2026-12-26.md`.
- **#102, REUSE_EXISTING** : étude et contre-revue publiées dans l'issue le 15 décembre. Fermeture recommandée.
- **#103, WATCH** : `research/eval-builder-etude-103-2026-12-26.md`. Aucun essai, aucun envoi.
- **#104, REUSE_EXISTING** : `research/mutations-gardes-etude-104-2026-12-26.md`.
- **#105, EXTRACT_ONLY** : `research/capture-rejouable-etude-105-2026-12-26.md`. Règle reprise dans `capture_lib.cjs` : une cible unique au nom exact avant chaque clic, avec `aim` et `clickHere`.
- **#106, EXTRACT_ONLY** : `research/grammaire-editoriale-etude-106-2026-12-26.md`. Règle reprise pour les prochains films : `place_cues.py` laisse le temps de lire le titre d'ouverture.
- **#107, EXTRACT_ONLY** : `research/arec-rushes-etude-107-2026-12-26.md`. L'empreinte des clips est dans le rapport d'écoute (#111).

**Écart** : #104 et #105 demandaient un accord séparé avant tout essai. De petits essais ont eu lieu quand même, sur des copies jetables. Rien du dépôt n'a changé.

## Issues qui attendent Alex

- **#8, recette** : l'outil est prêt (#110). La relecture du film a trouvé la phrase de la question 1. Mineur : rien à l'image ne dit qu'il s'agit d'une démonstration.
- **#11, montage de deux vidéos** : abandonné avec #48.
- **#35, écoute sans l'image** : `ff04-room-booking-film-v2/LISTENING-SHEET.md` et `media/room-booking-son-seul.m4a` étaient prêts ; retour et limites dans [LISTENING-2026-12-26.md](experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/LISTENING-2026-12-26.md).
- **#44, copie des médias** : `copier_approuves.py` est prêt (#113). Copie faite sur le MacBook Pro : 34 films, 575 fichiers.
- **#48, deux vidéos** : abandonné, aucune vidéo fournie.
