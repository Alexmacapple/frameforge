# Aperçu court et progression accessible du rendu

[Étude nº 128](https://github.com/Alexmacapple/frameforge/issues/128) · 1er janvier 2027 · Mac Studio, macOS 27.2.1, Node 26.15.1, FFmpeg 9.0.2

**Révision décrite : `b97335c`.** Tous les renvois fichier et ligne valent pour cette révision. Son code est identique à celui de `0cf112d`, seuls des documents diffèrent. Pour lire un fichier cité : `git show b97335c:CHEMIN`.

**Verdict proposé : EXTRACT_ONLY, inchangé après relecture indépendante, mais mieux délimité.** Reprendre une seule chose, la progression que HyperFrames 0.8.33 produit déjà. Le garde la masque en entier. Le témoin n'en perd qu'une partie : il laisse passer un journal technique, avec au plus un relevé intermédiaire d'images par rendu étudié. L'aperçu d'une fenêtre de temps n'est pas à développer maintenant : son gain n'est pas mesuré.

L'étude a aussi trouvé trois défauts autour du témoin : une interruption laisse un processus actif, une dépendance manquante est annoncée sans sa cause, et un brouillon de durée complète est accepté comme référence.

Aucun rendu HyperFrames n'a été lancé. Aucun code, film ou témoin n'a été modifié.

## Chemins abrégés et sources

- **Chaîne** : `experiments/2026-11-23-macbook-pro/film-chain/`. Un fichier cité sans dossier s'y trouve.
- **Enveloppe** : `experiments/2026-11-23-macbook-pro/ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py`.
- **Reprise ciblée** : `experiments/2026-11-23-macbook-pro/ff10-targeted-resume/`, dossier versionné.
- **Journaux de témoins** : 43 fichiers `temoin.log` sous `experiments/2026-11-23-macbook-pro/essai-builder-composants/serie/`, dont 5 d'essais écartés. Ils sont présents sur le Mac Studio et non versionnés.
- **Moteur** : `dist/cli.js` du paquet `hyperframes` 0.8.33.

**Version du moteur.** Le dépôt rattache la 0.8.33 au commit `6e3308be4f2ab886597fcee7c5896a5f842ec4b6` (`research/audio-transitions-124-2026-12-30.md:87`). Le paquet lu ne porte pas ce SHA : le lien repose sur ce relevé. Le fichier `dist/cli.js` lu a pour SHA-256 `af57f08331c602ce6b5903945bc2b55a565d6b1ab839a26a0fcefbfa620d033f`.

**Ce qui est rejouable hors ligne.** Le paquet n'est plus dans le cache npm du Mac Studio : la commande employée par la chaîne répond aujourd'hui `ENOTCACHED`. Un témoin ou un rendu gardé échouerait donc en l'état. Les lignes du Moteur, les aides et les options citées ici ont été relues et rejouées le 1er janvier 2027 sur une autre copie : l'installation isolée des études #123 et #124 (`research/sous-titres-123-2026-12-30.md:40`), conservée sur ce Mac et non versionnée. Sans cette copie, elles ne sont pas rejouables sans téléchargement.

## Ce qui existe déjà

### Rendu et protections

- **Commande unique.** Le rendu gardé et le témoin appellent la même fonction : HyperFrames 0.8.33, hors ligne, deux processus, bac à sable sans réseau extérieur (Enveloppe, lignes 38 à 45 ; `witness_reference.py:84`).
- **Copie isolée.** Le rendu gardé travaille sur une copie et vérifie que les sources n'ont pas changé (Enveloppe, lignes 143 à 163 et 192 à 194).
- **Collision.** Une sortie existante est refusée, lien symbolique compris (Enveloppe, lignes 135 et 136). Le dépôt final ne peut pas écraser un fichier (ligne 199). Le témoin applique le même refus (`witness_reference.py:72` et `:90`).
- **Interruption du rendu gardé.** Les signaux d'arrêt sont traités et les processus lancés sont arrêtés (Enveloppe, lignes 25 et 178 à 183 ; `test_interruption.py`).
- **Précontrôle.** Empreintes, fiche, médias et référence sont vérifiés avant le rendu gardé (`film_guard.py:181-229`). Un contrôle de composition sans rendu précède chaque témoin (`witness_reference.py:79`).

### Caches

- **Voix.** La chaîne n'a pas de cache de voix (`README.md:226`).
- **Paquet.** HyperFrames doit être dans le cache npm. Sinon, le rendu échoue avec `ENOTCACHED` (`README.md:281`).
- **Images extraites de la capture.** HyperFrames garde ces images dans le dossier temporaire du système, avec un plafond par défaut de 2 Gio (Moteur, lignes 64967 à 64969 et 65235). L'option `--frames-cache-dir` le déplace ou le coupe.

Deux rendus directs des mêmes entrées, dans la Reprise ciblée, montrent ce dernier cache :

| Passage | Extraction | Cache | Source |
|---|---|---|---|
| Premier, interrompu ensuite | 553 ms | 0 succès, 1 échec | `interrupted-render.log:24-25` |
| Second | 4 ms | 1 succès, 0 échec | `resumed-render.log:25-26` |

Cela prouve que le cache existe et sert lors d'un rendu direct. Cela ne prouve ni reprise partielle du rendu, ni gain global : le second passage a capturé de nouveau toutes les images, en 9,7 secondes sur 14,1.

**Dans la chaîne, ce cache ne semble jamais servir.** Les 43 journaux de témoins portent tous 0 succès et 1 échec. Explication déduite du code : la clé du cache contient le chemin et la date de la vidéo (Moteur, lignes 87900 à 87916), or le témoin et le garde rendent chaque fois une copie neuve dans un nouveau dossier. L'extraction y a pris de 0,7 à 4 secondes.

### Ce que HyperFrames 0.8.33 offre

- **Aperçu interactif** : `preview` ouvre le Studio dans un navigateur, sur un serveur local. Quatorze fichiers `package.json` du dépôt l'appellent par leur script `dev` (par exemple `package.json:6` dans la Reprise ciblée). La Chaîne ne l'utilise pas. Il ne produit pas de MP4 borné. Ce script n'impose pas `--offline` : il peut donc télécharger le paquet. Son usage avec VoiceOver est UNVERIFIED.
- **Progression** : pourcentage, étape et nombre d'images, sur la sortie normale, une ligne par mise à jour hors terminal interactif (Moteur, lignes 147482 à 147492). En capture parallèle sur disque, suivie par les 43 témoins étudiés, elle est annoncée toutes les 30 images et à la dernière (lignes 128098 à 128110).
- **Journal technique** : étapes, durées et avertissements, sur la sortie d'erreur (Moteur, lignes 117710 à 117734).
- **Images fixes** : `snapshot --at` produit des images à des instants choisis, sans rendu.
- **Contrôle ciblé** : `check --at` contrôle des instants choisis.
- **Composition seule** : `render --composition` rend une sous-composition, par exemple un insert.
- **Qualité réduite** : `render --quality draft`.
- **Diagnostic du poste** : `doctor --json` examine notamment l'espace libre, FFmpeg, ffprobe et Chrome. Il rend le code 0 même avec `"ok": false`. Ce `false` peut venir d'outils facultatifs, comme Docker arrêté : il faut lire chaque ligne utile.
- **Fenêtre de temps : aucune option déclarée.** L'aide complète de `render` a été relue : aucune de ses options ne fixe un début, une fin ou une plage. `render --start=1 --end=2` répond `Unknown flag: --start`, code 1. Le journal amont n'annonce cette fonction qu'en 0.8.222 (`research/hyperframes-creation-129-2027-01-01.md:61`). Le Moteur connaît une plage d'images interne, pour le rendu réparti (ligne 137869). Son usage direct n'a pas été étudié : UNVERIFIED.

Attention à deux réglages de `snapshot`. Il écrit par défaut dans le projet : imposer `-o`. Sa description d'image peut appeler un service extérieur si une clé Gemini est définie : imposer `--describe false`.

## Un aperçu peut-il passer pour le film ?

Essai du 1er janvier 2027, avec des films synthétiques FFmpeg et une fiche de 4 secondes. « Témoin » désigne `witness_reference.py --from`. « Recette » désigne les contrôles de `recette.py:392-467`, sans écoute.

| Fichier présenté | Témoin | Recette |
|---|---|---|
| 2 secondes | refusé, code 2, référence inchangée | FAIL : durée et voix |
| 3,8 secondes | refusé, code 2, référence inchangée | FAIL : durée |
| 3,93 secondes | **accepté**, référence écrite | FAIL : 118 images au lieu de 120 |
| 4 secondes, 1920 × 1080, très compressé | **accepté**, référence écrite | aucun FAIL, statut UNVERIFIED |

- **Aperçu court : protégé.** Le témoin tolère 0,08 seconde d'écart (`witness_reference.py:113-116`), comme le garde (`film_guard.py:260`). La recette compte en plus les images.
- **Brouillon de durée complète : non protégé à l'entrée. FAIL, démontré avec un fichier synthétique.** Rien ne distingue un brouillon d'un témoin. Une image de 640 × 360 a aussi été acceptée par le témoin. La recette ne donne pas non plus de FAIL à un film de cette définition (`test_recette.py`, `test_healthy_film_has_no_failure`).
- **Il ne devient pas pour autant un film validé.** La recette laisse `revue_humaine` en UNVERIFIED. Si le fichier passe d'abord le garde, `repin.py --record-output` le refuse : « film sans reçu de rendu ». Avec cette fausse référence, le garde refuse ensuite un encodage ordinaire des mêmes images : `output_video_changed`. Le coût serait un film neuf bloqué, pas un faux succès.
- **Film déjà rendu : protégé.** Une fiche qui porte l'empreinte d'un film refuse toute nouvelle référence (`witness_reference.py:163-166`).
- **Approbation.** Le contrôle exige un document humain qui nomme l'empreinte du film et celle de la fiche (`check_manifest.py:651-696`). Il ne sait pas qu'un fichier est un aperçu. Une approbation donnée par erreur à un aperçu n'a pas été essayée : UNVERIFIED.

Un vrai rendu `--quality draft` n'a pas été essayé : UNVERIFIED.

## Ce qui manque

### Écart 1 : la progression est masquée ou partielle

Les deux chemins diffèrent.

| Chemin | Sortie normale | Sortie d'erreur | Statut |
|---|---|---|---|
| Rendu gardé | jetée (Enveloppe, ligne 169) | retenue, montrée seulement en cas d'échec, 700 derniers caractères (lignes 170 à 177) | silence : FAIL, démontré |
| Témoin, contrôle de composition | retenue (`composition_check.py:80-87`) | retenue | silence : FAIL, établi par le code |
| Témoin, rendu | jetée (`witness_reference.py:86`) | transmise | pas silencieux ; intelligibilité UNVERIFIED |

Contre-essai : le moteur est remplacé par un faux programme qui écrit une ligne sur chaque sortie, puis copie une vidéo synthétique. Les deux outils réels rendent `PASS`. Avec le garde, aucune ligne ne ressort. Avec le témoin, seule celle de la sortie d'erreur ressort.

**Ce que le témoin montre vraiment**, d'après les 43 journaux, pour des films de 16 à 35 secondes, sous Node 24.22.1 :

- les étapes sont annoncées : compilation, extraction, son, capture, encodage, assemblage ;
- les annonces régulières `Capturing frame` manquent, car elles passent par la sortie normale. Des compteurs (`framesCompleted`, `totalFrames`) figurent dans le JSON, mais six journaux seulement donnent une valeur intermédiaire pendant la capture ;
- pendant la capture, de 16 à 39 secondes, il sort au plus une ligne. La capture occupe de 59 à 85 % du temps du moteur ;
- chaque journal compte de 53 à 105 lignes. De 18 à 70 d'entre elles répètent `/bin/ps: Operation not permitted`. Les lignes d'étape contiennent du JSON et atteignent 444 caractères.

Que ce journal soit pénible ou inutilisable avec VoiceOver est une hypothèse à faire confirmer par Alex.

**Durée de l'attente.** Pour un film de 66 secondes, le premier verdict du témoin viendrait après environ 150 secondes. C'est une estimation, somme de deux relevés : environ 80 secondes de contrôle, sans aucun message, puis 69 secondes de témoin, avec le journal décrit ci-dessus. Le rendu gardé du même film a pris 70 secondes, sans message.

**Transmettre la sortie brute ne suffirait pas.** Un film de 66 secondes compte 1 980 images, donc au moins 66 annonces de capture, chacune avec une barre de 25 caractères. Le nombre réel serait plus élevé, car le moteur répète ses annonces. Dans `resumed-render.log:70-143`, 485 images donnent 33 annonces, dont 16 à zéro. Ce rendu utilisait quatre processus, la Chaîne en utilise deux : le nombre exact reste UNVERIFIED.

### Écart 2 : interrompre un témoin laisse un processus actif

**FAIL, démontré avec un faux moteur.** Le témoin est lancé par un appel simple, sans l'arrêt des descendants prévu dans l'Enveloppe (`witness_reference.py:83-89`).

Essai : le faux moteur lance un sous-processus dans une session séparée, puis le seul programme du témoin reçoit un signal. État quatre secondes plus tard :

| Signal | Code | Sous-processus | Dossier `.temoin-` | MP4 |
|---|---|---|---|---|
| `SIGTERM` | −15 | encore actif | reste sur le disque | aucun |
| `SIGINT` | −2 | encore actif | supprimé | aucun |

**Indice avec le vrai moteur.** Après un rendu direct tué par `SIGKILL` (`interruption.json`), le suivant a annoncé `Recovered 1 orphaned browser process tree` (`resumed-render.log:8`). Ce message ne prouve ni l'origine du processus, ni son arrêt effectif : UNVERIFIED. Ce n'était pas un témoin lancé par la Chaîne.

**UNVERIFIED** : le comportement du témoin avec HyperFrames et Chrome réels, et avec Ctrl-C au clavier, qui atteint tout le groupe de processus.

### Écart 3 : une dépendance manquante perd sa cause

**FAIL, démontré pour le témoin dans deux cas.** Avec `npx` absent du `PATH`, puis avec un cache npm vide, le témoin répond seulement `composition refusée : report_unreadable`. La sortie d'erreur est retenue sans être restituée (`composition_check.py:80-91`). Le remède de `README.md:281` ne peut donc pas être retrouvé à partir du message.

**Le garde, lui, nomme la cause** dans ces deux cas : `execvp() of 'npx' failed`, puis `ENOTCACHED`.

Bilan par dépendance :

| Dépendance | Contrôle existant | Message en cas de manque | Remède indiqué |
|---|---|---|---|
| HyperFrames 0.8.33 | version imposée par la commande ; disponibilité hors ligne vérifiée par `test_composition_check.py:38-50`, pas par les outils | cause perdue par le témoin, nommée par le garde | `README.md:281`, absent du message |
| `sandbox-exec` | avant le rendu (Enveloppe, lignes 40 à 42) | `no_network_sandbox_unavailable` | aucun |
| FFmpeg et ffprobe | aucun dans la Chaîne ; le Moteur les contrôle avant le rendu (lignes 138839 à 138903 et 147955 à 147969) ; version non figée (`README.md:295`) | `witness_reference.py --from` nomme `ffprobe` | donné par le Moteur, pas par `--from` |
| Médias | garde : empreinte de chaque fichier (`film_guard.py:197-200`) | `asset_changed`, suivi du nom | aucun |
| Médias, pour le témoin | aucun : un fichier absent est ignoré à la copie (`witness_reference.py:62-66`) | aucun avec le faux moteur, témoin accepté | aucun |
| Polices | aucun dans la Chaîne ; la composition demande Arial (`build_from_fiche.py:28`) | le Moteur avertit sans échouer (lignes 124125 à 124137 et 124486 à 124513) ; le garde masque cet avertissement | donné par le Moteur |
| Chrome | aucun dans la Chaîne ; `doctor` l'examine | UNVERIFIED | UNVERIFIED |
| Espace disque | aucun dans la Chaîne ; le Moteur refuse juste avant la capture (lignes 128028 à 128043) | espace estimé et espace libre | donné par le Moteur |
| Accès aux processus | aucun ; `/bin/ps` est refusé dans le bac à sable | répété dans les 43 journaux, sans empêcher `PASS` | aucun |

- Pour la voix absente, le vrai contrôle de HyperFrames pourrait refuser la composition : UNVERIFIED.
- Pour les polices, le comportement est déduit du code. Aucun cas de police manquante n'a été produit. Aucun des 43 journaux ne porte cet avertissement.
- Les droits d'écriture n'ont pas été étudiés.

**Proposition, non réalisée.** Avant le témoin et le rendu gardé, vérifier la présence de `npx` et de `sandbox-exec`, la réponse hors ligne de HyperFrames et la présence des médias déclarés. Pour FFmpeg, ffprobe et l'espace libre, restituer les diagnostics de HyperFrames. Afficher pour chaque manque son nom et son remède, sans rien installer ni télécharger. Réutiliser la fonction de `test_composition_check.py:38-50` et les lignes utiles de `doctor --json`.

## Coûts déjà consignés

Aucune de ces durées n'a été remesurée.

| Opération | Coût relevé | Source |
|---|---|---|
| Contrôle avant témoin | environ 80 s | `REPRISE.md:130` |
| Témoin d'un film de 66 s | 69 s | `ff59-film-fenetres-modales-recap/REPORT.md:20` |
| Rendu gardé du même film | 70 s | même ligne |
| Témoins de 16 à 35 s, moteur seul | 20 à 54 s | 43 journaux de témoins |
| Insert seul de 12 s | 11 à 13 s | `ff59-insert-anime/REPORT.md:23` |
| Espace temporaire pour 66 s | environ 16 Go | `REPRISE.md:127` |

Les dossiers `ff59` sont dans `experiments/2026-11-23-macbook-pro/`.

**L'espace disque s'explique.** Avant une capture sur disque, le moteur estime le besoin à 4 octets par pixel et par image. Il refuse si l'estimation dépasse 90 % de l'espace libre (Moteur, lignes 128022 à 128043). Pour 66 secondes en 1920 × 1080 à 30 images par seconde, le calcul donne 16,4 Go. C'est une estimation, pas une occupation mesurée. Ce refus a déjà bloqué un témoin (`ff59-film-fenetres-modales-recap/REPORT.md:21`).

| Durée | Estimation du moteur | Espace libre exigé |
|---|---|---|
| 10 s | 2,5 Go | 2,8 Go |
| 45 s | 11,2 Go | 12,4 Go, soit 11,6 Gio |
| 66 s | 16,4 Go | 18,2 Go, soit 17 Gio |
| 90 s | 22,4 Go | 24,9 Go, soit 23,2 Gio |

Ce tableau suppose la capture sur disque. C'est bien le chemin suivi dans les 43 journaux de témoins, tous à deux processus : l'encodage direct est réservé par défaut à un seul (Moteur, lignes 131992 à 132000). Le film Opquast long utilise un seul processus pour éviter la capture sur disque (`experiments/2026-12-06-mac-studio/opquast-dix-commandements-v2/maitre/film/README.md:36`).

**Ce que l'aperçu économiserait.** De l'espace, selon ce calcul. Le gain de temps reste inconnu : les 80 secondes de contrôle resteraient dues si l'aperçu suit le chemin du témoin.

**UNVERIFIED** : mémoire vive, et gain global d'un cache chaud sur un rendu complet. Seule l'extraction a été relevée à froid et à chaud.

## Recouvrements avec les autres tickets

| Ticket | État | Déjà couvert | Conséquence ici |
|---|---|---|---|
| #8 | fermé | recette audiovisuelle du film complet | un aperçu ne la remplace pas |
| #10 | fermé | reprise, interruption, retouche locale | réutiliser, ne pas créer de reprise partielle |
| #41 | fermé | une fiche modifiée perd son approbation | aucun nouveau statut d'approbation nécessaire |
| #65 | fermé | rendu sans réseau extérieur | garder le même bac à sable |
| #73 | fermé | film intact malgré un autre FFmpeg | sans rapport avec la progression |
| #78 | fermé | témoin refusé s'il est muet, noir, figé, ou si les silences détectés couvrent au moins 80 % d'une phrase | contrôle à conserver avant toute référence |
| #123 | fermé | disparition de sous-titres | ne pas refaire |
| #125 | ouvert | retouche de rushes | chantier distinct |
| #126 | ouvert, prioritaire | première référence et synchronisation | passe avant toute modification du témoin |

**Limite de #78.** Le contrôle mesure un niveau sonore et des silences, pas une voix humaine (`content_check.py:113-134`). Une simple tonalité placée aux bons instants suffit à le franchir (`test_content_check.py:49-65` et `:259-265`).

L'écart 2, l'écart 3 et l'acceptation d'un brouillon de durée complète touchent la fabrication du témoin. Ils sont à rapprocher de #126 avant d'ouvrir un autre ticket.

## Extraction proposée

Proposition, non réalisée. La commande de rendu ne change pas, mais le garde et le témoin doivent lire sa sortie normale au lieu de la jeter.

1. Annoncer chaque étape : contrôle, capture, encodage, vérification.
2. Pendant la capture, donner « images N sur TOTAL » à 25, 50, 75 et 100 %, si les compteurs sont fiables.
3. Écrire du texte simple sur la sortie d'erreur, sans barre ni couleur.
4. Ranger le journal technique complet dans un fichier et donner son chemin, sans perdre les avertissements.
5. Garder le résultat JSON seul sur la sortie normale. La recette sépare déjà ainsi certains messages (`recette.py:338`).
6. Annoncer « Rendu terminé, vérification en cours » sans écrire `PASS` avant la fin.
7. En cas d'échec, restituer la cause, y compris pour le contrôle de composition.

### Fiabilité des compteurs

Règles proposées :

- **Répétition** : une annonce identique à la précédente n'est pas transmise.
- **Monotonie** : si le nombre d'images recule, arrêter les nombres et dire seulement « capture en cours ».
- **Total** : il doit rester constant et valoir la durée de la fiche multipliée par 30, à une image près.
- **Concordance finale** : comparer le total annoncé aux images réellement décodées dans le MP4. Un écart est signalé. Il ne remplace pas le verdict du garde.

Ces règles ont été confrontées au journal `resumed-render.log` :

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/ff10-targeted-resume"
python3 - <<'PY'
import re
log = open("resumed-render.log").read()
seen = [(int(n), int(t)) for n, t in re.findall(r"Capturing frame (\d+)/(\d+)", log)]
counts = [n for n, _ in seen]
print("annonces", len(seen), "à zéro", counts.count(0), "distinctes", len(set(counts)))
print("croissantes", counts == sorted(counts), "totaux", {t for _, t in seen}, "dernière", seen[-1])
PY
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 media/resumed.mp4
```

Résultat : 33 annonces, dont 16 à zéro, 18 valeurs distinctes, suite croissante, total constant de 485, dernière annonce 485 sur 485, puis 485 images décodées. Les compteurs sont donc justes dans ce cas. Avec deux processus, après une nouvelle tentative de capture ou en cas d'échec, c'est UNVERIFIED.

## Isolation et marquage d'un aperçu

Proposition, à appliquer seulement si un aperçu est un jour développé. Rien de cela n'existe aujourd'hui.

- **Destination dédiée** : `local/apercus/` dans le dossier du film. Git ignore déjà `local/` (`.gitignore:24`). Jamais `media/`, ni le nom du film, ni celui du témoin en `-draft.mp4`.
- **Nom obligatoire** : `FILM-BROUILLON-PARTIEL-DEBUT-FIN.mp4`, avec les bornes en millisecondes.
- **Fiche jointe**, sans laquelle l'aperçu n'est pas déposé : statut `BROUILLON/PARTIEL`, identifiant du film, empreinte de la fiche, empreinte des entrées, bornes demandées et durée mesurée, version du moteur et options, empreinte de l'aperçu. Les fonctions d'empreinte existent (`check_manifest.py:131` et `:141`).
- **Rattachement vérifiable** : recalculer ces empreintes. Si l'une diffère, l'aperçu est déclaré périmé.
- **Collision** : réutiliser le refus et le dépôt sans écrasement de l'Enveloppe (lignes 135, 136 et 199).
- **Refus explicite** : `witness_reference.py --from` doit refuser un fichier dont l'empreinte figure dans une fiche d'aperçu, même renommé. Cette protection complète celle de la durée et dépend de #126.
- **Marque dans l'image** : elle modifierait la composition. Elle n'est pas retenue sans décision d'Alex.

Un aperçu réussi ne prouverait ni que le film entier est correct, ni que sa diffusion est autorisée.

## Essai isolé à proposer

**Non exécuté. Il demande l'accord d'Alex.** Il se fait sur une copie jetable, après #126. Il faut d'abord remettre HyperFrames 0.8.33 dans le cache npm, donc un téléchargement autorisé. Sous 0.8.33, l'aperçu est une composition courte préparée à part, par exemple l'insert seul. Ses bornes sont celles de l'insert dans le film.

| Cas | Action | Résultat attendu |
|---|---|---|
| Aperçu valide | rendre un insert de 5 à 10 s | MP4 lisible, durée exacte à 0,08 s près, nom et fiche jointe conformes, sources et fichiers approuvés inchangés |
| Aperçu périmé | modifier la copie de la fiche après l'aperçu | rattachement refusé |
| Interruption | envoyer Ctrl-C puis `SIGTERM` pendant la capture, sur deux rendus | code non nul, aucun MP4, aucun dossier temporaire, aucun processus après 15 s |
| Dépendance manquante | vider le cache npm simulé, puis retirer FFmpeg du `PATH`, puis une voix, puis nommer une police inconnue | manque et remède nommés avant le rendu |
| Film complet | rendre avec et sans filtre de progression | même empreinte de MP4, JSON valide seul sur la sortie normale |
| Compteurs | comparer annonces, total et images décodées | les quatre règles ci-dessus tenues |
| Recette intégrale | passer `recette.py` sur les deux films complets | mêmes contrôles, mêmes statuts, aucun contrôle absent |
| Aperçu comme référence | le passer à `witness_reference.py --from` | code 2, référence absente ou inchangée |
| Brouillon de durée complète | rendre en `--quality draft`, puis le passer à `--from` | code 2 attendu ; accepté aujourd'hui avec un fichier synthétique |
| Aperçu comme film | le placer sous le nom du film sur la copie, puis lancer la recette et `repin.py --record-output` | recette en FAIL, inscription refusée |
| Aperçu comme approbation | rédiger sur la copie une approbation qui nomme l'aperçu | contrôle de la fiche en FAIL |
| Collision | viser une sortie existante | refus, fichier existant inchangé |

**Seuils fixés d'avance.**

- Premier message en moins de 2 secondes.
- Douze messages au plus pour un film de 66 secondes.
- Surcoût de temps inférieur à 2 % sur trois rendus alternés avec et sans filtre. Si la variation naturelle dépasse 2 %, le résultat est UNVERIFIED.
- Empreintes des sources, références et films approuvés inchangées.
- Aucun faux succès.

**Mesures.** Temps jusqu'au premier message et au premier verdict, temps total, mémoire maximale, espace temporaire maximal, cache chaud et froid.

**Essai humain.** Alex lit la progression avec VoiceOver et dit s'il sait où en est le rendu. Cet essai reste UNVERIFIED tant qu'il n'a pas eu lieu.

## Contrôles exécutés

### Suites existantes

```bash
cd "$(git rev-parse --show-toplevel)"
t=$(mktemp -d)
git archive b97335c experiments/2026-11-23-macbook-pro | tar -x -C "$t"
(cd "$t/experiments/2026-11-23-macbook-pro/film-chain" && python3 -B -m unittest \
  test_rendu_garde test_guard_main test_interruption test_rendu_hors_ligne \
  test_outils_fiche test_content_check test_retouche_locale)
rm -rf "$t"
```

Résultat : 97 tests en une demi-minute environ, `OK (skipped=15)`. Les 15 tests sautés ne comptent pas comme réussis : 11 demandent les voix du film 47, 3 son témoin et 1 des témoins locaux. Ces médias ne sont pas versionnés.

### Cache npm actuel

`npx --yes --offline hyperframes@0.8.33 --version` répond `npm error code ENOTCACHED`, code 1.

### Aides et options du moteur

`HF` désigne le dossier `bin` d'un paquet `hyperframes` 0.8.33 déjà installé. Sans cette copie locale, ce bloc n'est pas rejouable. Le bac à sable interdit le réseau et toute écriture hors du dossier temporaire et de `/dev`.

```bash
t=$(cd "$(mktemp -d)" && pwd -P)
hf() {
  sandbox-exec -p "(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath \"$t\") (subpath \"/dev\"))" \
    env HOME="$t" TMPDIR="$t" HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 node "$HF/hyperframes.mjs" "$@"
}
hf --version
hf render --help
hf render --start=1 --end=2; echo "code $?"
hf doctor --json; echo "code $?"
rm -rf "$t"
```

Résultat : `0.8.33`, l'aide sans option de plage, `Unknown flag: --start` avec le code 1, puis un diagnostic `"ok": false` avec le code 0. Les aides de `snapshot`, `check` et `preview` ont été lues de la même façon.

### Essais synthétiques

Sorties du garde et du témoin, interruption, dépendances manquantes, aperçus présentés comme témoin et comme film : ces essais ont utilisé les outils extraits de `b97335c`, un faux moteur et de courtes vidéos FFmpeg. Leur script était temporaire et n'est pas versionné. Ils ne sont donc pas rejouables à l'identique.

## Ce qui reste non vérifié

- Le confort de la progression et du journal actuel avec VoiceOver ou NVDA.
- L'accessibilité du Studio ouvert par `preview`.
- Le nombre réel de lignes et la fiabilité des compteurs avec deux processus.
- L'usage possible des compteurs déjà présents dans le journal technique : attendu.
- L'inventaire des caches de navigateur et de polices : attendu.
- La disponibilité hors ligne du navigateur que le rendu choisit, qui peut différer de celui de `doctor` : UNVERIFIED.
- Le contrôle général d'espace disque de HyperFrames avant le rendu, distinct de l'estimation avant capture : attendu.
- L'effet du filtre sur le temps de rendu.
- L'arrêt de Chrome et de FFmpeg réels pendant la fabrication d'un témoin.
- L'espace disque réellement occupé et la mémoire vive.
- Le gain global d'un cache chaud.
- Le comportement réel avec une voix ou une police manquante.
- Un vrai rendu `--quality draft` présenté comme témoin, et une approbation donnée à un aperçu.

## Ce qui changerait le verdict

- **Vers NO_CHANGE** : Alex juge les messages inutiles ou gênants.
- **Vers un développement de l'aperçu** : un film neuf montre qu'une correction demande plusieurs rendus complets et qu'un aperçu isolé réduit réellement l'attente.

## Relecture indépendante

Deux relectures par Codex, le 1er janvier 2027. Verdict reçu : FAIL les deux fois. Le verdict EXTRACT_ONLY a été jugé défendable les deux fois. Les points de la seconde relecture sont corrigés dans cette version, inscrits dans « Ce qui reste non vérifié » ou listés ci-dessous comme réserve non levée. Vérification de clôture par Codex, bornée à ces points : aucun point ouvert ; deux formulations inexactes de cette section, corrigées depuis sans nouvelle relecture.

**Réserves non levées**

- L'emplacement de l'installation isolée du moteur n'est pas donné, car le dépôt est public. Seule son empreinte l'est.
