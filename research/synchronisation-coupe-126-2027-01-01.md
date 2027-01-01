# Synchronisation du son après une coupe et protection des sources

[Issue nº 126](https://github.com/Alexmacapple/frameforge/issues/126), parties A et C, et complément de veille du 1er janvier 2027. La partie B est dans [son propre rapport](premiere-reference-126-2027-01-01.md).

Révisions : départ `c8eca68`, tests rouges `b67abe1`, correctif `99b45d5`. Essais avec FFmpeg 9.0.2 et Python 3.12.14, sans HyperFrames.

## Résultat

- **Partie A : corrigé.** Un film dont le son avance de 0,31 s après une coupe passait la recette, et le comparateur dès que la scène était annoncée changée. Il donne maintenant `FAIL`, avec prévu, mesuré, écart et tolérance.
- **Complément de veille : en partie déjà couvert.** Retirer un sous-titre sans couper le film était déjà refusé. Une voix retirée encore présente et deux scènes interverties ne l'étaient pas ; elles le sont.
- **Partie C : REUSE_EXISTING.** Aucun code ajouté.
- **Aucun film existant ne déclare sa tolérance ni ses repères.** Le contrôle y rend donc `UNVERIFIED`. Il ne protégera un film réel qu'une fois cette déclaration écrite.

## Pourquoi le défaut passait

- La recette vérifie que chaque voix reste dans son créneau. Or les clips réels relevés commencent par 0,23 à 0,38 s de silence : une avance de 0,31 s tient dans cette marge.
- Le comparateur tolère toute différence dans une scène annoncée changée, et ne voit rien si les deux films ont le même défaut.

## Méthode

**Voix.** La fiche donne la place prévue, les clips de voix donnent le son attendu. Aucun des deux ne vient du film jugé. Chaque demi-seconde audible d'un clip est cherchée dans le son décodé du MP4, placé selon ses horodatages : trous entre paquets et départ tardif d'une piste compris. Un son trop peu ressemblant, ou aussi ressemblant ailleurs, ne date rien.

**Images.** Le montage déclare les instants où l'image doit changer. Ils sont comparés aux changements mesurés dans le MP4. L'instant zéro est celui de la première image.

**Repères exigés.** Au moins une voix et une image mesurées de chaque côté d'une coupe déclarée, et dans chaque scène de la fiche.

**Tolérance.**

- Sur ces mires : 34 ms, soit une image à 30 images par seconde, écrite dans le test avant l'essai. L'image ne peut pas montrer un décalage plus petit.
- Sur un film réel : celle que déclare `synchronisation-reference.json`, avec son origine. L'outil n'en suppose aucune. Il refuse au-delà de 0,1 s, valeur à laquelle la recette refuse déjà un son hors de son créneau.

**Seuil de ressemblance : 0,9.** Relevé en lecture seule sur les 45 films du dépôt dont le MP4 et les clips sont sur la machine. Pour 44 d'entre eux, chaque demi-seconde est à 0,0 ms de sa place, avec une ressemblance de 0,996 à 1. Le quarante-cinquième, déjà révoqué, s'écarte de 50 ms au plus, avec une ressemblance descendant à 0,79. Ce relevé a servi à choisir le seuil ; il n'est pas versionné.

## Mesures sur les mires

Mires de quatre secondes, coupe à 2,000 s. La colonne « Avant » donne le résultat à `b67abe1`, la colonne « Après » à `99b45d5`. « Accepté » veut dire qu'aucun contrôle n'était en échec.

| Cas | Repère | Prévu | Mesuré | Écart | Avant | Après |
|---|---|---|---|---|---|---|
| WAV sain | Voix, `scene-2` | 2,500 s | 2,500 s | 0 ms | Accepté | PASS |
| WebM continu | Voix, `scene-2` | 2,500 s | 2,500 s | 0 ms | Accepté | PASS |
| WebM à lacune, mal recollé | Voix, `scene-2` | 3,200 s | 2,886 s | 314 ms d'avance | Accepté | FAIL |
| WebM à lacune, bien recalé | Voix, `scene-2` | 2,500 s | 2,501 s | 1 ms de retard | Accepté | PASS |
| Avance volontaire | Voix, `scene-2` | 2,500 s | 2,300 s | 200 ms d'avance | Accepté | FAIL |
| Retard après la coupe seule | Voix, `scene-2` | 2,500 s | 2,700 s | 200 ms de retard | Accepté | FAIL |
| Retard juste au-delà | Voix, `scene-2` | 2,500 s | 2,550 s | 50 ms de retard | Accepté | FAIL |
| Image en retard | Image, `scene-2` | 3,000 s | 3,200 s | 200 ms de retard | Accepté | FAIL |
| Voix en avance et image en retard | Les deux | Ensemble | Séparées | 58 ms | Accepté | FAIL |
| Trou d'horodatage après la coupe | Voix, `scene-2` | 2,500 s | 2,700 s | 200 ms de retard | Accepté | FAIL |
| Quatre trous de 20 ms | Voix, `scene-2` | Selon la fiche | Décalé | 80 ms de retard | Accepté | FAIL |

L'étude nº 124 mesurait de 313 à 320 ms d'avance avec HyperFrames. Ici, FFmpeg seul refait le même défaut : la différence vient de la façon de recoller.

**Piste son qui commence après l'image.** Deux cas distincts :

- Son réellement en retard : `FAIL` avant pour un mauvais motif, `FAIL` après avec l'écart mesuré.
- Son bien placé, début muet non codé : la recette refusait à tort ce film sain (`son_hors_creneau entre 0.00 et 0.50 s`). C'est corrigé : ce départ compte comme un silence.

**Comparateur.**

- Scène annoncée changée et désynchronisée : `PASS` avant, `FAIL` après.
- Deux films égaux mais désynchronisés, avec déclaration : `PASS` avant, `FAIL` après.
- Scène annoncée changée, sans déclaration : `PASS` avant, `UNVERIFIED` et code 2 après.

## Retrait d'un sous-titre et vraie coupe

Trois segments reconnaissables ; celui du milieu est retiré.

| Opération | Résultat | Décision |
|---|---|---|
| Vraie coupe, repères recalés | PASS, voix retirée absente | Témoin sain |
| Sous-titre retiré des fichiers SRT et VTT, voix et image gardées | FAIL du contrôle `fiche` | REUSE_EXISTING, `test_retrait_du_seul_repere_de_sous_titre`, déjà vert au commit rouge |
| Scène retirée de la fiche, pas du film | FAIL du contrôle `duree`, 180 images au lieu de 120 | REUSE_EXISTING, `test_scene_retiree_de_la_fiche_mais_pas_du_film`, déjà vert au commit rouge |
| Segment retiré gardé à la place du suivant, durée conforme | Accepté avant, FAIL après | Contrôle ajouté |
| Voix de deux scènes interverties | Accepté avant, FAIL après | Contrôle ajouté |

Le contrat est donc net : la fiche impose un sous-titre par phrase. Aucune opération « retirer le texte seul » n'est prévue. Une image de segment retiré restée dans le film relève du contrôle de présence de la partie B.

**`ffmpeg-skill` 5.7.0 : EXTRACT_ONLY.** Seule l'idée est reprise : distinguer les deux opérations. Le dépôt ne contient ni son code ni ses notes de version. Le correctif annoncé, sa révision et sa licence restent UNVERIFIED. Rien n'a été installé ni téléchargé.

## Essai sur deux films réels

Copies jetables, déclaration écrite pour l'essai avec 34 ms de tolérance, puis son avancé de 0,32 s à partir du milieu du film.

- **Film 47.** Film intact : voix à 0 ms de leur place, aucun défaut, mais `UNVERIFIED`, car le début de sous-titre de la première scène n'est pas un repère d'image exploitable. Film avancé : `FAIL`, quatre scènes en avance de 320 ms. Le contrôle `voix` ne voyait rien.
- **Réservation de salle.** Film intact : aucun défaut, `UNVERIFIED`, car l'image bouge déjà au début de chaque sous-titre. Film avancé : `FAIL`, deux scènes en avance de 320 ms.

Cet essai a révélé un faux `FAIL` sur le film de réservation intact. Il est corrigé : un mouvement déjà commencé donne `UNVERIFIED`. Aucun film réel n'a donc encore obtenu `PASS` sur ce point.

La recette des films approuvés 47, réservation et clavier, lancée sans déclaration, ne donne aucun `FAIL`.

## Partie C, protection des sources

Inventaire des écritures de `film-chain` et du garde, face aux familles citées par l'issue :

| Famille | Chemin dans FrameForge | Preuve du refus d'écraser |
|---|---|---|
| Rendu | `guarded_hyperframes_v2.py` | `test_existing_film_is_never_replaced` |
| Témoin | `witness_reference.py` | `test_composition_check.py`, refus « témoin existant, non écrasé » |
| Retouche | `retouche_locale.py` | `test_remplace_exactement_trois_images_et_conserve_la_piste_audio` |
| Capture | `capture_lib.cjs` | `test_second_capture_is_refused_and_the_first_is_kept`, `test_raw_take_never_goes_through_a_link` |
| Transcription | `controler_narration.py` | Lecture seule : refus d'un rapport existant à la ligne 235, sans collision rejouée |
| Génération de voix | Les trois synthèses | `test_existing_clip_is_never_overwritten` et `test_existing_clip_is_preserved_when_it_appears_during_publication` |
| Mesures | `measure_audio.py`, `recette.py`, `comparer_rendus.py` | Aucun fichier écrit ; `test_existing_report_is_kept` ; `test_exit_code_follows_the_verdict` |
| Planche d'images | `contact_sheet.py` | `test_une_planche_existante_n_est_pas_ecrasee` |
| Détourage | Aucun code trouvé | NOT_APPLICABLE |
| Téléchargement | Aucun dans `film-chain`, seul un appel au moteur d'écoute local | NOT_APPLICABLE |

**Collisions rejouées.** Le script de l'étude nº 124 pour le garde et une commande par cas pour la retouche locale : destination neuve acceptée ; source visée directement, par lien symbolique et par lien physique refusée. Les empreintes des sources sont inchangées.

`ff59-insert-anime/render_insert.py`, script propre à un film, refuse aussi une sortie existante : vu à la lecture, sans test.

## Ce que le contrôle ne prouve pas

- **Coupe oubliée au milieu d'une scène** : le son y est mesuré partout, l'image seulement aux instants déclarés.
- **Origine des repères** : un texte est exigé, sa vérité n'est pas contrôlée. Un repère relevé sur un film abîmé validerait son défaut.
- **Clip de voix lui-même décalé ou remplacé** : il sert de référence. Son empreinte est contrôlée par la fiche, pas ici.
- **Décalage bref, rattrapé en moins d'une demi-seconde** : peut passer.
- **Seconde piste audio** : non mesurée, voir l'issue nº 131.
- **Musique forte sous la voix** : peut rendre `UNVERIFIED`. Aucun film du dépôt n'a servi à l'essayer.
- **Première référence** : `witness_reference.py` ne lance pas ce contrôle ; la recette le fait sur le film livré.
- **HyperFrames** : aucun rendu réel. Le défaut est celui de l'étude nº 124, refait par FFmpeg.
- **Perception du décalage, écoute, VoiceOver, NVDA** : UNVERIFIED, aucun essai humain.

## Preuves et rejeu

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
python3 -B -m unittest test_synchronisation
python3 -B -m unittest
```

- **À `b67abe1`** : `Ran 26 tests`, `FAILED (failures=23)`, aucune erreur. Treize tests échouent sur un défaut accepté et quatre sur une preuve absente passée sous silence. Quatre témoins sains échouent seulement parce que le contrôle n'existe pas encore. Les deux derniers portent sur la piste son tardive, refusée pour un mauvais motif.
- **À `99b45d5`** : les 26 mêmes tests passent. Onze autres, écrits avec le correctif, couvrent son périmètre et n'ont pas d'état rouge commité.
- **Suite complète à `99b45d5`** : `Ran 600 tests in 810.014s`, `OK (skipped=16)`, aucun échec, aucune erreur. La référence à `c8eca68` était de 563 tests, dont 16 sautés. La durée n'est pas comparable : d'autres essais tournaient en même temps.
- **Contrôles retirés un à un** : chacun des contrôles ajoutés fait échouer au moins un test une fois retiré. Essai fait sur des copies jetables des dossiers d'outils. `mutation_check.py` n'a pas été lancé.

Deux tests existants ont changé, dans `test_comparer_rendus.py` : un changement annoncé sans déclaration y est attendu `UNVERIFIED`, plus `PASS`.
