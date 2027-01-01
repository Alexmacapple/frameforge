# Première référence, couche abandonnée et présence des sous-titres

[Issue nº 126](https://github.com/Alexmacapple/frameforge/issues/126), partie B et complément nº 123, le 1er janvier 2027. Les parties A (synchronisation du son) et C (protection des sources) ne sont pas traitées ici.

Révisions : départ `b97335c`, tests rouges `ecebd9b`, correctif `3adecdc`. Ce premier correctif a été refusé ; la reprise part de `6a1cfec`, avec ses tests rouges en `906904e` (voir « Relecture indépendante »). Les images sont numérotées à partir de zéro, à 30 images par seconde.

## Résultat

- Un rendu dont le moteur signale une couche abandonnée est refusé avant dépôt, par le garde et par le témoin, même si le MP4 se décode et si le code de sortie est 0.
- Un élément prévu et déclaré par un repère valable, absent, recouvert ou d'une autre couleur sur une seule image, empêche d'écrire la première référence et donne `FAIL` à la recette. Cela vaut si la perte change d'au moins 17 sur 255 une case du rectangle mesuré ; en dessous, elle passe (voir « Ce que le contrôle ne prouve pas »).
- Sans preuve, le statut est `UNVERIFIED`. Un import `--from` sans journal ni repère n'annonce plus `PASS`.
- **Aucun film existant n'a de repère.** Le contrôle de présence y rend donc `UNVERIFIED`. Il ne protégera un film réel qu'une fois ses repères fabriqués. Un essai sur trois films du dépôt, avec des repères jetables, est décrit plus bas.

## Contrôles déjà en place

| Cas | Contrôle existant | Décision |
|---|---|---|
| Nouveau rendu différent du témoin | `test_film_guard.py`, `test_reencoded_picture_refused` | REUSE_EXISTING |
| Film approuvé remplacé par un autre fichier | `test_film_guard.py`, `test_render_must_reproduce_the_approved_film` | REUSE_EXISTING |
| Sous-titre recouvert à un instant relevé par HyperFrames | `composition_check.py`, mesuré par l'étude nº 123 | REUSE_EXISTING, mais rien entre deux relevés ni après export |
| Fichier SRT ou VTT absent, vide ou décalé | `test_recette.py`, `test_each_missing_or_empty_output_fails`, `test_vtt_not_declared_fails`, `test_shifted_subtitle_fails` | REUSE_EXISTING |
| Piste de sous-titres ajoutée au MP4 | `test_film_guard.py`, `test_film_with_lying_subtitle_track_rejected` | REUSE_EXISTING |
| Première référence incomplète, couche abandonnée, sous-titre perdu dans le MP4 | Aucun, faux succès reproduits | Contrôle ajouté |

## Méthode

**Couche abandonnée.** HyperFrames 0.8.33 écrit `skipping overlay` sur sa sortie d'erreur. Le message vient d'un journal réel de l'étude nº 124. Il est reconnu à sa forme : ces mots finissent le texte du message, avant ses données, et le niveau n'est pas `INFO`. Le refus garde le message, la scène, l'image et l'instant. Un journal importé doit finir par le message `artifact validated` au niveau `INFO`, lu dans ses données, sans erreur ni autre rendu ensuite. Une seconde forme du message ne donne pas l'image : le refus dit alors « image inconnue ».

**Présence.** La fiche donne les éléments affichés et leur fenêtre. Le fichier `presence-reference.json` donne pour chacun une image attendue et la même sans l'élément. Leurs différences situent l'élément. Tout le rectangle qui les entoure est comparé, en rouge, vert et bleu, sur toutes les images décodées de la fenêtre. Le format est décrit dans le README de `film-chain`.

Seuils et bornes écrits dans `test_presence.py` avant la correction :

- **Case perdue** : écart moyen de plus de 16 sur 255, dans une grille de 96 × 54. Valeurs reprises de `comparer_rendus.py`.
- **Fenêtre** : début inclus, fin exclue, aucune image de grâce. Début et durée sont arrondis par la fonction même de la composition (`build_from_fiche.number`). Sur le MP4 approuvé du film 47, les bornes calculées tombent exactement sur les images mesurées pour le titre et les sept sous-titres.

## Mesures sur la mire

Mire de quatre secondes, 640 × 360, fond fixe, sans texte réel : des traits clairs sur une bande opaque. Sur la mire saine, l'écart va de 0 à 2 sur 255.

| Scène et élément | Fenêtre prévue | Défaut injecté | Mesuré au correctif | Avant | Après |
|---|---|---|---|---|---|
| `scene-1`, `pont` | Images 30 à 59 | Couche absente à l'image 45 | Image 45, 1,500 s, écart 204 | PASS | BLOCKED |
| `scene-1`, `pont` | Images 30 à 59 | Couche absente partout | Images 30 à 59 | PASS | BLOCKED |
| `scene-1`, `caption1` | Images 15 à 53 | Absent à l'image 20 | Image 20, 0,667 s, écart 205 | PASS au témoin, aucun échec à la recette | BLOCKED, FAIL |
| `scene-2`, `caption2` | Images 75 à 113 | Absent quinze images | Images 85 à 99 | Aucun échec | FAIL |
| `caption1` et `caption2` | Idem | Première et dernière images | Images 15 et 113 | Aucun échec | FAIL |
| `scene-1`, `caption1` | Images 15 à 53 | Rectangle opaque, trois couleurs | Images 30 à 44 | Aucun échec | FAIL |
| `scene-1`, `caption1` | Images 15 à 53 | Un seul trait recouvert | Image 20 | Aucun échec | FAIL |
| `scene-2`, `caption2` | Images 75 à 113 | MP4 modifié après export | Image 100, 3,333 s | Aucun échec | FAIL |
| `scene-b` | Sans objet | Message d'abandon, code 0 | Image 45, 1,500 s | Déposé | Refusé |

La mire saine reste acceptée. Un fondu prévu n'est pas une disparition : ses images sont `UNVERIFIED`, ou mesurées si chacune a son repère.

## Rejeu sur les rendus réels de l'étude nº 123

Relevé local sur les MP4 conservés de cette étude, rendus par HyperFrames 0.8.33 et 0.10.79 avec un vrai texte en 1920 × 1080. Ces fichiers ne sont pas versionnés : ce relevé ne se rejoue que sur la machine qui les garde. Le repère est l'image 40 du rendu intact, distinct des films jugés. Les deux versions perdent les mêmes images.

- **Intact** : aucune image perdue, écart 1.
- **Coupure longue et rectangle opaque** : images 45 à 59.
- **Coupure brève** : image 47, 1,567 s.
- **Copie modifiée après export** : image 60, 2,000 s.
- **Opacité de 0,49 et de 0,50** : les 61 images diffèrent du repère, écart de 67 à 69. L'étude nº 123 y voyait un texte présent. Le contrôle dit ici « différent de ce qui est prévu », pas « disparu ».

## Ce que le contrôle ne prouve pas

**Ce qu'un `PASS` affirme** : sur chaque image de la fenêtre, le rectangle de chaque élément déclaré ressemble à l'image attendue, à 16 sur 255 près par case et par couleur. **Ce qu'il n'affirme pas** : que le repère est juste, ni que le reste de l'image est intact, ni que le texte est lisible, synchronisé ou approuvé. Les mêmes limites sont écrites dans le README de `film-chain`.

Limites où un film abîmé garde son `PASS` :

- **Détail trop petit ou trop pâle** : la perte change une case de 16 sur 255 ou moins. Mesuré : texte `0x1c1c1c` perdu sur une bande `0x111111`, et sous-titre à 95 % d'opacité. Un second repère, dont l'image « sans » garde la bande vide, fait passer le premier cas à `UNVERIFIED`. Baisser le seuil refuserait des films réencodés sains.
- **Bord de l'élément de la couleur du fond** : une partie qui dépasse du rectangle sans se distinguer du fond n'est pas mesurée. Les deux images du repère sont identiques à cet endroit : rien n'y signale la partie.
- **Repère faux** : paire inversée, ou tirée d'un film abîmé. L'outil exige une origine écrite, sans pouvoir la vérifier.
- **Hors du rectangle ou de la fenêtre** : un élément resté trop longtemps à l'écran, affiché trop tôt ou en double n'est pas cherché.
- **Zone réduite de la capture** : si les deux images du repère ne diffèrent que dans un coin, seul ce coin est mesuré. La part de l'image mesurée figure dans le détail du contrôle.

Limites où un film sain n'obtient pas `PASS` :

- **Fond mobile ou sous-titre animé** : déclarer `fixed_background` à `false`. L'élément reste `UNVERIFIED` et se regarde à l'œil. Un fond déclaré fixe à tort donne un faux `FAIL`. Cela vaut pour tout le rectangle, y compris l'intérieur d'un cadre posé autour de la capture.
- **Film très compressé** : à CRF 45 et 51, la mire saine est refusée comme altérée. À CRF 35, elle passe.
- **Cadence autre que 30 images par seconde** : `UNVERIFIED`, même si tout est présent.

Autres points :

- **Lisibilité, qualité perçue, synchronisation avec la voix** : UNVERIFIED.
- **Approbation humaine, VoiceOver, NVDA** : UNVERIFIED, aucun essai.
- **Couche que personne ne déclare** : elle n'est pas cherchée si la fiche ne la prévoit pas.
- **Journal donné par `--journal`** : rien ne prouve qu'il est celui du témoin. Seul le rendu lancé par l'outil donne cette certitude.
- **Code de sortie de `witness_reference.py`** : `UNVERIFIED` garde le code 0, qui signifie « référence écrite ». Lire le statut, pas seulement le code.
- **Chemin habituel du garde** : UNVERIFIED. La panne n'a pas été provoquée dans un vrai rendu ; le moteur est remplacé par une copie de fichier qui écrit le message réel.

## Preuves et rejeu

Depuis la racine du dépôt :

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
python3 -B -m unittest test_presence
python3 -B -m unittest
```

Premier tour :

- **À `ecebd9b`** : `Ran 16 tests`, `FAILED (failures=15)`, aucune erreur. Les 15 échecs comprennent trois sous-cas de couleur d'un même test. Les trois témoins sains passent.
- **Mêmes 16 tests avec le correctif** : `OK`. Treize tests ont été ajoutés ensuite dans le commit vert ; ils couvrent le périmètre et l'option `--journal`, et n'ont pas d'état rouge.
- **Suite complète à `3adecdc`** : `Ran 563 tests in 322.844s`, `OK (skipped=16)`. Aucun échec, aucune erreur. La référence était de 534 tests, dont 13 sautés.
- **Trois tests sautés de plus** : `test_composition_check.RealComposition`. HyperFrames 0.8.33 n'est plus dans le cache npm de la machine. Ces trois contrôles réels n'ont donc pas été rejoués ; `composition_check.py` n'est pas modifié. Les 13 autres demandent Playwright.
- **Contrôles retirés un à un** : 24 sur 24 font échouer un test. La relecture en a trouvé quatre autres qu'aucun test ne tenait. Essai fait sur des copies jetables des deux dossiers d'outils, avec les mutants déclarés dans `mutants_outils.py`. Le contrôle par mutation complet n'a pas été lancé.
- **Films approuvés** : la recette du film 47 et celle de la réservation ne donnent aucun `FAIL`. Le nouveau point y est `UNVERIFIED`.

Un test existant a changé : `test_content_check.ExitCode` suit le code 2 que `content_check.py` rend désormais quand une présence n'est pas vérifiée.

## Relecture indépendante

Relecture du 1er janvier 2027, à `71dcfb9` : **FAIL**. Le défaut de l'issue était corrigé, mais cinq films abîmés passaient, deux entrées saines étaient refusées et quatre contrôles n'étaient tenus par aucun test.

### Causes

- **Zone de mesure** : le contrôle ne gardait que les valeurs où l'image avec l'élément diffère de l'image sans lui. Un trait de la couleur du fond posé sur une bande sombre n'en fait pas partie, alors que sa perte laisse voir la bande. De même, un rose posé sur ce bleu ne diffère du fond que par le rouge : un aplat rouge pur passait pour lui. La mesure écartait donc ce qu'elle devait voir.
- **Cadence** : le rang des images valait un instant à 30 images par seconde, sans vérifier le film.
- **Journal** : deux mots étaient cherchés n'importe où dans la ligne.
- **Fenêtres** : la composition arrondit le début et la durée au millième, le contrôle non.
- **Champs exigés** : `null` converti en texte devient « None », qui n'est pas vide.

### Cas de la relecture

« Référence » est le statut de la commande `witness_reference.py --from`, qui écrit ou refuse la première référence.

| Cas | Avant | Après |
|---|---|---|
| Traits bleus effacés à l'image 37 | PASS, référence écrite | FAIL, image 37, 1,233 s ; référence refusée |
| Traits bleus effacés sur toute la fenêtre | PASS, référence écrite | FAIL, images 15 à 53 ; référence refusée |
| Couche rose devenue rouge | PASS, référence écrite | FAIL, images 30 à 59 ; référence refusée |
| Film à 31 images par seconde | PASS de présence, référence refusée | UNVERIFIED, référence refusée |
| Journal `no artifact validated` | PASS, référence écrite | UNVERIFIED, référence écrite |
| Origine du repère à `null` | PASS, référence écrite | UNVERIFIED, référence écrite |
| Sain : fichier nommé `skipping overlay.mp4` dans le journal | Refusé | PASS |
| Sain : fin de sous-titre à 1,8001 s | FAIL | PASS |
| Sains : mire, variantes bleue et rose, CRF 28 | PASS | PASS |

### Autres attaques essayées

Mêmes mires, ancien code puis nouveau. Une référence écrite avec `UNVERIFIED` n'est pas une validation.

| Attaque | Avant | Après |
|---|---|---|
| Traits bleus perdus à la première ou à la dernière image | PASS | FAIL |
| Vert et bleu purs à la place de couleurs mêlées au fond | PASS | FAIL |
| Début à 0,5004 s, sous-titre perdu à l'image 15 | PASS | FAIL |
| Film à 60 images par seconde | PASS | UNVERIFIED |
| `element` ou `scene_id` à `null`, vide ou numérique ; instant à `true` | PASS | UNVERIFIED |
| Journal valide suivi d'une erreur ou d'un autre rendu | PASS | UNVERIFIED |
| Dernière ligne du journal coupée dans ses données | PASS | UNVERIFIED |
| Abandon de couche coupé dans ses données | Refusé | Refusé |
| Trait couvert de la couleur du fond, à moitié, ou sur un septième | FAIL | FAIL |
| Couche déplacée de 1 ou de 8 pixels | FAIL | FAIL |
| Perte d'une image, réencodage CRF 35 | FAIL | FAIL |
| Repère d'un autre sous-titre, film sain | FAIL | FAIL |
| Élément entièrement de la couleur du fond | UNVERIFIED | UNVERIFIED |
| Texte presque de la couleur de sa bande | PASS | PASS, limite écrite |
| Opacité de 95 % | PASS | PASS, limite écrite |
| Bord de bande de la couleur du fond, sur toute la hauteur | PASS | PASS, limite écrite |
| Sous-titre resté après sa fenêtre | PASS | PASS, limite écrite |
| Repère inversé | PASS | PASS, limite écrite |

### Essai sur trois films réels

Relevé local, avec les MP4 non versionnés. Repères jetables tirés du brouillon témoin ; film jugé : le MP4 livré. Cet essai montre si l'outil accepte un film sain ; il ne qualifie aucun film. L'ancien et le nouveau code donnent les mêmes verdicts : élargir la zone n'ajoute aucun refus ici.

- **Réservation de salle, bandeau opaque** : trois sous-titres sur trois acceptés, écart de 0 à 2. Un cache ajouté à l'image 74 est signalé, et elle seule.
- **Même film, cartouche arrondi** : titre et deux sous-titres sur trois acceptés. Le troisième est refusé aux images 45 et 46 : la capture bouge encore dans le rectangle. Ce fond n'était pas fixe ; il fallait le déclarer mobile.
- **Fenêtres modales** : titre et trois sous-titres sur sept acceptés. Les quatre autres ont un fond qui bouge.

Un premier essai prenait l'image « sans » à un autre instant de la capture. Le rectangle couvrait alors presque toute l'image et le film sain était refusé. Le README demande donc deux images qui ne diffèrent que par l'élément.

### Autres corrections

- **Sortie du moteur** : elle s'affiche de nouveau pendant le rendu, et reste gardée pour chercher l'abandon de couche. Le délai maximal est celui du garde, 1800 s par défaut.
- **Cadence contrôlée deux fois** : doublon supprimé. `witness_reference.py` décode le film une fois et transmet la durée d'une image au contrôle de présence. La recette, qui n'a pas ce relevé, le fait elle-même. Conséquence : un témoin refusé pour son contenu, sa durée ou sa cadence l'est avant la recherche des éléments, et le message ne cite plus les deux motifs à la fois.
- **Forme des messages** : vérifiée sur les deux journaux réels versionnés dans `ff10-targeted-resume`. Le message d'abandon vient de l'étude nº 124 ; la source du moteur n'était pas disponible pour chercher d'autres formes.

### Preuves de la reprise

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
python3 -B -m unittest test_presence
python3 -B -m unittest test_presence.SecondeRelecture.test_couche_d_une_autre_couleur
```

- **À `906904e`** : `Ran 46 tests`, `FAILED (failures=37)`, aucune erreur. Les échecs comptent les sous-cas ; ils viennent de treize tests, dont un existant resserré (`test_chaque_element_affiche_par_la_composition_est_attendu`).
- **À `97a7685`, le correctif** : `Ran 55 tests`, `OK`. Neuf tests ajoutés avec lui n'ont pas d'état rouge : délai du rendu, lecture du journal jusqu'au bout, télémétrie coupée, élément peu contrasté, témoin trop court, film déjà rendu.
- **Tests déjà verts à `906904e`** : `test_traits_de_la_couleur_du_fond_presents`, `test_seuil_de_perte`, `test_image_sans_element_verifiee_comme_l_autre`, `test_film_absent_ou_illisible_presence_non_verifiee` et `test_journaux_reels_du_moteur` Le premier est un témoin sain ; les autres tiennent des contrôles que rien ne défendait.
- **Contrôles retirés un à un** : 94 essais sur copies jetables, seuils, bornes et branche du film absent ou illisible compris. Douze ont d'abord survécu ; des tests ont été ajoutés et les 94 font maintenant échouer un test. Les principaux sont déclarés dans `mutants_outils.py`. Le contrôle par mutation complet n'a pas été lancé.
- **Suite complète à `97a7685`** : `Ran 626 tests in 477.153s`, aucun échec, une erreur, 16 sautés. L'erreur venait d'un mutant déclaré qui ne se compilait plus (`test_codex_findings`), pas d'un contrôle. Il est corrigé dans le commit de ce rapport, et ce module donne `Ran 28 tests`, `OK`. La suite complète n'a pas été relancée. Référence de départ : 600 tests, 16 sautés.
- **Recettes existantes** : le film 47 et les deux versions de la réservation ne donnent aucun `FAIL` ; la présence y reste `UNVERIFIED`.

### Ce qui reste non vérifié

- Le vrai moteur : aucun rendu HyperFrames n'a été lancé. Affichage en direct, délai et abandon sont prouvés avec un faux moteur.
- La présence sur un film réel avec des repères durables et indépendants.
- La lisibilité, VoiceOver, NVDA et l'approbation humaine.
