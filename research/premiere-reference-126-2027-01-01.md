# Première référence, couche abandonnée et présence des sous-titres

[Issue nº 126](https://github.com/Alexmacapple/frameforge/issues/126), partie B et complément nº 123, le 1er janvier 2027. Les parties A (synchronisation du son) et C (protection des sources) ne sont pas traitées ici.

Révisions : départ `b97335c`, tests rouges `ecebd9b`, correctif `3adecdc`. Les images sont numérotées à partir de zéro, à 30 images par seconde.

## Résultat

- Un rendu dont le moteur signale une couche abandonnée est refusé avant dépôt, par le garde et par le témoin, même si le MP4 se décode et si le code de sortie est 0.
- Un élément prévu et déclaré par un repère, absent ou recouvert sur une seule image, empêche d'écrire la première référence et donne `FAIL` à la recette.
- Sans preuve, le statut est `UNVERIFIED`. Un import `--from` sans journal ni repère n'annonce plus `PASS`.
- **Aucun film existant n'a de repère.** Le contrôle de présence y rend donc `UNVERIFIED`. Il ne protégera un film réel qu'une fois ses repères fabriqués, ce qui n'a pas été essayé.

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

**Couche abandonnée.** HyperFrames 0.8.33 écrit `skipping overlay` sur sa sortie d'erreur. Le message vient d'un journal réel de l'étude nº 124. Le refus garde le message, la scène, l'image et l'instant. Une seconde forme du message ne donne pas l'image : le refus dit alors « image inconnue ».

**Présence.** La fiche donne les éléments affichés et leur fenêtre. Le fichier `presence-reference.json` donne pour chacun une image attendue et la même sans l'élément. Seules les cases où elles diffèrent sont comparées, sur toutes les images décodées de la fenêtre. Le format est décrit dans le README de `film-chain`.

Seuils et bornes écrits dans `test_presence.py` avant la correction :

- **Case perdue** : écart moyen de plus de 16 sur 255, dans une grille de 96 × 54. Valeurs reprises de `comparer_rendus.py`.
- **Fenêtre** : début inclus, fin exclue, aucune image de grâce. Sur le MP4 approuvé du film 47, les bornes calculées tombent exactement sur les images mesurées pour le titre et les sept sous-titres.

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

- **Présence** : mesurée sur fond fixe. Avec un fond mobile ou un sous-titre animé, déclarer `fixed_background` à `false` : l'élément reste `UNVERIFIED` et se regarde à l'œil. Un fond déclaré fixe à tort donne un faux `FAIL`.
- **Visibilité effective** : seulement la ressemblance au repère. Un détail plus petit qu'une case, comme une lettre remplacée par une voisine, peut passer.
- **Lisibilité, qualité perçue, synchronisation avec la voix** : UNVERIFIED.
- **Approbation humaine, VoiceOver, NVDA** : UNVERIFIED, aucun essai.
- **Indépendance du repère** : l'outil exige une origine écrite, sans pouvoir la vérifier. Un repère tiré d'un film abîmé validerait son défaut.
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

- **À `ecebd9b`** : `Ran 16 tests`, `FAILED (failures=15)`, aucune erreur. Les 15 échecs comprennent trois sous-cas de couleur d'un même test. Les trois témoins sains passent.
- **Mêmes 16 tests avec le correctif** : `OK`. Treize tests ont été ajoutés ensuite dans le commit vert ; ils couvrent le périmètre et l'option `--journal`, et n'ont pas d'état rouge.
- **Suite complète à `3adecdc`** : `Ran 563 tests in 322.844s`, `OK (skipped=16)`. Aucun échec, aucune erreur. La référence était de 534 tests, dont 13 sautés.
- **Trois tests sautés de plus** : `test_composition_check.RealComposition`. HyperFrames 0.8.33 n'est plus dans le cache npm de la machine. Ces trois contrôles réels n'ont donc pas été rejoués ; `composition_check.py` n'est pas modifié. Les 13 autres demandent Playwright.
- **Contrôles retirés un à un** : 24 sur 24 font échouer un test. Essai fait sur des copies jetables des deux dossiers d'outils, avec les mutants déclarés dans `mutants_outils.py`. Le contrôle par mutation complet n'a pas été lancé.
- **Films approuvés** : la recette du film 47 et celle de la réservation ne donnent aucun `FAIL`. Le nouveau point y est `UNVERIFIED`.

Un test existant a changé : `test_content_check.ExitCode` suit le code 2 que `content_check.py` rend désormais quand une présence n'est pas vérifiée.
