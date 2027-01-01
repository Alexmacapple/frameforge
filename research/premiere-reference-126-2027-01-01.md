# Première référence, couche abandonnée et présence des sous-titres

[Issue nº 126](https://github.com/Alexmacapple/frameforge/issues/126), partie B et complément nº 123, le 1er janvier 2027. Les parties A (synchronisation du son) et C (protection des sources) ne sont pas traitées ici.

Trois tours, chacun avec ses tests rouges puis son correctif. Les deux premiers ont été refusés par un vérificateur indépendant (voir « Relecture indépendante »).

| Tour | Départ | Tests rouges | Correctif |
|---|---|---|---|
| 1 | `b97335c` | `ecebd9b` | `3adecdc` |
| 2 | `6a1cfec` | `906904e` | `97a7685` |
| 3 | `372357b` | `efc58c6` | `4448191` |

Les images sont numérotées à partir de zéro, à 30 images par seconde.

## Résultat

- **Couche abandonnée** : si le journal du moteur contient les mots de son message d'abandon, le rendu est refusé avant dépôt, par le garde et par le témoin, même si le MP4 se décode et si le code de sortie est 0.
- **Journal** : absent, vide, sans fin de rendu reconnue, ou avec des données illisibles, il donne `UNVERIFIED`, que le rendu soit lancé par l'outil ou importé. Il ne vaut jamais « rien à signaler ». Le début manquant d'un journal importé n'est pas vu (voir les limites).
- **Présence** : un élément prévu et déclaré par un repère valable, absent, recouvert ou d'une autre couleur sur une seule image, empêche d'écrire la première référence et donne `FAIL` à la recette. Cela vaut si la perte change d'au moins 17 sur 255 une case du rectangle mesuré.
- **Piste jugée** : la présence n'est établie que pour un film qui a exactement une piste vidéo et une piste son. Sinon le témoin est refusé et la présence est `UNVERIFIED`.
- **Aucun film existant n'a de repère.** Le contrôle de présence y rend donc `UNVERIFIED`. Il ne protégera un film réel qu'une fois ses repères fabriqués.

## Contrôles déjà en place

| Cas | Contrôle existant | Décision |
|---|---|---|
| Nouveau rendu différent du témoin | `test_film_guard.py`, `test_reencoded_picture_refused` | REUSE_EXISTING |
| Film approuvé remplacé par un autre fichier | `test_film_guard.py`, `test_render_must_reproduce_the_approved_film` | REUSE_EXISTING |
| Sous-titre recouvert à un instant relevé par HyperFrames | `composition_check.py`, mesuré par l'étude nº 123 | REUSE_EXISTING, mais rien entre deux relevés ni après export |
| Fichier SRT ou VTT absent, vide ou décalé | `test_recette.py`, `test_each_missing_or_empty_output_fails`, `test_vtt_not_declared_fails`, `test_shifted_subtitle_fails` | REUSE_EXISTING |
| Piste ajoutée au MP4 | `film_guard.py`, une vidéo et un son ; `test_film_with_lying_subtitle_track_rejected` | REUSE_EXISTING, étendu au témoin et à la présence |
| Première référence incomplète, couche abandonnée, sous-titre perdu dans le MP4 | Aucun, faux succès reproduits | Contrôle ajouté |

## Méthode

**Règle de lecture.** Reconnaître une forme ne sert qu'à innocenter. Ce qui n'est pas reconnu pèse contre le succès : refus ou `UNVERIFIED`.

**Couche abandonnée.** HyperFrames 0.8.33 écrit `DOM layer decode/blit failed; skipping overlay`, puis livre le film avec le code 0. Le message vient d'un journal réel de l'étude nº 124. Les mots `layer decode/blit failed` et `skipping overlay` sont cherchés dans tout le journal, à tout niveau. La casse, les espaces, les couleurs du terminal, les caractères invisibles ou échappés et les coupures de ligne ne comptent pas. Le refus cite la ligne, avec la scène, l'image et l'instant quand elle les donne.

**Fin du rendu.** Le journal doit ne décrire qu'un rendu, sans erreur ni donnée illisible, et finir par le message `artifact validated` de la phase `pipeline`. Seules sont admises ensuite, une fois et dans l'ordre, les lignes des deux vrais journaux versionnés dans `ff10-targeted-resume` : la barre à 100 %, le chemin du MP4, puis son poids et sa durée.

**Rendu lancé par le témoin.** Le moteur écrit lui-même ses deux sorties dans un fichier temporaire. Ce fichier est jugé en entier dès que le moteur se termine, avec la même règle qu'un journal importé. L'affichage en direct relit ce fichier : il ne peut rien en retirer. Le délai maximal est celui du garde.

**Pistes.** La règle est celle de `film_guard.py`, extraite en une fonction que le témoin et la présence appellent aussi. L'autre lecteur, `comparer_rendus.une_piste_de_chaque`, n'a pas été retenu : il ne voit ni sous-titres ni données, et refuse un film sain dont le son diffère à gauche et à droite. La présence rend `UNVERIFIED` et non `FAIL`, car aucune perte n'est démontrée : on ignore seulement quelle piste sera jouée.

**Présence.** La fiche donne les éléments affichés et leur fenêtre. Le fichier `presence-reference.json` donne pour chacun une image attendue et la même sans l'élément, deux PNG opaques. Leurs différences situent l'élément. Tout le rectangle qui les entoure est comparé, en rouge, vert et bleu, sur toutes les images décodées de la fenêtre. Le format est décrit dans le README de `film-chain`.

Seuils et bornes écrits dans `test_presence.py` avant la correction :

- **Case perdue** : écart moyen de plus de 16 sur 255, dans une grille de 96 × 54. Valeurs reprises de `comparer_rendus.py`, essayées à 16 et à 17.
- **Fenêtre** : début inclus, fin exclue, aucune image de grâce. Début et durée sont arrondis par la fonction même de la composition (`build_from_fiche.number`).

## Mesures sur la mire

Mire de quatre secondes, 640 × 360, fond fixe, sans texte réel : des traits clairs sur une bande opaque. Les tests de `test_presence.py` vérifient les images citées.

| Scène et élément | Fenêtre prévue | Défaut injecté | Images signalées | Avant | Après |
|---|---|---|---|---|---|
| `scene-1`, `pont` | Images 30 à 59 | Couche absente à l'image 45 | Image 45, 1,500 s | PASS | BLOCKED |
| `scene-1`, `pont` | Images 30 à 59 | Couche absente partout | Images 30 à 59 | PASS | BLOCKED |
| `scene-1`, `caption1` | Images 15 à 53 | Absent à l'image 20 | Image 20, 0,667 s | PASS au témoin, aucun échec à la recette | BLOCKED, FAIL |
| `scene-2`, `caption2` | Images 75 à 113 | Absent quinze images | Images 85 à 99 | Aucun échec | FAIL |
| `caption1` et `caption2` | Idem | Première et dernière images | Images 15 et 113 | Aucun échec | FAIL |
| `scene-1`, `caption1` | Images 15 à 53 | Rectangle opaque, trois couleurs | Images 30 à 44 | Aucun échec | FAIL |
| `scene-1`, `caption1` | Images 15 à 53 | Un seul trait recouvert | Image 20 | Aucun échec | FAIL |
| `scene-2`, `caption2` | Images 75 à 113 | MP4 modifié après export | Image 100, 3,333 s | Aucun échec | FAIL |
| `scene-b` | Sans objet | Message d'abandon, code 0 | Image 45, 1,500 s | Déposé | Refusé |

La mire saine reste acceptée. Un fondu prévu n'est pas une disparition : ses images sont `UNVERIFIED`, ou mesurées si chacune a son repère.

## Essais sur de vrais films

Deux essais figuraient ici avec leurs nombres : les rendus de l'étude nº 123, et trois films du dépôt jugés avec des repères jetables. Ni ces films ni ces repères ne sont versionnés, et aucune commande ne refait les mesures. **Les nombres sont donc retirés.** Ce qui reste, constaté une fois et non rejouable :

- Les pertes injectées dans les rendus de l'étude nº 123 étaient signalées ; une opacité d'environ 50 % l'était aussi, comme « différente de ce qui est prévu ».
- Sur la réservation de salle et sur les fenêtres modales, les sous-titres posés sur un fond fixe étaient acceptés, et ceux dont le fond bouge refusés. Le vérificateur a fait le même constat avec ses propres repères.
- Le passage sur la version à cartouche arrondi est retiré : le vérificateur n'a pas retrouvé les mêmes images perdues.

## Ce que le contrôle ne prouve pas

**Ce qu'un `PASS` affirme** : sur chaque image de la fenêtre, le rectangle de chaque élément déclaré ressemble à l'image attendue, à 16 sur 255 près par case et par couleur, dans un film à une seule piste vidéo. **Ce qu'il n'affirme pas** : que le repère est juste, ni que le reste de l'image est intact, ni que le texte est lisible, synchronisé ou approuvé.

La liste qui suit est aussi dans le README de `film-chain`.

Limites où un film abîmé garde son `PASS` :

- **Détail trop petit ou trop pâle** : la perte change une case de 16 sur 255 ou moins. C'est le cas d'un détail de quelques pixels, d'un texte presque de la couleur de sa bande, ou d'une opacité de 95 %. Baisser le seuil refuserait des films réencodés sains. Pour un texte sur une bande, ajouter un second repère dont l'image « sans » garde la bande vide : si le texte ne s'en distingue pas, le résultat devient `UNVERIFIED`.
- **Bord de l'élément de la couleur du fond** : une partie qui dépasse du rectangle sans se distinguer du fond n'est pas mesurée. Rien, dans les deux images, ne dit qu'elle existe.
- **Repère faux** : paire inversée, tirée d'un film abîmé ou d'un autre film qui lui ressemble. L'origine est exigée, pas vérifiée. Quelques caractères vides qu'Unicode classe parmi les lettres, comme U+3164, passent pour un texte visible.
- **Hors du rectangle ou de la fenêtre** : un élément resté à l'écran trop longtemps, affiché trop tôt ou en double, et une couche que personne ne déclare, ne sont pas cherchés.
- **Zone réduite** : si les deux images du repère de la capture ne diffèrent que dans un coin, seul ce coin est mesuré. Lire la part de l'image dans le rapport.
- **Autre message du moteur** : seuls `skipping overlay` et `layer decode/blit failed` sont cherchés. Le moteur a d'autres messages d'omission (sous-composition ignorée, son retiré, fichier externe écarté) ; ils n'annoncent pas une couche abandonnée et ne sont pas contrôlés ici.
- **Message entrelacé** : si un autre message s'écrit au milieu de chacune de ces deux expressions, elles ne se reconnaissent plus.
- **Message écrit après la fin du moteur** : un processus que le moteur laisse derrière lui peut encore écrire. Le journal est jugé dès que le moteur se termine, sans attendre ce processus.
- **Journal importé incomplet au début, ou d'un autre rendu** : `--journal` ne prouve ni que le fichier commence au début du rendu, ni qu'il est celui du témoin. Seul le rendu lancé par `witness_reference.py` donne ces deux certitudes.

Limites où un film sain n'obtient pas `PASS` :

- **Fichier ou dossier nommé comme le message** : un journal qui cite `skipping overlay.mp4` est refusé, car ce nom ne se distingue pas à coup sûr du message. Renommer le fichier, puis rendre de nouveau.
- **Journal qui contient autre chose qu'un rendu** : `UNVERIFIED` si des données y sont illisibles, si deux rendus s'y suivent, ou si une ligne inconnue suit la validation. C'est le cas quand la réponse de `witness_reference.py` ou du garde est enregistrée dans le même fichier. Garder un journal par rendu, avec les seuls messages du moteur.
- **Film à plusieurs pistes** : sans exactement une piste vidéo et une piste son, le témoin est refusé et la présence est `UNVERIFIED`. La mesure lit la première piste, un lecteur peut en jouer une autre. L'inventaire des pistes relève de l'[issue nº 131](https://github.com/Alexmacapple/frameforge/issues/131).
- **Fond mobile ou sous-titre animé** : déclarer `fixed_background` à `false`. L'élément reste `UNVERIFIED` et se regarde à l'œil. Un fond déclaré fixe à tort donne un faux `FAIL`, même si seul l'intérieur d'un cadre bouge.
- **Film très compressé** : à CRF 45 et au-delà sur la mire d'essai, il est refusé comme altéré, même si rien n'y manque.
- **Cadence autre que 30 images par seconde** : `UNVERIFIED`, même si tout est présent.
- **Écran bloqué** : un terminal en pause ne change ni le jugement ni l'écriture de la référence, mais il peut retenir la fin de la commande.

Autres points :

- **Lisibilité, qualité perçue, synchronisation avec la voix** : UNVERIFIED.
- **Approbation humaine, VoiceOver, NVDA** : UNVERIFIED, aucun essai.
- **Code de sortie de `witness_reference.py`** : `UNVERIFIED` garde le code 0, qui signifie « référence écrite ». Lire le statut, pas seulement le code.
- **Garde** : il refuse les mots de l'abandon, mais n'exige pas la fin de rendu. Il compare ensuite le film à la référence du témoin.
- **Vrai moteur** : UNVERIFIED. Aucun rendu HyperFrames n'a été lancé. Affichage, délai et abandon sont prouvés avec un faux moteur qui copie un film et écrit le message réel.

## Relecture indépendante

Un vérificateur qui n'a pas écrit le code a jugé chaque tour sur une copie, puis cherché à le contourner.

### Premier tour : FAIL

Relecture du 1er janvier 2027, à `71dcfb9`. Cinq films abîmés passaient, deux entrées saines étaient refusées et quatre contrôles n'étaient tenus par aucun test. Causes :

- **Zone de mesure** : seules comptaient les valeurs où l'image avec l'élément diffère de l'image sans lui. Un trait de la couleur du fond, posé sur une bande sombre, n'était donc pas mesuré.
- **Cadence** : le rang des images valait un instant à 30 images par seconde, sans vérifier le film.
- **Fenêtres** : la composition arrondit le début et la durée au millième, le contrôle non.
- **Champs exigés** : `null` converti en texte devient « None », qui n'est pas vide.
- **Journal** : deux mots étaient cherchés sans lire la forme du message.

| Cas | Avant le tour 2 | Aujourd'hui |
|---|---|---|
| Traits bleus effacés à l'image 37 | PASS, référence écrite | FAIL, référence refusée |
| Traits bleus effacés sur toute la fenêtre | PASS, référence écrite | FAIL, référence refusée |
| Couche rose devenue rouge | PASS, référence écrite | FAIL, référence refusée |
| Film à 31 images par seconde | PASS de présence, référence refusée | UNVERIFIED, référence refusée |
| Journal `no artifact validated` | PASS, référence écrite | UNVERIFIED, référence écrite |
| Origine du repère à `null` | PASS, référence écrite | UNVERIFIED, référence écrite |
| Sain : fin de sous-titre à 1,8001 s | FAIL | PASS |
| Sains : mire, variantes bleue et rose, CRF 28 | PASS | PASS |
| Sain : fichier nommé `skipping overlay.mp4` dans le journal | Refusé | Accepté au tour 2, refusé de nouveau au tour 3 : limite écrite |

### Second tour : FAIL

Relecture du 1er janvier 2027, à `b547e18`. Les défauts du premier tour étaient corrigés. Trois familles de contournements restaient, parce que le journal était reconnu par sa forme et que tout écart à cette forme l'innocentait. « Référence » est ce que fait `witness_reference.py`.

| Cas du vérificateur | Avant | Après |
|---|---|---|
| Écran bloqué onze secondes pendant le rendu, abandon de couche | PASS, témoin déposé | BLOCKED, rien déposé |
| Abandon sur la dernière ligne, sans saut de ligne, sortie gardée ouverte | PASS, témoin déposé | BLOCKED, rien déposé |
| Rendu muet, ou dont le journal s'arrête au début | PASS | UNVERIFIED |
| Abandon coloré, accolé à un autre message, dans les données, ou au niveau DEBUG | PASS, référence écrite | BLOCKED |
| Fin de rendu suivie du début tronqué d'un autre rendu, même après un vrai journal | PASS | UNVERIFIED |
| Nouveau départ avec le même identifiant | PASS | UNVERIFIED |
| Validation d'une autre phase que `pipeline` | PASS | UNVERIFIED |
| Seconde piste vidéo sans sous-titres, affichée par défaut | PASS de présence, référence écrite | UNVERIFIED de présence, référence refusée |
| Repères entièrement transparents | PASS | UNVERIFIED |
| Origine réduite à un caractère invisible | PASS | UNVERIFIED |
| Sain : fichier `skipping overlay.mp4` cité dans un avertissement | PASS | BLOCKED, limite écrite |
| Sains : chemin ou dossier nommé `skipping overlay` | BLOCKED | BLOCKED, limite écrite |
| Sains : mires ordinaires, autres couleurs, 1920 × 1080, CRF 28 et 35, écart de 16 | PASS | PASS |

Cinq contrôles retirés survivaient aux tests et quatre ne faisaient échouer qu'une exécution. Chacun a maintenant une assertion qui échoue, ou n'existe plus : le traitement particulier du niveau DEBUG a disparu avec la nouvelle règle.

Trois garanties du rapport étaient trop générales. Elles sont bornées dans « Résultat » : l'affichage en direct ne prouvait pas la conservation du journal ; la présence ne valait que pour la piste jugée ; un journal incomplet pouvait garder `PASS`.

### Attaques de l'auteur, tour 3

Chaque ligne est un cas de `test_presence.py`, sauf la dernière, essayée à la main avec un tube jamais lu. « Avant » est le résultat de l'ancien code ; pour l'abandon de couche, le message y est suivi d'une fin de rendu valable.

| Attaque | Avant | Après |
|---|---|---|
| Mots séparés par une espace insécable, plusieurs espaces ou `\u0020` | PASS | BLOCKED |
| Mots en majuscules, coupés par un saut de ligne, ou par un caractère invisible | PASS | BLOCKED |
| Couleur au milieu de chaque mot, ou mots cachés dans un titre de fenêtre | PASS | BLOCKED |
| Journal plein d'octets nuls (UTF-16) | PASS | BLOCKED |
| Message dans des données citées par d'autres données | PASS | BLOCKED |
| Message coupé avant « skipping » | PASS | BLOCKED |
| Message accolé à une barre de progression | BLOCKED | BLOCKED |
| Message écrit sur la sortie standard, au témoin et au garde | PASS, déposé | BLOCKED |
| Numéro d'image de quatre cents chiffres | Panne de l'outil | BLOCKED |
| Journal vide | UNVERIFIED | UNVERIFIED |
| Deux rendus validés, ou validation d'un autre identifiant ou sans identifiant | PASS | UNVERIFIED |
| Fragment après une ligne vide, octets nuls après la fin | PASS | UNVERIFIED |
| Données illisibles ou erreur avant la fin | PASS | UNVERIFIED |
| Données imbriquées cent mille fois | Panne de l'outil | UNVERIFIED |
| Pied de journal en double ou dans le désordre | PASS | UNVERIFIED |
| Deux pistes son, sous-titres, image attachée ou code temporel ajoutés | PASS de présence | UNVERIFIED de présence, référence refusée |
| Vidéo sans son | PASS de présence, référence refusée | UNVERIFIED de présence, référence refusée |
| Repère opaque sauf un point, à 254 sur 255 | PASS | UNVERIFIED |
| Sains : retours chariot, fins de ligne Windows, journal de plusieurs mégaoctets, rendu de plus d'une minute | PASS | PASS |
| Moteur arrêté par le délai, moteur en échec après un journal complet | Refusé | Refusé |
| Écran jamais lu | Référence écrite seulement une fois l'écran relu | Référence écrite sans attendre l'écran ; fin de la commande retenue, limite écrite |

### Tests dont le résultat attendu a changé

- **`SecondeRelecture.test_journal_sain_qui_cite_un_fichier_au_nom_trompeur`** : attendait `PASS`, attend `BLOCKED`. Un nom de fichier ne se distingue pas à coup sûr du message ; un refus de trop se corrige en renommant, un abandon accepté ne se voit plus.

Les autres tests du second tour gardent leur résultat attendu. Trois ont suivi le code : `test_rendu_fini_rien_a_attendre_telemetrie_coupee`, `test_sortie_gardee_ouverte_apres_le_moteur` et `test_composition_acceptee_le_temoin_est_rendu`.

## Preuves et rejeu

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
python3 -B -m unittest test_presence
python3 -B -m unittest test_codex_findings.MutantTests
python3 -B mutation_check.py --list | wc -l
python3 -B -m unittest
```

Un seul test se rejoue par son nom, par exemple :

```bash
python3 -B -m unittest test_presence.JournalDuMoteur.test_mots_du_moteur_refuses_ou_qu_ils_soient
```

Tests propres à chaque tour, par `python3 -B -m unittest test_presence` à la révision citée. Les échecs comptent les sous-cas.

| Révision | Résultat |
|---|---|
| `ecebd9b`, rouge 1 | `Ran 16 tests`, `FAILED (failures=15)` |
| `906904e`, rouge 2 | `Ran 46 tests`, `FAILED (failures=37)` |
| `97a7685`, vert 2 | `Ran 55 tests`, `OK` |
| `efc58c6`, rouge 3 | `Ran 71 tests`, `FAILED (failures=76)` |
| `4448191`, vert 3 | `Ran 71 tests`, `OK` |

Nouveaux tests du tour 3. Tous passent à `4448191`.

| Classe et test | À `efc58c6` |
|---|---|
| `JournalDuMoteur.test_mots_du_moteur_refuses_ou_qu_ils_soient` | Échec |
| `JournalDuMoteur.test_scene_et_image_gardees_dans_le_refus` | Échec |
| `JournalDuMoteur.test_journal_dont_la_fin_n_est_pas_reconnue` | Échec |
| `JournalDuMoteur.test_commande_entiere_avec_ces_journaux` | Échec |
| `JournalDuMoteur.test_journal_sain_reconnu` | Passe, témoin sain |
| `RenduLance.test_rendu_muet_ou_inacheve_non_verifie` | Échec |
| `RenduLance.test_ecran_bloque_le_journal_est_juge_en_entier` | Échec |
| `RenduLance.test_derniere_ligne_sans_saut_et_sortie_gardee_ouverte` | Échec |
| `RenduLance.test_message_sur_la_sortie_standard` | Échec |
| `RenduLance.test_rendu_sain_accepte_et_affiche` | Passe, témoin sain |
| `AbandonDeCouche.test_abandon_ecrit_sur_la_sortie_standard` | Échec |
| `Pistes.test_film_sans_une_seule_piste_de_chaque_refuse` | Échec |
| `Reperes.test_repere_transparent_inutilisable` | Échec |
| `Reperes.test_texte_sans_caractere_visible_non_declare` | Échec |
| `Reperes.test_seuils_a_leur_valeur_exacte` | Passe, contrôle sans test jusque-là |
| `Reperes.test_film_decode_une_seule_fois_pour_sa_cadence` | Passe, contrôle sans test jusque-là |

Le commit vert ajoute dix cas de journal à trois de ces tests. Ils n'ont pas d'état rouge committé.

**Contrôles retirés un à un.** Chaque contrôle ajouté ou modifié au tour 3, bornes comprises, a été retiré seul ; une assertion échoue à chaque fois. Le script de ces essais n'est pas versionné : leur nombre n'est donc pas annoncé. Les retraits principaux sont déclarés dans `mutants_outils.py`, où `test_codex_findings.MutantTests` vérifie que chacun s'applique et se compile. Le contrôle par mutation complet n'a pas été lancé. Les nombres de retraits annoncés par les versions précédentes de ce rapport sont retirés pour la même raison.

**Films existants.** Aucun `FAIL`, présence `UNVERIFIED`, avant comme après. Ces MP4 ne sont pas versionnés : la commande demande la machine qui les garde.

```bash
R="$(mktemp -d)"
for film in ff47-film-fenetres-modales ff04-room-booking-film ff04-room-booking-film-v2; do
  python3 -B recette.py "../$film" --rapport "$R/$film.json"
done
```

**Suite complète à `4448191`.** `Ran 708 tests`, `OK (skipped=16)`. Aucun échec, aucune erreur. La référence, à `bf8079f`, était de 692 tests, dont 16 sautés. Les 16 tests de plus sont ceux du tableau ci-dessus. Parmi les sautés, 13 demandent Playwright.

### Ce qui reste non vérifié

- Le vrai moteur, et les autres formes de journal qu'il peut produire. Les trois contrôles de `test_composition_check.RealComposition` sont sautés : HyperFrames 0.8.33 n'est plus dans le cache npm de la machine.
- La présence sur un film réel avec des repères durables et indépendants.
- La lisibilité, VoiceOver, NVDA et l'approbation humaine.
