# Signaler un style de sous-titres perdu

[Issue nº 132](https://github.com/Alexmacapple/frameforge/issues/132) · essais du 1er et du 2 janvier 2027, repris le 2 janvier · Mac Studio, Python 3.12.14, FFmpeg 9.0.2

**Résultat.** Quand une scène est annoncée changée, le comparateur de rendus compare maintenant le reste des fichiers de sous-titres tel qu'il est écrit. Un sous-titre d'une autre scène écrit autrement, ou un bloc de style en moins, donne `FAIL`. Un style écrit autrement donne `UNVERIFIED` : une personne doit relire. Avant, la plupart de ces pertes donnaient `PASS`. Des cas rares gardent un `PASS` : ils sont dans les limites.

**Ce que cela ne dit pas.** L'outil compare des fichiers. Il ne montre pas ce qu'un lecteur vidéo affiche, et ne juge pas si les sous-titres sont lisibles. Le but est de conserver une présentation existante, sans plus : aucune conformité n'est déclarée.

## Le défaut de l'issue

Un fichier WebVTT porte un style jaune et un sous-titre placé à 20 % de la hauteur. La scène `s2` est annoncée changée. Trois films d'arrivée sont comparés au même film de départ :

- `sans-style` : le bloc `STYLE` a disparu ;
- `deplace` : le premier sous-titre est passé de 20 % à 80 % ;
- `sain` : seule l'image de `s2` a changé.

Ces commandes se lancent depuis le dépôt.

```bash
set -eu
chaine="$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
cd "$(mktemp -d)"
mkdir avant sans-style deplace sain
ffmpeg -v error -f lavfi -i color=black:s=96x54:r=30:d=1 \
  -f lavfi -i sine=440:r=48000:d=1 -c:v libx264 -pix_fmt yuv420p -c:a aac avant/film.mp4
ffmpeg -v error -i avant/film.mp4 \
  -vf "drawbox=w=20:h=20:color=white:t=fill:enable='gte(t,0.5)'" \
  -c:v libx264 -pix_fmt yuv420p -c:a copy sain/film.mp4
cp sain/film.mp4 sans-style/
cp sain/film.mp4 deplace/
style='STYLE\n::cue { color: yellow; }\n\n'
un='00:00:00.000 --> 00:00:00.400'
deux='00:00:00.500 --> 00:00:00.900\nDeux.\n'
printf "WEBVTT\n\n$style$un line:20%%\nUn.\n\n$deux" > avant/film.vtt
printf "WEBVTT\n\n$un line:20%%\nUn.\n\n$deux" > sans-style/film.vtt
printf "WEBVTT\n\n$style$un line:80%%\nUn.\n\n$deux" > deplace/film.vtt
printf "WEBVTT\n\n$style$un line:20%%\nUn.\n\n$deux" > sain/film.vtt
for film in avant sans-style deplace sain
do
  printf 'Un.\nDeux.\n' > "$film/film.txt"
  cat > "$film/provenance-manifest.json" <<'JSON'
{"film": {"output_ref": "film.mp4", "transcript_ref": "film.txt", "caption_refs": ["film.vtt"]},
 "scenes": [{"scene_id": "s1", "narration": {"start_s": 0, "text": "Un."},
             "caption": {"start_s": 0, "end_s": 0.4}},
            {"scene_id": "s2", "narration": {"start_s": 0.5, "text": "Deux."},
             "caption": {"start_s": 0.5, "end_s": 0.9}}]}
JSON
done
for film in sans-style deplace sain
do
  python3 -B "${OUTIL:-$chaine/comparer_rendus.py}" avant "$film" \
    --rapport "$film.json" --changee s2 > /dev/null && code=0 || code=$?
  echo "avant, puis $film : code $code"
  grep -E '"statut"|attendu' "$film.json"
done
```

| Film d'arrivée | Attendu | Lu | Révision `c79e576` | Révision `78e3d88` |
|---|---|---|---|---|
| `sans-style` | un bloc `STYLE` | aucun | PASS, code 0 | FAIL, code 1 |
| `deplace` | `line` à 20 % | 80 % | PASS, code 0 | FAIL, code 1 |
| `sain` | fichier identique | fichier identique | PASS, code 0 | PASS, code 0 |

À la révision `78e3d88`, le premier message est :

- `film.vtt, STYLE avant tout sous-titre : attendu 'STYLE\n::cue { color: yellow; }', lu rien`

Le second cite les deux lignes de minutage, `line:20%` puis `line:80%`, pour le « sous-titre à 0.000 s ».

Pour rejouer la version de départ, extraire de `c79e576`, avec `git archive`, les deux dossiers voisins `film-chain` et `ff10-hyperframes-guarded-integration` : le premier a besoin du second. Donner ensuite le chemin de son `comparer_rendus.py` dans la variable `OUTIL`, et celui de son dossier `film-chain` dans `PYTHONPATH`.

**Cause.** `cues`, dans `check_manifest.py`, saute tout bloc sans minutage : le style n'était jamais lu. Elle rend aussi les temps -1 et -1 pour tout minutage suivi d'un réglage. Deux sous-titres positionnés avaient donc toujours les mêmes temps, même avec des places ou des fins différentes.

## Ce qui est comparé maintenant

**Le format d'abord.** L'outil ne lit que deux formats :

- WebVTT, si le fichier commence par `WEBVTT` seul, ou suivi d'une espace, d'une tabulation ou d'une fin de ligne ;
- SRT, si son nom finit par `.srt`.

Si l'un des deux films porte un autre fichier, ou si le format n'est pas le même dans les deux, rien n'est mis à part : le fichier est comparé en entier et tout changement donne `UNVERIFIED`. C'est le cas d'un ASS, d'un TTML ou d'un `.vtt` sans cet en-tête.

Dans ces deux formats, les sous-titres de la scène annoncée sont mis à part. Le reste est comparé tel qu'il est écrit, bloc par bloc.

| Ce qui change | Résultat |
|---|---|
| Un sous-titre d'une autre scène : texte, balise, temps, réglage, identifiant, espaces, rang parmi les sous-titres comparés, numéro de SRT ajouté ou retiré | FAIL |
| Un bloc `STYLE` de moins, ou un bloc `REGION` de moins | FAIL |
| Un bloc `STYLE` ou `REGION` ajouté, déplacé ou écrit autrement | UNVERIFIED |
| Tout autre contenu : en-tête, bloc inconnu, minutage illisible, minutage sans les heures dans un SRT, sous-titres collés | UNVERIFIED |
| Un fichier d'un autre format, même dans la scène annoncée | UNVERIFIED |
| Un créneau de sous-titre qui, dans l'une des fiches, sort de sa scène | UNVERIFIED |
| Fins de ligne, marque d'ordre des octets, lignes vides en plus entre deux blocs ou à la fin, notes d'un fichier WebVTT, valeur d'un numéro de SRT | aucune différence |

**Pourquoi deux gravités.** L'outil n'interprète ni les styles ni les régions. Il ne sait donc pas si deux écritures se valent, ni quels sous-titres un style touche. Un bloc en moins est une perte, quel que soit son effet. Un bloc écrit autrement peut être sans effet, ou tout changer : l'outil le montre et demande de relire.

**Quel sous-titre est mis à part.** Celui qui tient dans le créneau que la fiche donne au sous-titre de la scène, à 2 ms près, sans être tout entier dans cette marge ni finir avant de commencer. Cette tolérance existait déjà à la révision `c79e576`. Un bloc n'est tenu pour un sous-titre que s'il contient une seule flèche `-->`, dans un minutage lisible, sous une ligne d'identifiant au plus. Sinon, rien ne dit où il finit : il reste comparé.

**Le créneau doit rester dans sa scène.** Une scène va du début de sa phrase au début de la suivante. Si une fiche donne au sous-titre un créneau plus large, un sous-titre de la scène voisine pourrait être mis à part : le résultat est `UNVERIFIED`. Aucune des 87 fiches du dépôt n'est dans ce cas.

**Un SRT n'a que des minutages complets.** FFmpeg ne reconnaît pas un minutage sans les heures : il l'affiche, avec son texte, à la suite de la réplique d'avant. Ce bloc reste donc à relire :

```bash
cd "$(mktemp -d)"
printf '1\n00:00:00,500 --> 00:00:01,700\nUn.\n\n2\n00:02,500 --> 00:03,700\nDeux.\n' > court.srt
ffmpeg -v error -i court.srt court.vtt
cat court.vtt
```

**Une note n'est neutre que dans un fichier WebVTT.** Dans un SRT, FFmpeg l'affiche avec le sous-titre précédent :

```bash
cd "$(mktemp -d)"
printf '1\n00:00:00,500 --> 00:00:01,700\nUn.\n\nNOTE Vu.\n\n2\n00:00:02,500 --> 00:00:03,700\nDeux.\n' > note.srt
ffmpeg -v error -i note.srt note.vtt
cat note.vtt
```

**Un numéro de SRT est un compteur.** C'est la ligne faite seulement de chiffres, juste avant le minutage. Couper, réunir ou retirer un sous-titre annoncé décale tous les numéros suivants, sans rien changer à l'affichage : leur valeur ne compte pas. Leur présence compte, car sans elle FFmpeg peut perdre une réplique. Ici, le numéro 2 manque et la réplique « 2027 » disparaît :

```bash
cd "$(mktemp -d)"
printf '1\n00:00:00,500 --> 00:00:01,700\n2027\n\n00:00:02,500 --> 00:00:03,700\nDeux.\n' > numero.srt
ffmpeg -v error -i numero.srt numero.vtt
cat numero.vtt
```

Un identifiant de WebVTT compte toujours, même numérique : un style peut le viser.

`cues` garde sa lecture d'origine, qui sert au contrôle de la fiche. Le comparateur lui demande une autre lecture, où chaque bloc est rendu tel qu'il est écrit et où le minutage sans les heures est lu ; le comparateur ne l'accepte que dans un WebVTT. Sans scène annoncée, le texte entier du fichier est comparé, comme avant.

## Essais

Deux films de 4 secondes, en deux scènes. La scène 2 est annoncée changée. Les colonnes sont la révision de départ, le premier correctif et la reprise. Les résultats de `78e3d88`, dernière révision du code, sont tenus par `test_comparer_rendus.py`, classe `SousTitresTests`.

### Sous-titres des autres scènes, blocs perdus

| Changement du fichier d'arrivée | `c79e576` | `fc668ce` | `78e3d88` |
|---|---|---|---|
| Bloc `STYLE` ou `REGION` supprimé | PASS | FAIL | FAIL |
| Un bloc `STYLE` sur deux supprimé | PASS | UNVERIFIED | FAIL |
| `STYLE` passé dans une note ou dans l'en-tête | PASS | FAIL | FAIL |
| `line:20%` devenu `line:80%` | PASS | FAIL | FAIL |
| `line:20%` retiré | FAIL | FAIL | FAIL |
| `line:20%` gardé, fin déplacée | PASS | FAIL | FAIL |
| `line:20%` devenu `line:20.0%` | PASS | UNVERIFIED | FAIL |
| Réglage inconnu changé, `x:3` devenu `x:4` | PASS | UNVERIFIED | FAIL |
| Balise changée | FAIL | FAIL | FAIL |
| WebVTT ou SRT, ligne vide perdue après le sous-titre annoncé | FAIL | PASS en WebVTT, FAIL en SRT | FAIL |
| SRT, coordonnées `X1:` ajoutées ou retirées | FAIL | UNVERIFIED | FAIL |

### Ce qu'une personne doit relire

| Changement du fichier d'arrivée | `c79e576` | `fc668ce` | `78e3d88` |
|---|---|---|---|
| Couleur commune `yellow` devenue `white` | PASS | FAIL | UNVERIFIED |
| Largeur d'une région changée | PASS | FAIL | UNVERIFIED |
| `STYLE` passé après un sous-titre, donc sans effet | PASS | FAIL | UNVERIFIED |
| `STYLE` et `REGION` intervertis | PASS | PASS | UNVERIFIED |
| Feuille de style réécrite sur plusieurs lignes | PASS | PASS | UNVERIFIED |
| Ligne `WEBVTT` perdue | PASS | FAIL | UNVERIFIED |
| Titre du fichier ajouté | PASS | PASS | UNVERIFIED |
| Bloc inconnu supprimé | PASS | UNVERIFIED | UNVERIFIED |
| Sous-titres collés dans les deux films, annoncé changé | PASS | PASS | UNVERIFIED |
| ASS, couleur changée | PASS | UNVERIFIED | UNVERIFIED |

Certains changements passent de `FAIL` à `UNVERIFIED` par rapport au premier correctif : une couleur ou une région changée, un style déplacé, la ligne `WEBVTT` perdue. C'est le prix de la règle simple. Aucun ne donne `PASS`.

Quatre cas passent aussi de `FAIL` à `UNVERIFIED` par rapport à la révision de départ. Ils demandent un fichier déjà abîmé dans les deux films : un texte changé sous un minutage illisible, un texte changé dans deux sous-titres collés hors de la scène annoncée, un texte changé dans un `.vtt` sans en-tête, et un texte changé sous un minutage de SRT sans les heures. L'outil ne sait pas où ces blocs finissent, ni à quelle scène ils appartiennent.

### Fichiers sains

| Changement du fichier d'arrivée | `c79e576` | `fc668ce` | `78e3d88` |
|---|---|---|---|
| Minutage sans les heures dans les deux films, texte annoncé changé | FAIL | FAIL | PASS |
| Autres espaces autour de la flèche dans les deux films, texte annoncé changé | FAIL | FAIL | PASS |
| Place ajoutée au sous-titre annoncé | FAIL | PASS | PASS |
| Place ou texte changé dans le sous-titre annoncé | PASS | PASS | PASS |
| SRT renuméroté après un sous-titre annoncé coupé, réuni ou retiré | PASS | PASS | PASS |
| Note ajoutée, lignes vides en plus, fins de ligne Windows, marque d'ordre des octets | PASS | PASS | PASS |

## Reprise

Un vérificateur indépendant a refusé la révision `fc668ce`. Le premier correctif lisait les feuilles de style avec des expressions régulières et cherchait quel sous-titre chaque règle vise. Presque tous les constats venaient de là. La reprise retire cette lecture : `comparer_rendus.py` passe de 624 à 506 lignes, contre 411 au départ de l'issue.

Chaque constat sur le code a son essai, dans `SousTitresTests`. « Avant » est `fc668ce`, « Après » est `78e3d88`.

### Constats bloquants

| Constat | Essai | Avant | Après |
|---|---|---|---|
| Couleur changée, ou taille perdue, entre deux commentaires | `test_changed_style_or_region_is_to_be_read_again` | PASS | UNVERIFIED |
| Déclaration rendue invalide | même essai | PASS | UNVERIFIED |
| Police ou voix changée entre guillemets | même essai | PASS | UNVERIFIED |
| Espace ou tabulation ajoutée à un identifiant visé | `test_changed_identifier_of_another_scene_is_refused` | PASS | FAIL |
| Identifiant non visé renommé, perdu ou ajouté | même essai | PASS | FAIL |
| Fichier écrit par FFmpeg, seule la scène annoncée change | `test_file_written_by_ffmpeg_is_accepted` | FAIL | PASS |
| Minutage court, espaces autour de la flèche | `test_short_timing_and_spaces_around_the_arrow_are_read` | FAIL | PASS |
| Voix `Alice` et `Alice Martin`, `Anne Marie` et `Marie Anne` | `test_style_of_another_speaker_is_not_taken_for_a_proven_loss` | FAIL | UNVERIFIED |
| Classes portées par deux balises | même essai | FAIL | UNVERIFIED |

### Constats mineurs

| Constat | Essai | Avant | Après |
|---|---|---|---|
| Première de deux régions de même nom, changée | `test_changed_style_or_region_is_to_be_read_again` | PASS | UNVERIFIED |
| La même, supprimée | `test_lost_style_or_region_block_is_refused` | PASS | FAIL |
| Premier de deux réglages de même nom, changé ou supprimé | `test_changed_setting_of_another_scene_is_refused` | PASS | FAIL |
| Sous-titre de 1 ou 2 ms au début de la scène suivante | `test_subtitle_on_the_edge_of_the_announced_scene` | PASS | FAIL |
| Valeur longue recopiée quand elle porte des balises fermantes | `test_report_does_not_copy_long_or_private_values` | recopiée | masquée |
| Espace finale ajoutée dans un fichier ASS | `test_format_that_is_not_read_is_to_be_read_again` | PASS | UNVERIFIED |
| Espace ajoutée devant un texte | `test_changed_text_or_tag_of_another_scene_is_refused` | PASS | FAIL |
| Inventaire incomplet | section « Où les sous-titres sont écrits » | incomplet | complété |

### Contrôles dont le retrait passait inaperçu

| Contrôle | Essai qui le tient |
|---|---|
| Appariement des sous-titres | `test_each_change_is_named_once`, cas du sous-titre perdu |
| Marge de 2 ms | `test_subtitle_on_the_edge_of_the_announced_scene`, cas de la marge entière |
| Fin du sous-titre, et pas seulement son début | même essai, cas qui déborde sur la scène suivante |
| Réglage répété | sans objet : le texte écrit est comparé |
| Scène absente de la nouvelle fiche | `test_scene_missing_from_the_new_fiche_is_refused` |

Les cas de la marge entière et du débordement passaient déjà avant la reprise : le contrôle existait, l'essai manquait.

### Autres défauts trouvés pendant la reprise

- **Sous-titre à la fin de la scène précédente.** La marge de 2 ms prenait aussi un sous-titre de 2 ms placé juste avant la scène annoncée. Même essai que la borne suivante.
- **Borne en nombres à virgule.** `2 + 0,97` donne `2,9699999999999998` en machine : un sous-titre placé juste à la borne passait dessous. Les bornes sont comparées en millisecondes entières. Essai `test_edge_is_compared_in_whole_milliseconds`.
- **Bloc passé de l'autre côté du sous-titre annoncé.** Comme ce sous-titre est mis à part, le déplacement ne se voyait plus. Chaque bloc garde le nom du sous-titre qui le précède. Essai `test_style_moved_past_the_announced_subtitle_is_seen`.

### Numéros de SRT, corrigés après relecture

La reprise comparait d'abord les numéros tels qu'ils sont écrits. À la révision `7b4e6d0`, un SRT sain, renuméroté après un sous-titre annoncé coupé, donnait donc `FAIL`. La relecture a demandé d'ignorer leur valeur.

| Changement du SRT d'arrivée | Essai | `7b4e6d0` | `ff9c2de` |
|---|---|---|---|
| Sous-titre annoncé coupé, réuni ou retiré, suite renumérotée | `test_counter_of_an_srt_does_not_count` | FAIL | PASS |
| Premier numéro différent, suite décalée | même essai | FAIL | PASS |
| Autre sous-titre perdu, puis suite renumérotée | `test_neighbours_of_an_srt_counter_still_count` | FAIL | FAIL |
| Réplique « 2027 » devenue « 2028 » | même essai | FAIL | FAIL |
| Numéro retiré ou ajouté | même essai | FAIL | FAIL |
| Numéro suivi d'une espace, ou remplacé par un mot | même essai | FAIL | FAIL |
| Identifiant numérique d'un WebVTT changé | même essai | FAIL | FAIL |
| Numéro changé, sans `--changee` | même essai | FAIL | FAIL |

La première version de cette correction cherchait l'en-tête `WEBVTT` dans tout le fichier. Une attaque au hasard l'a montré : avec deux lignes vides devant l'en-tête, un numéro changé donnait `FAIL`, et avec une seule, `PASS`. Seul le début du fichier compte maintenant, comme pour les notes.

### Retouche finale

Un second vérificateur a refusé la révision `6162b8e`. Le comparateur reconnaissait un sous-titre à sa forme, sans savoir si le format du fichier le permettait.

| Changement | Essai | `6162b8e` | `78e3d88` |
|---|---|---|---|
| SRT, minutage annoncé privé de ses heures, sur une borne ou les deux | `test_format_is_known_before_a_subtitle_is_set_aside` | PASS | UNVERIFIED |
| SRT, balise changée sous ce minutage | même essai | PASS | UNVERIFIED |
| ASS ou TTML, style changé, avec une ligne pareille au minutage annoncé | même essai | PASS | UNVERIFIED |
| Faux en-tête `WEBVTTX`, note changée | même essai | PASS | UNVERIFIED |
| `.vtt` sans en-tête dans les deux films, identifiant changé | `test_neighbours_of_an_srt_counter_still_count` | PASS | UNVERIFIED |
| En-tête perdu d'un seul côté, identifiant changé | même essai | FAIL | UNVERIFIED |
| Sous-titre qui finit avant de commencer | `test_subtitle_that_ends_before_it_starts_is_never_set_aside` | PASS | FAIL |
| Créneau élargi sur la scène voisine, dans la fiche d'avant ou d'après | `test_caption_slot_that_leaves_its_scene_is_to_be_read_again` | PASS | UNVERIFIED |

Deux contrôles existants n'avaient pas d'essai :

- le dernier de deux réglages répétés : `test_changed_setting_of_another_scene_is_refused` ;
- l'arrondi de la fin d'un sous-titre : `test_edge_is_compared_in_whole_milliseconds`.

### Affirmations corrigées

- Le premier rapport disait qu'un style perdu était refusé, sans réserve. Les commentaires et les identifiants le contredisaient. La section « Ce qui est comparé maintenant » dit ce qui donne `FAIL` et ce qui donne `UNVERIFIED`.
- Le README disait qu'une valeur de plus de 80 caractères n'était pas recopiée. C'est vrai maintenant : 80 caractères sont recopiés, 81 ne le sont pas.
- Le README promettait de masquer ce qui est « proche d'un chemin ou d'une adresse ». Il nomme maintenant les caractères qui masquent une ligne.
- Le premier correctif disait savoir quel sous-titre un style touche. L'outil ne le prétend plus.
- La version précédente de ce rapport attribuait deux faux `PASS` en SRT à une erreur du lecteur de contrôle. C'était faux : FFmpeg perd bien la réplique. Le cas est maintenant dans les limites, avec son essai.
- Ce rapport disait qu'un fichier d'un format non lu donnait toujours `UNVERIFIED` s'il changeait. C'était faux dès qu'une ligne ressemblait au minutage annoncé. Le format est maintenant reconnu d'abord.
- Il laissait croire que les paires au hasard et les retraits couvraient tout. Le second vérificateur a trouvé ensuite d'autres faux `PASS` et deux contrôles sans essai. Ces nombres disent ce qui a été essayé, pas qu'il ne reste rien.

## Attaques rejouées

Les scripts de cette section ne sont pas dans le dépôt : le lecteur ne peut pas les rejouer, seuls les essais de `SousTitresTests` le peuvent.

- **Les 74 comparaisons du vérificateur**, à la révision `78e3d88` : 38 `FAIL`, 24 `UNVERIFIED`, 12 `PASS`, contre 31, 14 et 29 avant. Les 12 `PASS` restants sont des fichiers sains ou inchangés.
- **Les 51 comparaisons du second vérificateur**, à la même révision : 15 `FAIL`, 19 `UNVERIFIED`, 17 `PASS`, contre 15, 7 et 29 à `6162b8e`. Trois des 17 `PASS` sont des limites écrites : le numéro de SRT remplacé par un mot, le numéro retiré après une réplique de chiffres, et le rang par rapport au sous-titre annoncé. Les autres sont des fichiers sains.
- **4 000 SRT abîmés au hasard autour du sous-titre annoncé**, convertis par FFmpeg. Il montre une différence hors de la scène annoncée dans 123 `PASS`, tous dus aux deux mêmes limites sur le numéro.
- **Les 265 fichiers de sous-titres du dépôt**, qui portent 2 333 sous-titres, tous lus. Chaque fichier comparé à lui-même donne `PASS`. Un texte ou une place changés donnent `PASS` sur chaque sous-titre annoncé et `FAIL` sur chaque sous-titre non annoncé. Dans les SRT, chacun des 1 174 sous-titres a aussi été coupé, puis retiré, et la suite renumérotée : `PASS` s'il est annoncé, `FAIL` sinon. À la révision `7b4e6d0`, 1 021 de ces sous-titres annoncés donnaient `FAIL`.
- **La lecture par défaut de `cues`** : identique à celle de `c79e576` sur ces 265 fichiers et sur 200 000 textes au hasard.
- **400 000 paires abîmées au hasard**, à la révision `ff9c2de` et non rejouées depuis, jugées par deux oracles qui n'utilisent pas le code de la chaîne. Le premier applique la règle : aucun écart. Le second lit le fichier comme un lecteur vidéo. En WebVTT, sur 280 158 paires, l'outil ne rend jamais `PASS` quand ce lecteur voit une différence. En SRT, sur 119 842 paires, trois cas, tous de la même limite : le sous-titre annoncé n'a pas de numéro, et la réplique de chiffres écrite juste avant se perd.
- **Retraits de contrôles**, tous vus par un échec d'assertion : 107 à la révision `7b4e6d0`, 15 à `ff9c2de`, 30 à `78e3d88`. Les 29 mutations déclarées pour cette issue dans `mutants_outils.py` le sont aussi, à `78e3d88`. `mutation_check.py` n'a pas été lancé.

## Où les sous-titres sont écrits, convertis ou recopiés

Inventaire relevé par lecture du code, et par essai quand c'est dit. Il couvre les scripts Python et shell suivis par Git qui nomment un fichier SRT ou VTT, et ceux qui en copient sans les nommer.

### Fichiers écrits

- `film-chain/build_from_fiche.py` écrit les SRT et VTT depuis la fiche. Il garde le texte et les temps, et perd style, régions et places, sans message (essai ci-dessous). `essai-builder-composants/serie/preparer.py` le lance pour chaque film de la série.
- `film-unique-chapitres/fabriquer.py` et `essai-builder-commun/assembler_film_unique.py` relisent des VTT et en écrivent de nouveaux. Les blocs `STYLE` ne sont pas repris. Leur motif de lecture n'admet aucun réglage : un sous-titre suivi de `line:20%` n'est pas repris du tout, texte compris (motif essayé seul). Ces deux scripts ne passent pas par le comparateur.
- `ff59-insert-anime/build_insert.py`, `opquast-dix-commandements-v2/extrait/build_extrait.py` et `opquast-dix-commandements-v2/maitre/film/build_film.py` écrivent des SRT neufs, sans présentation.
- `ff08-ff10-followup/checkpoint_test.py` copie un SRT, puis en change le texte pour simuler une reprise.

### Fichiers recopiés octet pour octet

- `ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py` copie les sous-titres déclarés avant un rendu. Les `render_guarded.py` des films, `form-pilot/finalize_kokoro.py`, `ff10-two-rushes-end-to-end/render_pilot.py` et `render_after_text_approval.py` lui en donnent la liste.
- `film-chain/witness_reference.py` copie les entrées que déclare le garde, sous-titres compris.
- `film-chain/copier_approuves.py` copie les films approuvés.
- `film-chain/mutation_check.py` copie les dossiers témoins pour ses essais.
- `ff10-two-rushes-end-to-end/successive_edit.py` et `ff10-web-workflow-entrypoint/prepare_fixture.py` recopient le SRT et le VTT d'un pilote.
- `essai-builder-composants/serie/livrer.py` crée des liens physiques vers les SRT.

### Fichiers lus

- `film-chain/comparer_rendus.py`, `check_manifest.py`, `recette.py`, `av-qa-v3/qa.py`, `ff08-ff10-followup/check_v5.py` et `resume_test.py` les lisent sans les modifier.
- `essai-builder-composants/serie/fabriquer.py` calcule leur empreinte.
- `film-chain/retouche_locale.py` ne touche pas aux fichiers de sous-titres.

### Piste interne

- `ff10-lock-guard-pilot/guarded_export.py` est le seul script trouvé qui place un SRT dans le MP4, au format `mov_text`. Il vérifie le texte et les temps, pas la présentation.
- Une piste interne perdue donne `FAIL`, et une piste changée `UNVERIFIED`, depuis l'issue 131. Cette correction n'y touche pas.
- **Essai de conversion** : FFmpeg perd le bloc `STYLE`, la région, `line:20%` et la classe d'un VTT, et garde l'italique. C'est vrai vers `mov_text` comme vers un autre VTT. Il écrit aussi les minutages sans les heures.

```bash
cd "$(mktemp -d)"
printf 'WEBVTT\n\nSTYLE\n::cue(.a) { color: yellow; }\n\n00:00:00.000 --> 00:00:00.400 line:20%%\n<c.a>Un</c> <i>mot</i>.\n' > avant.vtt
ffmpeg -v error -i avant.vtt apres.vtt
cat apres.vtt
```

### Sous-titres incrustés

Deux chemins mènent les sous-titres dans l'image :

- la page du film les dessine, et HyperFrames les rend avec le reste ;
- `film-unique-chapitres/fabriquer.py` dessine chaque texte dans une image, que FFmpeg pose sur la vidéo.

Dans les deux cas, le comparateur les voit comme de l'image, réduite à 96 × 54 cases, avec un seuil de 16 sur 255. Un changement plus petit qu'une case peut passer. Cette correction n'y change rien.

### Le générateur efface un style ajouté à la main

Essai sur une copie jetable du film `ff47-film-fenetres-modales`.

```bash
set -eu
chaine="$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro/film-chain"
essai="$(mktemp -d)"
cp -R "$chaine" "$chaine/../ff47-film-fenetres-modales" "$essai"
cd "$essai/film-chain"
film=../ff47-film-fenetres-modales
etat() {
  python3 -B check_manifest.py "$film/provenance-manifest.json" > ../fiche.txt || true
  grep captions ../fiche.txt
  echo "blocs STYLE : $(grep -c '^STYLE' "$film/captions.vtt" || true)"
}
perl -0pi -e 's/^WEBVTT\n\n/WEBVTT\n\nSTYLE\n::cue { color: yellow; }\n\n/' "$film/captions.vtt"
etat
perl -pi -e 's/( --> \S+)$/$1 line:20%/' "$film/captions.vtt"
etat
python3 -B build_from_fiche.py "$film/provenance-manifest.json" || true
etat
```

- **Style ajouté** : `PASS captions`.
- **Place ajoutée** : `FAIL captions`, avec `repères différents de la fiche`. Ce message ne dit pas que seule la place a changé.
- **Générateur relancé** : `{"status": "PASS", "written": ["captions.vtt"]}`, puis `blocs STYLE : 0`. Le style et la place ont disparu sans avertissement.

Dans les deux premiers cas, `pinned_media` donne aussi `FAIL` : l'empreinte du fichier a changé. Ces deux outils n'ont pas été modifiés sur ce point.

### Les films du dépôt

Aucun fichier de sous-titres suivi par Git ne porte aujourd'hui de style, de région, de place ou de balise. La première commande compte les fichiers, la seconde ceux qui ont une présentation.

```bash
git ls-files '*.vtt' '*.srt' | wc -l
git grep -lE '^(STYLE|REGION|NOTE)|--> [0-9:.,]+[[:space:]]+[^[:space:]]|</?[a-z]|\{\\' -- '*.vtt' '*.srt' | wc -l
```

Elles donnent 265 et 0. Le contrôle protège donc des présentations à venir.

## Limites

Ces changements gardent un `PASS` :

- tout changement des sous-titres de la scène annoncée, même leur disparition : `check_manifest.py` les compare à la fiche ;
- dans un SRT, le numéro du sous-titre annoncé remplacé par un mot, que FFmpeg affiche avec le sous-titre précédent ;
- dans un SRT, le numéro du sous-titre annoncé retiré, alors que FFmpeg perd une ligne faite de chiffres à la fin de la réplique d'avant ;
- un sous-titre d'une autre scène passé, dans le fichier, de l'autre côté du sous-titre annoncé : l'ordre n'est comparé qu'entre les sous-titres restants ;
- un fichier d'un autre format nommé `.srt`, si une ligne y ressemble au minutage annoncé ;
- un bloc déplacé entre deux sous-titres annoncés qui commencent au même instant ;
- un créneau de la fiche qui déborde de moins d'une demi-milliseconde sur la scène voisine, comme 0,5004 s pour une scène qui finit à 0,500 s ;
- un style écrit dans la page qui montre la vidéo ;
- un fichier de sous-titres que la fiche ne cite pas ;
- un défaut présent dans les deux films.

Ces fichiers peut-être sains donnent `FAIL` :

- des réglages dans un autre ordre, ou écrits autrement, comme `20%` et `20.0%` ;
- un réglage par défaut ajouté ou retiré, comme `align:center` ;
- un minutage réécrit : sans les heures, avec d'autres espaces, ou avec un point au lieu d'une virgule ;
- une espace ajoutée ou retirée en début ou en fin de ligne ;
- deux blocs `STYLE` réunis en un seul ;
- un SRT renuméroté dont les numéros sont suivis d'une espace ;
- dans un SRT, une ligne vide ajoutée en tête du fichier ;
- un sous-titre à cheval sur deux scènes, même annoncées toutes les deux.

Ces fichiers sains donnent `UNVERIFIED` :

- une feuille de style réécrite de façon équivalente, ou changée pour la seule scène annoncée ;
- un fichier d'un autre format changé, même dans la scène annoncée : ASS, TTML, `.vtt` sans en-tête ;
- dans un WebVTT, un sous-titre annoncé dont l'identifiant commence par `WEBVTT`, comme `WEBVTT-1`, s'il change ;
- si le sous-titre annoncé change : des sous-titres séparés par des lignes faites d'espaces, un texte annoncé qui contient `-->`, une ligne vide en tête d'un fichier qui commence par ce sous-titre ;
- si le sous-titre annoncé change d'heure ou disparaît : un bloc placé après lui ;
- un SRT renuméroté, si le texte d'un autre sous-titre contient `-->`.

Un message dit quoi relire, pas ce que le changement produit à l'écran, ni quelles scènes un style partagé touche. Si seul l'ordre des blocs change, il ne donne pas l'endroit.

Dans un message, un nom de site écrit sans barre oblique, comme `www.exemple.fr`, est recopié.

## Faits, déductions et points non vérifiés

**Faits, relevés par essai**

- À la révision `908cf97`, avant la reprise, `python3 -B -m unittest test_comparer_rendus.SousTitresTests` donne `Ran 22 tests` et `FAILED (failures=127)`, sans erreur. Un test compte plusieurs cas, d'où un nombre d'échecs plus grand.
- À la révision `28417e6`, avant la correction des numéros, la même commande donne `Ran 24 tests` et `FAILED (failures=9)`, sans erreur.
- À la révision `e67a802`, avant la retouche finale, elle donne `Ran 27 tests` et `FAILED (failures=41)`, sans erreur.
- À la révision `78e3d88`, dernière révision du code, elle donne `Ran 28 tests` et `OK`.
- À la même révision, la suite complète de la chaîne donne `Ran 592 tests` et `OK (skipped=16)`. Les trois essais des classes `RealSynthesisTests`, qui appellent un vrai moteur de voix, n'ont pas été lancés. La révision `fca2ede` comptait 601 tests : l'écart vient de ces trois essais et de `SousTitresTests`, passée de 34 à 28 tests.

**Déductions**

- Un style placé après un sous-titre, dans une note ou dans l'en-tête n'agit plus : c'est la règle de lecture du [format WebVTT](https://www.w3.org/TR/webvtt1/), pas une observation dans un lecteur vidéo.

**Non vérifié (UNVERIFIED)**

- L'affichage réel des styles et des places dans un lecteur vidéo.
- La lisibilité des sous-titres pour une personne.
- La lecture de ce rapport avec VoiceOver.
- L'effet d'un style sur un film réel du dépôt : aucun n'en porte.

## Questions pour Alex

1. `check_manifest.py` doit-il accepter un sous-titre positionné ? Aujourd'hui il le refuse, avec un message qui parle de repères différents.
2. `build_from_fiche.py` doit-il prévenir avant d'effacer un style ajouté à la main ?
