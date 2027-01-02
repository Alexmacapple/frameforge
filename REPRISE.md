# REPRISE — FrameForge

Dernière mise à jour le 2 janvier 2027 sur le Mac Studio. Les études nº 123 et 124 partent de la révision `0dc827e7fac8b396f4200beda866e168f4b50802` de `main`.

## Reprise du 2 janvier 2027, Mac Studio

Vague #125 à #135, arrêtée à 4 h 30 en fin de session. Aucune issue de code n’est livrée. `main` est égal à `origin/main` (`b97335c`) ; rien n’est poussé, aucune issue n’est commentée, étiquetée ni fermée.

- **Où est le travail.** Branche locale `fix/vague-126-135` dans l’arbre principal. Pas de worktree Git, faute de place : trois copies complètes du dépôt, médias compris, sous `~/Claude-worktrees/` (`frameforge-voie-b`, `frameforge-voie-c`, `frameforge-voie-d`), chacune sur sa branche. Leurs commits sont à reporter sur `fix/vague-126-135` avant de supprimer les copies.
- **Pièces de la campagne**, hors dépôt : `~/Claude-worktrees/frameforge-campagne-126-135/`. Consignes des agents, verdicts du vérificateur, fiche de leçons, preuves, et une note d’état par issue en cours dans `etats/`. Les consignes citent le dossier temporaire de la session : s’il a disparu, le recopier depuis ce dossier.
- **Études #125, #127, #128, #129 et #130** : écrites, relues par le vérificateur, commitées sur la branche. Leurs questions attendent Alex.
- **#126** : deux corrections, chacune refusée trois fois par le vérificateur, puis retirées (`edfa2e2`, `588b613`). Archives : `archive/126b-presence-tour3` (`585f283`) et `archive/126a-synchro-tour3` (`edfa2e2`). À `588b613`, le code sous `experiments/` est identique à `main` ; la suite y donne 534 tests, `OK`, 16 sautés.
- **#131** : correctif `5715852`, `ac5a845`, `c79e576`, refusé au premier tour sur cinq cas proches. Reprise arrêtée en cours dans l’arbre principal : tests `45a3812` commités, correction écrite mais non commitée, un test en échec (`test_ordinary_films_are_accepted`). L’arbre principal n’est donc pas propre.
- **#132** : `frameforge-voie-d`, branche `fix/voie-d-132`, de `b41a74e` à `fca2ede`. Code, tests et README commités ; rapport rédigé, à commiter ; pas encore vérifié.
- **#133** : `frameforge-voie-c`, branche `fix/voie-c-133`, `c760fe1` et `e9122f0` (le rapport de recette garde de quoi retrouver chaque alerte). Commande de réécoute écrite, non commitée ; suite complète non lancée ; pas encore vérifié.
- **#134** : `frameforge-voie-b`, branche `fix/voie-b-134`, sommet `6a1cde8`. Refusé deux fois. Alex a accordé un dernier essai, plus simple : toute entrée du rapport de voix que la fiche ne cite pas rend le contrôle `UNVERIFIED`. Rien n’en est écrit.
- **#135** : non commencée ; elle s’appuie sur #134.
- Le cache npm est vidé : `npx --offline --yes hyperframes@0.8.33` échoue, et la suite saute 16 tests au lieu de 13. Aucun rendu réel n’est possible sans retéléchargement, qui attend l’accord d’Alex.
- `BILAN-ISSUES.md` n’est pas encore mis à jour pour cette vague.
- Prochaine action : finir #131 (lever le test en échec, commit vert, suite complète, seconde vérification) ; commiter le rapport de #132 et la faire vérifier ; finir #133 ; dernière passe de #134, puis troisième vérification ; #135 ; report des copies sur la branche, suite complète et contrôle par mutation ; bilan et lot de décisions pour Alex.

## Reprise du 1er janvier 2027, Mac Studio

Vague des onze issues ouvertes, #125 à #135, partie de la révision `0cf112da78547158e918ea2add85cb3b8420ae50` de `main`. Elle est en cours : aucune issue n’est soldée.

- Cinq études écrites, pas encore relues par un vérificateur indépendant : leurs constats et leurs verdicts restent des propositions. [Arbitrage avant rendu nº 125](research/arbitrage-avant-rendu-125-2027-01-01.md), [consignes sans l’image nº 127](research/consignes-voiceover-127-2027-01-01.md), [aperçu et progression nº 128](research/apercu-progression-128-2027-01-01.md), [HyperFrames sur un film neuf nº 129](research/hyperframes-creation-129-2027-01-01.md), [workflows et pilotes nº 130](research/workflows-pilotes-130-2027-01-01.md). Aucun rendu, aucune installation, aucun essai humain.
- Correctifs #126, #131, #132, #133, #134 et #135 : non commencés. Ordre retenu : #126 partie B puis partie A ; #134 avant #135. Chaque correctif attend un verdict écrit d’un vérificateur indépendant avant d’être dit livré.
- Référence de départ : la suite `film-chain` à `0cf112d`, lancée dans l’arbre principal par `python3 -B -m unittest`, donne 534 tests, `OK`, 13 sautés, en 330 s.
- Un worktree ne contient pas les médias non versionnés. La même suite y donne 17 échecs et 40 erreurs, faute de `capture.mp4`, de `media/*.mp4` et de `voice*.wav` : ce n’est pas un défaut du code. Prendre toute référence dans l’arbre principal.
- Le bac à sable de Codex refuse les ports locaux, `ps`, Chromium et un `sandbox-exec` imbriqué : il ne rejoue que les tests FFmpeg ou Python pur.
- Aucune issue commentée, étiquetée ni fermée. Aucune validation humaine, avec VoiceOver ou à l’écoute, déduite des études.
- Prochaine action : correctif #126 partie B, puis #131, #132 et #134.

## Reprise du 30 décembre 2026, Mac Studio

- [Sous-titres nº 123](research/sous-titres-123-2026-12-30.md) — la mesure temporelle détecte une coupure de quinze images. Seul le contrôle des images exportées repère les quatre pertes de la mire. La version candidate échoue sous le profil réseau du garde sur le Studio.
- [Audio et transitions nº 124](research/audio-transitions-124-2026-12-30.md) — la protection contre l’écrasement est à conserver. Une coupe au milieu de données audio manquantes avance le son d’environ 0,32 s. Avec un témoin sain, le comparateur repère les trois vidéos de transition incomplètes. [Rejeu des coupes](research/rejeu-coupe-124-2026-12-30.md).
- Les deux qualifications sont terminées. Aucune migration ni modification du moteur de production. La prochaine priorité proposée est de vérifier la première vidéo de référence avant de la retenir. Aucune validation humaine ou VoiceOver déduite des essais.
- [Retouche des rushes nº 125](research/retouche-rushes-125-2026-12-30.md) — sur trois mires, le masque ciblé préserve les 300 images attendues. La comparaison détecte le mauvais câble sur 40 images alors que l’assemblage accepte l’extrait. Conserver le protocole de contrôle. Les essais avec VoiceOver et un rush réel restent à mener. Aucun modèle intégré.
- [Consignes sans l’image](research/consignes-sans-image-2026-12-30.md) — grille et deux comparaisons sur la réservation V2 et les fenêtres modales. Trois messages et deux comportements d’Échap reproduits sur les pages locales. Les voix, transcriptions et sous-titres existants ont été contrôlés par fichier. Aucun film modifié ni diffusé.
- Relecture ciblée avec UX Checklist et contre-revues documentaires de Fable et d’Antigravity intégrées. Aucun essai humain des formulations proposées. À la prochaine écriture, appliquer la grille puis relever erreurs, blocages et aides. Les tickets #7, #36 et #101 restent clos.

## Reprise du 26 décembre 2026, Mac Studio

- **Les 18 issues ouvertes ont un état** : 8 livrées, 7 décidées, 2 abandonnées (#11 et #48), 1 close par Alex sur un retour global (#35). Détail, preuves et réserves dans [BILAN-ISSUES.md](BILAN-ISSUES.md).
- **PR #108 à #114 fusionnées** dans l'ordre le 26 décembre, à la demande d'Alex. Les dix-huit issues sont fermées ; #35 l'a été la dernière, sur un retour global accepté par Alex.
- **Film de réservation** : la version 2 (`ff04-room-booking-film-v2`, PR #115) remplace « La réservation est envoyée » par « Le bouton Réserver est activé ». Alex l'a approuvée ; aucune diffusion autorisée. Retour d'écoute #35 et ses limites : [LISTENING-2026-12-26.md](experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/LISTENING-2026-12-26.md).
- **#44** : les 34 films approuvés sont copiés et relus sur le MacBook Pro, dans `~/Claude/projets-ne-pas-versionner/frameforge-films-approuves/`.
- **Voix d'Alex** : troisième voix, par Qwen3-TTS (`film-chain/synthesize_qwen.py --voice alex`). La demander en commandant un film : « avec ma voix ». Installée sur le Mac Studio seulement ; l'enregistrement reste dans `~/.local/share/frameforge/voix/alex/`, jamais dans le dépôt. Kokoro reste la voix par défaut.
- **Contrôle ShipGuard du 26 décembre** : aucun défaut grave, neuf défauts corrigés sur `fix/controle-shipguard`. Prononciation avec apostrophe, phrase refaite seule (`--corriger`), panne de voix sans reste, réécoute de « six » et « les », sous-titres qui se chevauchent, clic sous un bandeau, garde des films, copie de sauvegarde, chemin du poste. Les 87 fiches passent sans refus et les films approuvés n'ont pas bougé.
- **Brouillon à reprendre** : `film-unique-partie4` est refusé par son garde (`film_reference_or_candidate_changed`), déjà avant ces corrections.
- **Prochaine action** : aucune issue ouverte.
- **Capture sur le Studio** : `~/.local/share/shipguard-runtime` n'existe plus et le navigateur de Playwright 1.64.1 manque. Le film d'essai a été capturé avec Playwright 1.65.1, déjà installé dans un autre projet, par `FF_PLAYWRIGHT`.
- **Contrôle par mutation** : bloqué depuis la PR #117 car sa copie ne contenait pas toutes les fiches ; réparé (PR #121), puis étendu le 26 décembre à tous les outils et à l'enveloppe de rendu : 344 contrôles, 343 repérés, un accepté avec sa raison. 63 contrôles n'étaient vus par aucun test ; des tests ont été ajoutés pour 62, sans changer les outils. Restent hors du contrôle : les pilotes archivés `guarded_hyperframes.py` et `guarded_hyperframes_v3.py`, et les gardes propres à chaque film.
- **Film d'essai avec la voix `alex`** : fabriqué en entier le 26 décembre, une phrase refaite par `--corriger`, écouté et accepté par Alex. Essai seulement, ni versionné ni approuvé pour diffusion.

## Reprise du 7 décembre 2026, Mac Studio

- **Film Opquast public.** [« Les dix commandements d’une règle Opquast »](https://youtu.be/Vb7hVMnj8sQ), 6 min 13 s, mis en ligne sur accord d’Alex dans la playlist « Opquast ». Sources sur `main` (PR #95), point d’entrée : `experiments/2026-12-06-mac-studio/opquast-dix-commandements-v2/maitre/film/README.md`. Médias sur les deux Mac dans `~/Claude/projets-ne-pas-versionner/youtube-opquast/`, empreintes dans `SHA256SUMS`. Les essais précédents sont dans `youtube-opquast-essais/` sur le MacBook Pro, et dans le worktree `frameforge-opquast-regle-impossible-pilot` sur le Studio, où rien n’est commité.
- **Licence d’OmniVoice.** Alex ne monétise pas ses films et ne demande pas de confirmation. À revoir seulement avant un usage commercial ; voir les limites dans le README du film.
- **#68.** PR #94 fusionnée : cadence du premier témoin et écritures protégées. PR #96 fusionnée : horodatages SRT et VTT impossibles refusés. La veille ffmpeg-skill 4.40.10 et 4.40.11 ne demande aucun code ; contre-revues publiées sur #68 et #91.
- **#75, Libra-TTS.** Synthèse hors réseau faite sur les deux Mac : huit clips identiques à l’octet, 25 tests verts sur le MacBook Pro. Tous les critères du ticket sont remplis.
- **Choix d’Alex.** #87 : rester en HyperFrames 0.8.33. #67 : garder les vidéos approuvées comme référence, sans les refaire. #91 : attendre un besoin réel.
- **Sous-titres, #37 et #38 fermées.** Destination : YouTube. SRT et VTT y passent : trois phrases au bon moment, accents et apostrophes corrects. Activés sur un film aux sous-titres incrustés, ils doublent le texte. Vidéo de test supprimée.
- **SMART.** Alex garde « Tenable dans le temps » dans le film Opquast.
- **Capsules et tutoriels de l’atelier de courriels.** Sources de 41 capsules dans `experiments/2026-11-23-macbook-pro/essai-builder-composants/` et de 9 tutoriels dans `film-unique-chapitres/`. Les 50 vidéos sont sur YouTube, non répertoriées, depuis le 5 décembre. Leurs fiches et recettes gardent le statut `DRAFT` de la fabrication. Les MP4 restent hors du dépôt.
- **Arbre principal du Studio.** Toujours sur `feature/film-unique`, déjà fusionnée. Ses autres fichiers modifiés ou non suivis sont identiques à `main` ou plus anciens ; rien n’y a été supprimé.

## Reprise du 5 décembre 2026, Mac Studio

- **PR #90, retouche locale.** La relecture a révélé trois contrôles non couverts par les tests : l’audio, le format d’image et la modification d’une entrée pendant l’assemblage. Chacun pouvait être neutralisé sans faire échouer la suite. Le commit `277f189` sur `feature/retouche-locale` ajoute un test pour chacun et chaque mutant fait désormais échouer son test. Le reçu nomme aussi la version de FFmpeg. Résultat : 47 tests réussis et 1 ignoré. Sur le Studio, l’essai Outlook redonne le brouillon `524b4d50ff4e…` à l’octet près et le contre-essai sans cadre rend le code 2. Rapport complété. Sur accord d’Alex, `277f189` a été poussé et la PR #90 fusionnée le 5 décembre 2026 (`1513f62`).
- **#41.** Les deux refus étaient déjà sur `main` depuis #86. Avant #86 (`39ccf8b`), la fiche modifiée restait à `PASS` et le reçu antérieur était accepté. Les deux sont maintenant refusés. Commit `ab03f51` (rebasé sur `1513f62`, range-diff identique à `3d536ae`) sur `fix/approbation-fiche-modifiee`, PR #92 : (1) une fiche approuvée modifiée avec `inputs_sha256` vidé donnait `UNVERIFIED` et donne maintenant `FAIL` ; (2) les 12 films du 3 décembre (`cd541b1`) échouaient sur `main` au contrôle d’approbation et au précontrôle du garde, faute d’empreinte de fiche dans leur document. Ils sont rattachés comme les 21 premiers. Le précontrôle passe maintenant pour les 32 films, contre 20 et 12 refus au départ. Contrôle par mutation (`mutation_check.py`) : 109 mutants, 0 survivant, statut `PASS`, code 0. Suite film-chain après rebase : 345 tests, OK, 4 ignorés (Playwright et environnement Libra-TTS absents du worktree). Alex a confirmé le rattachement des 12 documents et autorisé le push et la PR. PR #92 fusionnée sur accord d’Alex le 5 décembre 2026 (`9682fc6`), #41 fermée.
- **#37 et #38, sous-titres.** Alex ne connaît pas encore la destination et a demandé un test dans VLC et QuickTime. VLC : SRT et VTT externes PASS (minutage, accents, apostrophes). QuickTime : SRT et VTT externes FAIL, le lecteur ne les lit pas (refus explicite du VTT) ; une copie à piste `mov_text` intégrée passe. Constat commun : le texte externe double les sous-titres incrustés du film et, dans VLC, chevauche la bande. Preuves : `research/sous-titres-vlc-quicktime-2026-12-05.md`. Rien n’est publié sur les issues. **Décisions d’Alex : sort des fichiers externes face à l’incrustation, besoin d’une piste intégrée pour QuickTime, commentaire sur #37 et #38.**
- **#91, export XMEML.** Étude documentaire sur accord d’Alex, sans installation ni exécution : ffmpeg-skill v4.40.6 figé à `e95e3b1` (MIT, PR 865 incluse). Verdict EXTRACT_ONLY confirmé : le modèle amont (plans successifs et une musique) ne porte pas la narration placée par scène de FrameForge ; méthode, règle `not_exported` et test aller-retour à extraire. HyperFrames 0.8.33 n’exporte aucune timeline. Premiere Pro et Resolve absents : import UNVERIFIED. Rapport : `research/xmeml-export-etude-2026-12-05.md`. **Reste : contre-revue indépendante, décision d’Alex, rushes autorisés.**
- **Recette des tutoriels et capsules.** Les relevés horodatés des 50 vidéos (silences, sous-titres et phrases resynthétisées) et les limites d’Outlook sont dans [la fiche d’écoute](research/ecoute-tutoriels-capsules-2026-12-05.md). L’écoute humaine reste `UNVERIFIED`. Pour #37 et #38, voir le test VLC et QuickTime ci-dessus. #39 couvre les droits des voix.
- **Bloqué ce jour.** Le MacBook Pro ne répond pas en SSH (`ssh macbook-pro`, délai dépassé). #75, avec sa vérification sur le MacBook Pro, ainsi que #67 et #87 n’ont pas avancé. Les preuves Libra-TTS du 30 novembre ne sont pas reportées dans #75 : 25 tests et des clips identiques au Studio. Il manque aussi la preuve d’une synthèse hors réseau sur le MacBook Pro. #10 et #68 : aucun nouveau refus du garde n’a été observé.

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
#35 est close depuis le 26 décembre 2026. Consigne d'origine : faire l'écoute [#35](https://github.com/Alexmacapple/frameforge/issues/35) du film de réservation par une personne qui n'a jamais vu le film (la partie B, [#36](https://github.com/Alexmacapple/frameforge/issues/36), est déclarée conforme depuis le 28 novembre), avec `experiments/2026-11-23-macbook-pro/ff04-room-booking-film/LISTENING-SHEET.md` et `media/room-booking-son-seul.m4a`. Même feuille prête pour les fenêtres modales (`ff59-film-fenetres-modales-recap/LISTENING-SHEET.md`) ; sa partie B y est déclarée conforme par Alex le 25 novembre, sa partie A reste à faire. [#61](https://github.com/Alexmacapple/frameforge/issues/61) (prononciation par transcription française) attend ces écoutes.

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
- Contrôle par mutation : dernier passage complet le 27 novembre 2026 sur la PR #74 (106/106, 63 minutes) ; à relancer après la prochaine série de changements du garde. Il ne couvrait alors ni `composition_check.py` ni `witness_reference.py`.
- Contrôle de composition : aucun cas réel de débordement de texte n'a été produit ; les textes ne sont relevés qu'à quelques instants du film ; l'interface filmée n'est pas mesurée ; environ 80 secondes de plus avant chaque témoin.
- Le MacBook Pro accepte la clé SSH du Mac Studio depuis le 27 novembre 2026 (`ssh macbook-pro`, autorisation ajoutée par Alex).
- #40/#41, #44, #46, thèmes #5–#12/#15 : consulter leur état courant.

## Règles
GitHub (issues et preuves) reste la source de vérité du suivi. En cas de divergence, vérifier les décisions humaines et les preuves les plus récentes ; ne pas arbitrer silencieusement. Aucun contournement du garde, transfert de média ou diffusion sans autorisation explicite. Respecter PUBLICATION-POLICY.md et la règle de PR pour film-chain et garde.

## Mise à jour de la passation
En fin de session, actualiser ce fichier avec date, SHA de travail, preuves, tickets, blocages et prochaine action concrète. Ne publier la mise à jour distante qu'avec autorisation. Ne pas dupliquer les rapports ou l'historique de PLAN.md.
