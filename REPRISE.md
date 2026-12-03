# REPRISE — FrameForge

Dernière mise à jour : 2 décembre 2026, Mac Studio. La mesure audio a été développée depuis `53b9977`. Recette de la PR #79 vérifiée sur le Studio et le MacBook Pro.

## Sources du film unique

Le storyboard v10 décrit le tournage. Les sources et relevés des différentes parties sont dans `experiments/2026-11-23-macbook-pro/film-unique-*`. Les états de navigateur, les compositions qui embarquent des médias et les vidéos restent sur la machine. [Fabrication et reprise du film](experiments/2026-11-23-macbook-pro/essai-builder-commun/film-unique-fabrication.md).

Les PR #85 et #86 sont fusionnées. Les 21 MP4 archivés correspondent à leurs références. La reproduction des rendus sur les deux Mac reste suivie dans [#41](https://github.com/Alexmacapple/frameforge/issues/41) et [#67](https://github.com/Alexmacapple/frameforge/issues/67).

## Contre-revue #68 le 2 décembre 2026

- Mesures réalisées sur le Mac Studio, FrameForge à `53b9977`, FFmpeg 9.0.2. Rapport dans `research/ffmpeg-skill-contre-revue-2026-12-02.md`, preuves locales dans `/tmp/frameforge-68-mesures.Y5CkJA/preuves/`.
- Verdict `EXTRACT_ONLY` au SHA amont `e710a9a822c13cba25374fc2529f2322eeab501b`. Détections à contextualiser dans #78, mesure du MP4 à examiner, PNG alpha écarté de la chaîne actuelle. Les parties 1 et 4 correspondent à leurs références disponibles. Aucun rendu refusé retrouvé, cause historique `UNVERIFIED`.
- Prochaine action pour ce point si un refus survient de nouveau : préserver la paire dans un dossier privé temporaire, comparer images, PCM et PTS audio/vidéo, puis décider avec Alex sur preuve.

## Mesure audio de recette le 2 décembre 2026

- `film-chain/measure_audio.py` produit le JSON de mesure du MP4 final, associé à l’empreinte du fichier. La recette est décrite dans le README de la chaîne. Validé avec FFmpeg 9.0.2 sur les quatre parties et l’assemblage (−19,5 LUFS, −3,7 dBTP). Le garde n’a pas changé.
- Preuves avant et après dans `/tmp/frameforge-68-mesures.Y5CkJA/preuves/audio-recette-{avant,apres}.txt`. Trois tests de mesure et douze tests du garde passent. Dans une copie privée, la suppression du filtre met en échec les deux tests qui demandent une mesure. FFmpeg 9.0.1 et la suite film-chain complète restent à vérifier.

## Contrôle du témoin #78 le 2 décembre 2026

- À `7ded00a` (PR #79), le vrai rendu narré du film 47 produit une référence sur les deux Mac. Le rendu avec les sept clips rendus muets est refusé avec `son_muet` et les sept motifs de voix absente, sans référence. Le même fichier muet du Studio était accepté à `d3a6401` via `--from`. Les quatre témoins existants passent sur chaque machine.
- Preuves locales dans `/tmp/frameforge-78.qpDj8T/RECETTE.md` sur le Mac Studio, et dans `~/Claude-sauvegardes/frameforge-recette-78-macbook-2026-12-03/` sur le MacBook Pro (copie du 3 décembre de `/tmp/frameforge-78-macbook.17TDEO/`, vérifiée par `diff -r`, empreintes dans `MANIFEST.sha256`). Le README de la chaîne décrit le contrôle du témoin puis la mesure audio du MP4 final.

## Prochaine action
Faire l'écoute [#35](https://github.com/Alexmacapple/frameforge/issues/35) du film de réservation par une personne qui n'a jamais vu le film (la partie B, [#36](https://github.com/Alexmacapple/frameforge/issues/36), est déclarée conforme depuis le 28 novembre), avec `experiments/2026-11-23-macbook-pro/ff04-room-booking-film/LISTENING-SHEET.md` et `media/room-booking-son-seul.m4a`. Même feuille prête pour les fenêtres modales (`ff59-film-fenetres-modales-recap/LISTENING-SHEET.md`) ; sa partie B y est déclarée conforme par Alex le 25 novembre, sa partie A reste à faire. [#61](https://github.com/Alexmacapple/frameforge/issues/61) (prononciation par transcription française) attend ces écoutes.

## Fait le 30 novembre 2026
- MacBook Pro aligné sur le Mac Studio : `~/Claude` (`0fb180319`), frameforge (`main` à `53b9977`, puis branche `feature/films-builder-suite` avec le même travail non commité, empreinte de `git status` identique), builder-mail-dsfr (`79533cd`). Modifications du wiki propres au MacBook (session du 26 novembre) mises de côté : `git stash` « wiki du MacBook, mis de côté avant alignement du 30 novembre » et copie dans `~/Claude-worktrees/sauvegarde-wiki-macbook-2026-11-30/`.
- Vidéos et médias : copie Studio vers MacBook comparée par contenu, aucun écart ; aucune vidéo n'existait sur le MacBook seul. Copie hors dépôt `~/Claude-worktrees/frameforge-medias-essai-builder/` sur les deux Mac (279 empreintes vérifiées sur le MacBook).
- Profil du harnais (`scripts/sync-machine-profile.sh --apply`, sauvegarde distante `~/Claude-sauvegardes/profil-machine-20261130-104826`) : identique, vérifié par empreinte. Le script signale à tort des divergences : il compare avec le rsync de Homebrew (3.5.1) côté Studio et l'openrsync de macOS côté MacBook ; avec `/usr/bin/rsync` des deux côtés, seuls les fichiers isolés restent signalés, alors que leurs empreintes sont identiques.
- Libra-TTS installé sur le MacBook Pro (procédure du README, modèle copié du Studio) : 25 tests verts, aucun sauté ; les cinq clips du film « En-têtes » resynthétisés sur le MacBook sont identiques à l'octet à ceux du Studio, malgré FFmpeg 9.0.1 contre 9.0.2. En SSH, FFmpeg n'est trouvé qu'avec `/opt/homebrew/bin` dans le PATH.
- Impeccable sur le MacBook Pro : skill 4.11.1, moteur 0.1.31 (empreinte présente dans `engine-checksums.txt`), télémétrie coupée, aucun hook.

## Fait le 28 novembre 2026
- Série de dix-sept films tutoriels de l'atelier de courriels (`builder-mail-dsfr`), PR [#80](https://github.com/Alexmacapple/frameforge/pull/80) fusionnée le 28 novembre (`bce83b1`) sur « fusionne » d'Alex, après la suite de film-chain rejouée sur le Studio (290 tests verts, 1 sauté) ; Studio revenu sur `main`. Sommaire : `experiments/2026-11-23-macbook-pro/essai-builder-commun/README.md` ; films encore à produire, classés par utilité depuis un inventaire du dépôt du builder : `essai-builder-commun/videos-manquantes.md`. Les dix-sept films sont figés (deux rendus gardés identiques chacun, 13 min 19 s au total), voix Libra-TTS `nina` : premiers films produits avec cette voix. Approbation éditoriale des dix-sept films par Alex le 28 novembre (« oui » à la question explicite, image et voix, version figée) : `EDITORIAL-APPROVAL.md` par film, fiches en `REVIEWED`, PR à fusionner (branche `docs/approbation-films-builder`). Aucune feuille d'écoute remplie. Aucune diffusion décidée. Médias copiés hors dépôt sur le Studio seulement : `~/Claude-worktrees/frameforge-medias-essai-builder/` (136 fichiers, `SHA256SUMS`).
- Même PR : `capture_lib.cjs` accepte `FF_CAPTURE_LANG` (Chromium complet dans la langue demandée, contrôles natifs traduits, langue notée au journal), avec son test ; README complété (`baseline.html`, presse-papiers). Non rejoué : le contrôle par mutation.
- Constat transmis au builder : fenêtres de confirmation de restauration et d'effacement sans largeur bornée, ticket [builder #258](https://github.com/alexandra-guiderdoni/builder-mail-dsfr/issues/258). Deux autres constats vérifiés dans le navigateur puis relus par Codex sur le code : image d'exemple non signalée à la vérification ([builder #260](https://github.com/alexandra-guiderdoni/builder-mail-dsfr/issues/260)) ; promesse « resteront récupérables » qui ne tient que jusqu'à la sauvegarde suivante ([builder #261](https://github.com/alexandra-guiderdoni/builder-mail-dsfr/issues/261)). Détail dans `videos-manquantes.md`.
- [#78](https://github.com/Alexmacapple/frameforge/issues/78), PR #79 ouverte, non fusionnée : `film-chain/content_check.py` refuse qu'un brouillon témoin muet, noir, figé ou amputé d'une phrase devienne la référence du film ; branché dans `witness_reference.py`. Sur le Mac Studio : 285 tests de film-chain verts, témoins des quatre films de la chaîne acceptés. Non vérifié : MacBook Pro (FFmpeg 9.0.1), rendu de témoin réel (seul le chemin `--from` est exercé), contre-revue indépendante. Après fusion : supprimer la branche locale et rejouer `test_content_check`.
- Libra-TTS est une seconde voix possible pour un film neuf (PR #76, ticket [#75](https://github.com/Alexmacapple/frameforge/issues/75) laissé ouvert) : `film-chain/synthesize_libra.py`, paquets et modèle figés par empreintes, installés sur le Mac Studio seulement (`.venv-libra`, modèle dans `~/.cache/frameforge/libra-tts/`). Décision d'Alex après écoute de la voix `nina`. Kokoro reste la voix par défaut et celle des films approuvés. Pour demander cette voix : dire « voix Libra » (ou « voix Nina ») en commandant le film. Essai : `research/libra-tts-essai-2026-11-28.md`.
- PR #77 : chaque clip Libra-TTS est ramené à −23 LUFS, le niveau de Kokoro, par un réglage de volume seul ; Libra-TTS sortait environ 6 LU plus fort, avec 3,8 LU d'écart d'une phrase à l'autre. Écoute d'Alex après réglage : « parfait ». Voix préférées : `nina` et `sam`.
- #47 relu : ses cinq critères sont satisfaits, preuves dans le ticket ; fermé à la demande d'Alex.
- #68 : ffmpeg-skill évalué au commit `53b1be1` (`v4.26.0`), à ne pas installer ; trois idées à reprendre avec notre FFmpeg (`research/ffmpeg-skill-analyse-2026-11-28.md`), aucun ticket ouvert, contre-revue indépendante non faite.
- Hors dépôt : Impeccable passé en 4.11.1 (moteur 0.1.31) sur le Mac Studio, télémétrie coupée. MacBook Pro rattrapé le 30 novembre (voir « Fait le 30 novembre »). Reste : mesure de l'écart de rendu pour #67.
- #36 : partie B de l'écoute du film de réservation déclarée conforme par Alex (`ff04-room-booking-film/LISTENING-2026-11-28.md`) ; fermé à la demande d'Alex.
- Veille rea-video : aucune intégration (`research/rea-video-analyse-2026-11-28.md`).

## Fait le 27 novembre 2026
- #69 fermé : veille OpenMontage (AGPL-3.0, SHA `2e003e65`), aucun composant adopté ; rapport `research/openmontage-analyse-2026-11-27.md`.
- #70 fermé : `composition_check.py` lance `hyperframes check` 0.8.33 avant le brouillon témoin et refuse un texte illisible ou qui déborde, sans rendre (PR #71). Verdict lu dans les compteurs du rapport : HyperFrames répond « ok » et sort en code 0 avec des sous-titres illisibles. Les quatre films de la chaîne sont acceptés.
- PR #72 : la suite de ce contrôle est retirée du contrôle par mutation, qu'elle aurait fait durer plus de 7 heures. Contrôle par mutation rejoué sur le MacBook Pro : 106 mutants, aucun survivant, 66 minutes.
- #61 commenté : forme de résultat à viser, et commande `transcribe` de HyperFrames 0.8.33 à regarder d'abord (non essayée).
- #73 fermé (PR #74, fusionnée le 28 novembre) : les 11 tests en échec sur le Mac Studio venaient de FFmpeg (9.0.2 sur le Studio, 9.0.1 sur le MacBook), dont la version entrait dans l'empreinte des paquets. La ligne `#software` est écartée du calcul ; `expected_packets_sha256` recalculée dans huit références et refigée par `repin.py`. Suites vertes sur les deux Mac (235, 45 et 9 tests) ; contrôle par mutation sur le MacBook Pro : 106 mutants, aucun survivant, 63 minutes.

## Fait le 25 novembre 2026
- #47 : film des fenêtres modales produit et approuvé (PR #57, `d10c50b8…0845`). Ticket fermé le 28 novembre.
- #56 fermé (verdict COMPOSE) ; ses manques 1, 2, 4 (PR #58), 5 et 6 (PR #62 : fiche v3 à sous-titres découpés, `contact_sheet.py`) traités.
- #59 : insert animé jugé utile (PR #63), intégré en fin de film par la fiche v4 (PR #64) ; film `ff59-film-fenetres-modales-recap` approuvé (`3720625a…1af6`), à côté du film 47 inchangé.
- #65 : le rendu gardé et le brouillon témoin tournent sous `sandbox-exec`, sans réseau sortant (PR #66). La police Inter que HyperFrames demandait à Google n'entrait pas dans l'image.
- Essai du prompt de motion design rangé dans `ff59-essai-motion-design/` ; note de source `research/comparaison-claude-remotion-hyperframes.md`.
- Télémétrie HyperFrames coupée sur le MacBook Pro.

## Points à surveiller
- Série builder : reste sans film : le collage dans la messagerie (qualification Outlook en cours dans le dépôt du builder, #250 à #256), l'installation elle-même, le courriel trop lourd. Les cinq premiers films sont tournés sans `FF_CAPTURE_LANG` (« Choose File » visible dans deux d'entre eux) ; le film « ouvrir » utilise l'atelier au commit `290b965`, les autres `8442667`.
- Libra-TTS : aucun film n'a encore été produit avec cette voix ; elle n'a pas de réglage de vitesse, les instants de la fiche sont à reposer. Les huit voix ont été écoutées par Alex le 28 novembre.
- Mac Studio, équipé le 26 novembre 2026 : dépôt cloné au même chemin, médias non versionnés copiés (742 fichiers, empreintes identiques), HyperFrames 0.8.33 installé, télémétrie coupée (`config`), mêmes octets que le MacBook pour Node 24.22.1 (`~/.local/bin`) et chrome-headless-shell 152.0.7977.30. `.venv-voice` non copié : à recréer avant toute synthèse de voix.
- [#67](https://github.com/Alexmacapple/frameforge/issues/67) : un film rendu sur le Mac Studio (macOS 27.0) n'est pas le film approuvé sur le MacBook (macOS 26.5.2) ; même son, images différentes là où il y a du texte. Seul le MacBook reproduit les films approuvés ; le garde refuse tout autre résultat. Décision à prendre (même macOS ou rendu en conteneur).
- `sandbox-exec` est marqué obsolète par Apple : vérifier qu'il fonctionne après chaque mise à jour de macOS (`test_rendu_hors_ligne.py`).
- Disque du MacBook Pro plein à 99 % le 25 novembre, ramené à 89 % : un rendu de 66 s demande environ 16 Go temporaires.
- FFmpeg n'est pas figé : HyperFrames écrit le film avec le FFmpeg de la machine et le film porte sa version. Les films approuvés sortent de FFmpeg 9.0.1 ; ne pas mettre FFmpeg à jour sur le MacBook Pro (Homebrew propose la 9.1) avant la décision #67, où ce point est commenté. Non vérifié : si le rendu en conteneur fige aussi FFmpeg.
- Contrôle par mutation : dernier passage complet le 27 novembre 2026 sur la PR #74 (106/106, 63 minutes) ; à relancer après la prochaine série de changements du garde. Il ne couvre pas `composition_check.py` ni `witness_reference.py` : leurs refus ne sont pas mutés.
- Contrôle de composition : aucun cas réel de débordement de texte n'a été produit ; les textes ne sont relevés qu'à quelques instants du film ; l'interface filmée n'est pas mesurée ; environ 80 secondes de plus avant chaque témoin.
- Le MacBook Pro accepte la clé SSH du Mac Studio depuis le 27 novembre 2026 (`ssh macbook-pro`, autorisation ajoutée par Alex).
- #40/#41, #44, #46, thèmes #5–#12/#15 : consulter leur état courant.

## Règles
GitHub (issues et preuves) reste la source de vérité du suivi. En cas de divergence, vérifier les décisions humaines et les preuves les plus récentes ; ne pas arbitrer silencieusement. Aucun contournement du garde, transfert de média ou diffusion sans autorisation explicite. Respecter PUBLICATION-POLICY.md et la règle de PR pour film-chain et garde.

## Mise à jour de la passation
En fin de session, actualiser ce fichier avec date, SHA de travail, preuves, tickets, blocages et prochaine action concrète. Ne publier la mise à jour distante qu'avec autorisation. Ne pas dupliquer les rapports ou l'historique de PLAN.md.
