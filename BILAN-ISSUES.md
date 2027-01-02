# Bilan des issues

## Vague #125 à #135, 2 janvier 2027

Mac Studio, branche `fix/vague-126-135`, partie de `main` (`b97335c`) et fusionnée par la [PR #136](https://github.com/Alexmacapple/frameforge/pull/136), à la demande d'Alex. Aucune issue n'est encore commentée ni fermée.

**Verdict : cinq correctifs livrés, cinq études décidées, un correctif retiré.** Chaque correctif a été accepté par un vérificateur indépendant, seul, puis réuni aux autres. Aucun essai humain n'a eu lieu : VoiceOver, écoutes et vraies voix restent `UNVERIFIED`.

### État de chaque issue

- **#125, retouche vidéo dirigée par texte : décidée, `EXTRACT_ONLY`.** Deux courts fichiers de texte, proposition puis décision, suffiraient avant un rendu. Rien n'est construit. Il manque un rush autorisé et un essai avec VoiceOver. [Rapport](research/arbitrage-avant-rendu-125-2027-01-01.md).
- **#126, première référence et synchronisation après coupe : en attente d'Alex.** Le défaut existe toujours dans `main`. Deux corrections ont été refusées trois fois chacune, puis retirées et archivées. Question : la reprendre autrement, ou la laisser ouverte ?
- **#127, consignes utilisables avec VoiceOver : décidée, `EXTRACT_ONLY`.** Une question de plus dans la grille et un renvoi depuis le mode d'emploi, non faits. [Rapport](research/consignes-voiceover-127-2027-01-01.md).
- **#128, aperçu et progression du rendu : décidée, `EXTRACT_ONLY`.** Montrer la progression que HyperFrames produit déjà, non fait. Pas d'aperçu partiel pour l'instant. [Rapport](research/apercu-progression-128-2027-01-01.md).
- **#129, HyperFrames 0.10.84 sur un film neuf : décidée, `WATCH`.** Rester sur la version 0.8.33. Aucun essai sans film choisi ni installation autorisée. [Rapport](research/hyperframes-creation-129-2027-01-01.md).
- **#130, six workflows et trois pilotes : décidée, cadrage rendu.** Les pilotes attendent quatorze réponses d'Alex, partie 5 du [rapport](research/workflows-pilotes-130-2027-01-01.md).
- **#131, piste d'audiodescription perdue : livrée**, acceptée au quatrième tour. Une piste disparue, changée ou décalée est refusée ou signalée. Réserve : une voix supprimée garde un `PASS` si un son voisin déborde dans la scène annoncée. [Rapport](research/pistes-audio-131-2027-01-01.md).
- **#132, style de sous-titres perdu : livrée**, acceptée au troisième tour. Hors de la scène annoncée, un texte, une position ou un bloc de style perdu est refusé. Réserve : l'outil compare des fichiers, pas l'affichage. [Rapport](research/styles-sous-titres-132-2027-01-01.md).
- **#133, réécoute des alertes au clavier : livrée**, acceptée au troisième tour. `reecouter.py` joue le passage signalé et garde la décision. Réserve : l'essai avec VoiceOver n'est pas fait. [Rapport](research/reecoute-alertes-133-2027-01-01.md).
- **#134, voix et réglages validés : livrée**, acceptée au quatrième tour. Une voix ou un réglage différent de la fiche est refusé. Réserve : les 87 fiches actuelles ne portent pas de voix validée et rendent `UNVERIFIED`. [Rapport](research/voix-reglages-134-2027-01-01.md).
- **#135, plusieurs prises d'une phrase : livrée**, acceptée au troisième tour. Jusqu'à trois prises, écoute, choix et retour à l'original. Réserve : aucun vrai moteur n'a parlé, rien ne prouve que les prises s'entendent différentes. [Rapport](research/prises-multiples-135-2027-01-01.md).

« Livrée » veut dire ici : acceptée par le vérificateur et fusionnée dans `main`.

### Preuves communes

- **Tests** : 789 lancés sur la réunion (`8ee0a7a`), aucun échec, 16 sautés. Sautés : 13 faute de Playwright, 3 faute de HyperFrames 0.8.33. Trois essais de vraies voix (`RealSynthesisTests`) écartés. Départ : 534 tests, 16 sautés.
- **Contrôle par mutation** : chaque contrôle retiré ou modifié un par un. 399 mutations à `6943ddc`, un survivant, couvert ensuite (`ae4ab5e`) ; puis 249 à `8ee0a7a` sur les fichiers touchés par #135 et sur la recette, aucun survivant. Les deux passages se recoupent en partie.
- **Réunion** : acceptée par le vérificateur à `8ee0a7a`. Aucune ligne perdue dans les quatre fusions, les cinq défauts d'origine rejoués avant et après, et des parcours qui croisent plusieurs issues. Les retouches de documentation qui suivent ne lui ont pas été soumises.
- **Films** : 87 fiches et 92 références inchangées ; 47 films et 529 médias épinglés relus, empreintes conformes.
- **Comparateur** : 141 comparaisons de vrais films identiques à l'état d'avant, mesurées à `7303b21`, non refaites sur la réunion.

### Ce qui reste `UNVERIFIED`

- Les essais avec VoiceOver ou NVDA de #127, #133 et #135, et toute écoute humaine.
- La diversité des prises avec un vrai moteur de voix.
- Tout rendu : HyperFrames 0.8.33 n'est plus dans le cache npm de ce Mac.

### Questions à Alex

1. Commenter et fermer #131 à #135 ? Publication et fusion : **réglé le 2 janvier**, PR #136.
2. #126 : la reprendre avec une autre méthode, ou la laisser ouverte avec ce qui a été appris ?
3. Retélécharger HyperFrames 0.8.33 sur le Mac Studio ? Sans lui, aucun rendu.
4. Appliquer les petits ajouts proposés par #125, #127 et #128 ?
5. Qui fait les essais avec VoiceOver de #133 et #135 ? Les protocoles sont dans les rapports.
6. #132 : `check_manifest.py` doit-il accepter un sous-titre positionné, et `build_from_fiche.py` prévenir avant d'effacer un style ?
7. Ouvrir une issue pour l'écart du second modèle que `controler_narration.py` perd quand les deux modèles entendent deux mots différents ?

Les questions propres à chaque étude sont dans leur rapport.

## Bilan des 18 issues du 26 décembre 2026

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
