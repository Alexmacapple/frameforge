# Aperçu court et progression accessible du rendu

[Étude nº 128](https://github.com/Alexmacapple/frameforge/issues/128) · 1er janvier 2027 · Mac Studio, macOS 27.2.1, Node 26.15.1, FFmpeg 9.0.2 · révision `0cf112d`

**Verdict proposé : EXTRACT_ONLY.** Reprendre une seule chose, la progression que HyperFrames 0.8.33 produit déjà et que FrameForge jette. Les protections demandées existent pour le rendu gardé et sont à réutiliser. L'aperçu d'une fenêtre de temps n'est pas à développer maintenant : son gain n'est pas mesuré.

L'étude a aussi trouvé deux défauts dans la fabrication du témoin : une interruption laisse un processus actif, et une dépendance manquante est annoncée sans sa cause.

Aucun rendu HyperFrames n'a été lancé. Aucun code, film ou témoin n'a été modifié.

## Chemins abrégés

- **Chaîne** : `experiments/2026-11-23-macbook-pro/film-chain/`. Un fichier cité sans dossier s'y trouve.
- **Enveloppe** : `experiments/2026-11-23-macbook-pro/ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py`.
- **Moteur** : `dist/cli.js` du paquet `hyperframes` 0.8.33, lu dans le cache npm du poste (`~/.npm/_npx/e535e5ebedc88761/node_modules/hyperframes/`).

## Ce qui existe déjà

### Rendu et protections

- **Commande unique.** Le rendu gardé et le témoin appellent la même fonction : HyperFrames 0.8.33, hors ligne, deux processus, bac à sable sans réseau extérieur (Enveloppe, lignes 38 à 45 ; `witness_reference.py:84`).
- **Copie isolée.** Le rendu gardé travaille sur une copie et vérifie que les sources n'ont pas changé (Enveloppe, lignes 143 à 163 et 192 à 194).
- **Collision.** Une sortie existante est refusée, lien symbolique compris (Enveloppe, lignes 135 et 136). Le dépôt final ne peut pas écraser un fichier (ligne 199). Le témoin applique le même refus (`witness_reference.py:72`).
- **Interruption du rendu gardé.** Les signaux d'arrêt sont traités et les processus lancés sont arrêtés (Enveloppe, lignes 25 et 178 à 183 ; `test_interruption.py`).
- **Précontrôle.** Empreintes, fiche, médias et référence sont vérifiés avant le rendu (`film_guard.py:181-229`). Un contrôle de composition sans rendu précède chaque témoin (`witness_reference.py:79`).

### Aperçu utilisé comme référence

Un aperçu plus court que le film est déjà refusé, avec une tolérance de 0,08 seconde (`witness_reference.py:113-116`). Le garde applique la même limite au film rendu (`film_guard.py:260`).

Essai du 1er janvier 2027, avec un film synthétique FFmpeg de 4 secondes et `witness_reference.py --from` :

| Aperçu présenté | Code | Motif rendu | Référence écrite |
|---|---|---|---|
| 2 secondes | 2 | témoin de 2.000021 s, fiche de 4 s | non |
| 3,8 secondes | 2 | témoin de 3.800021 s, fiche de 4 s | non |

**Limite.** Le refus porte sur la durée, pas sur un statut « aperçu ». Un brouillon de qualité réduite mais de durée complète ne serait pas arrêté par ce contrôle (déduction du code, non essayée).

### Cache

- La chaîne n'a pas de cache de voix (`README.md:226`).
- Le paquet HyperFrames doit être dans le cache npm. Sinon, le rendu échoue avec `ENOTCACHED` (`README.md:281`).

### Ce que HyperFrames 0.8.33 offre

Relevé par les aides de la commande locale, lancées sans réseau ni droit d'écriture.

- **Progression** : pourcentage, étape et nombre d'images, une ligne par mise à jour hors terminal interactif (Moteur, lignes 147482 à 147492). La capture est annoncée toutes les 30 images (lignes 128102 à 128110).
- **Images fixes** : `snapshot --at` produit des images à des instants choisis, sans rendu.
- **Contrôle ciblé** : `check --at` contrôle des instants choisis.
- **Composition seule** : `render --composition` rend une sous-composition, par exemple un insert.
- **Qualité réduite** : `render --quality draft`.
- **Diagnostic du poste** : `doctor --json` vérifie notamment l'espace libre, FFmpeg et Chrome. Il rend le code 0 même avec `"ok": false` : il faut lire le contenu.
- **Fenêtre de temps : absente.** `render --start=1 --end=2` répond `Unknown flag: --start`, code 1.

Attention à deux réglages de `snapshot`. Il écrit par défaut dans le projet : imposer `-o`. Sa description d'image peut appeler un service extérieur si une clé Gemini est définie : imposer `--describe false`.

## Ce qui manque

### Écart 1 : le rendu est silencieux

**FAIL, démontré.** La sortie normale du moteur est jetée (Enveloppe, ligne 169 ; `witness_reference.py:86`). Ses messages d'erreur ne sont montrés par le garde qu'en cas d'échec, limités aux 700 derniers caractères (Enveloppe, lignes 176 et 177). Le contrôle de composition capture tout sans rien afficher (`composition_check.py:80-87`).

Contre-essai : le moteur est remplacé par un faux programme qui écrit une ligne de progression et un avertissement, puis copie une vidéo de 0,2 seconde. L'enveloppe réelle rend `PASS`. Aucune des deux lignes ne ressort.

Pour un film de 66 secondes, l'attente muette avant le premier verdict serait d'environ 150 secondes. C'est une addition de deux relevés : environ 80 secondes de contrôle et 69 secondes de témoin.

Transmettre la sortie brute ne suffirait pas. Un film de 66 secondes donnerait environ 66 lignes de capture, chacune avec une barre de 25 caractères. Que ce soit pénible avec VoiceOver est une hypothèse à faire confirmer par Alex.

### Écart 2 : interrompre un témoin laisse un processus actif

**FAIL, démontré avec un faux moteur.** Le témoin est lancé par un appel simple, sans l'arrêt des descendants prévu dans l'enveloppe (`witness_reference.py:83-89`).

Essai : le faux moteur lance un sous-processus dans une session séparée, puis le programme du témoin reçoit `SIGTERM`. Il s'arrête avec le code −15. Quatre secondes plus tard, le sous-processus tourne encore.

**UNVERIFIED** : le comportement avec HyperFrames et Chrome réels, et avec Ctrl-C au clavier.

### Écart 3 : une dépendance manquante perd sa cause

**FAIL, démontré.** Avec `npx` absent du `PATH`, puis avec un cache npm vide, le contrôle de composition rend seulement `report_unreadable`. Lancée directement avec un cache vide, la commande HyperFrames donne pourtant `ENOTCACHED`. La cause est perdue, car la sortie d'erreur est capturée sans être restituée (`composition_check.py:80-91`).

Comme ce contrôle précède le témoin, le remède écrit dans `README.md:281` ne peut pas être retrouvé à partir du message affiché.

## Coûts déjà consignés

Aucune de ces durées n'a été remesurée.

| Opération | Coût relevé | Source |
|---|---|---|
| Contrôle avant témoin | environ 80 s | `REPRISE.md:118` |
| Témoin d'un film de 66 s | 69 s | `ff59-film-fenetres-modales-recap/REPORT.md:20` |
| Rendu gardé du même film | 70 s | même ligne |
| Insert seul de 12 s | 11 à 13 s | `ff59-insert-anime/REPORT.md:23` |
| Espace temporaire pour 66 s | environ 16 Go | `REPRISE.md:115` |

Les dossiers `ff59` sont dans `experiments/2026-11-23-macbook-pro/`.

**L'espace disque s'explique.** Avant une capture sur disque, le moteur estime le besoin à 4 octets par pixel et par image. Il refuse si l'estimation dépasse 90 % de l'espace libre (Moteur, lignes 128022 à 128043). Pour 66 secondes en 1920 × 1080 à 30 images par seconde, le calcul donne 16,4 Go. C'est une estimation, pas une occupation mesurée.

| Durée | Estimation du moteur | Espace libre exigé |
|---|---|---|
| 10 s | 2,5 Go | 2,8 Go |
| 45 s | 11,2 Go | 12,4 Go, soit 11,6 Gio |
| 66 s | 16,4 Go | 18,2 Go, soit 17 Gio |
| 90 s | 22,4 Go | 24,9 Go, soit 23,2 Gio |

Ce tableau suppose la capture sur disque. Elle est probable avec deux processus, car l'encodage direct est réservé par défaut à un seul (Moteur, lignes 131992 à 131999). Le chemin réellement suivi n'a pas été observé. Le film Opquast long utilise un seul processus pour éviter la capture sur disque (`experiments/2026-12-06-mac-studio/opquast-dix-commandements-v2/maitre/film/README.md:36`).

**Ce que l'aperçu économiserait.** De l'espace, selon ce calcul. Le gain de temps reste inconnu : les 80 secondes de contrôle resteraient dues si l'aperçu suit le chemin du témoin.

**UNVERIFIED** : mémoire vive, cache chaud et cache froid. Aucun relevé trouvé dans les sources consultées.

## Recouvrements avec les autres tickets

| Ticket | État | Déjà couvert | Conséquence ici |
|---|---|---|---|
| #8 | fermé | recette audiovisuelle du film complet | un aperçu ne la remplace pas |
| #10 | fermé | reprise, interruption, retouche locale | réutiliser, ne pas créer de reprise partielle |
| #41 | fermé | une fiche modifiée perd son approbation | aucun nouveau statut nécessaire |
| #65 | fermé | rendu sans réseau extérieur | garder le même bac à sable |
| #73 | fermé | film intact malgré un autre FFmpeg | sans rapport avec la progression |
| #78 | fermé | témoin muet, noir ou sans voix refusé | contrôle à conserver avant toute référence |
| #123 | fermé | disparition de sous-titres | ne pas refaire |
| #125 | ouvert | retouche de rushes | chantier distinct |
| #126 | ouvert, prioritaire | première référence et synchronisation | passe avant toute modification du témoin |

L'écart 2 et la limite sur les aperçus de durée complète touchent la fabrication du témoin. Ils sont à rapprocher de #126 avant d'ouvrir un autre ticket.

## Extraction proposée

Un filtre de lecture, sans changer la commande de rendu :

1. Annoncer chaque étape : contrôle, capture, encodage, vérification.
2. Pendant la capture, donner « images N sur TOTAL » à 25, 50, 75 et 100 %.
3. Écrire du texte simple sur la sortie d'erreur, sans barre ni couleur.
4. Garder le résultat JSON seul sur la sortie normale. La recette sépare déjà ainsi certains messages (`recette.py:338`).
5. Annoncer « Rendu terminé, vérification en cours » sans écrire `PASS` avant la fin.
6. En cas d'échec, restituer la cause, y compris pour le contrôle de composition.

## Essai isolé à proposer

**Non exécuté. Il demande l'accord d'Alex.** Il se fait sur une copie jetable, après #126. Sous 0.8.33, l'aperçu est une composition courte préparée à part, par exemple l'insert seul.

| Cas | Action | Résultat attendu |
|---|---|---|
| Aperçu valide | rendre un insert de 5 à 10 s | MP4 lisible, durée exacte à 0,08 s près, sources inchangées |
| Interruption | envoyer Ctrl-C puis `SIGTERM` pendant la capture | code non nul, aucun MP4, aucun dossier temporaire, aucun processus après 15 s |
| Dépendance manquante | vider le cache npm simulé, puis retirer FFmpeg du `PATH` | code non nul et cause nommée |
| Film complet | rendre avec et sans filtre de progression | même empreinte de MP4, JSON valide seul sur la sortie normale |
| Aperçu comme référence | le passer à `witness_reference.py --from` | code 2, référence absente ou inchangée |
| Collision | viser une sortie existante | refus, fichier existant inchangé |

**Seuils fixés d'avance.**

- Premier message en moins de 2 secondes.
- Douze messages au plus pour un film de 66 secondes.
- Surcoût de temps inférieur à 2 % sur trois rendus alternés avec et sans filtre. Si la variation naturelle dépasse 2 %, le résultat est UNVERIFIED.
- Empreintes des sources, références et films approuvés inchangées.

**Mesures.** Temps jusqu'au premier message et au premier verdict, temps total, mémoire maximale, espace temporaire maximal, cache chaud et froid.

**Essai humain.** Alex lit la progression avec VoiceOver et dit s'il sait où en est le rendu. Cet essai reste UNVERIFIED tant qu'il n'a pas eu lieu.

## Contrôles exécutés

- Sept suites de la chaîne, lancées par `python3 -B -m unittest` : `test_rendu_garde`, `test_guard_main`, `test_interruption`, `test_rendu_hors_ligne`, `test_outils_fiche`, `test_content_check`, `test_retouche_locale`. Résultat : 97 tests en 26,9 secondes, `OK (skipped=15)`.
- Les 15 tests sautés ne comptent pas comme réussis. Ils demandent des médias absents, dont ceux du film 47.
- Quatre essais avec des programmes ou films synthétiques, décrits ci-dessus. Leur script était temporaire et n'est pas versionné.

## Ce qui reste non vérifié

- Le confort de la progression avec VoiceOver ou NVDA.
- Le nombre réel de lignes émises pendant un rendu complet.
- L'effet du filtre sur le temps de rendu.
- L'arrêt de Chrome et de FFmpeg réels pendant la fabrication d'un témoin.
- L'espace disque réellement occupé.

## Ce qui changerait le verdict

- **Vers NO_CHANGE** : Alex juge les messages inutiles ou gênants.
- **Vers un développement de l'aperçu** : un film neuf montre qu'une correction demande plusieurs rendus complets et qu'un aperçu isolé réduit réellement l'attente.
