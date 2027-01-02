# Signaler un style de sous-titres perdu

[Issue nº 132](https://github.com/Alexmacapple/frameforge/issues/132) · essais du 1er et du 2 janvier 2027 · Mac Studio, Python 3.12.14, FFmpeg 9.0.2

**Résultat.** Quand une scène est annoncée changée, le comparateur de rendus refuse maintenant un style perdu ou un sous-titre déplacé dans les autres scènes. Avant la correction, il les acceptait : il ne lisait que le temps et le texte.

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

| Film d'arrivée | Attendu | Lu | Révision `c79e576` | Révision `fca2ede` |
|---|---|---|---|---|
| `sans-style` | couleur `yellow` | rien | PASS, code 0 | FAIL, code 1 |
| `deplace` | `line` à 20 % | 80 % | PASS, code 0 | FAIL, code 1 |
| `sain` | fichier identique | fichier identique | PASS, code 0 | PASS, code 0 |

À la révision `fca2ede`, les deux messages sont :

- `film.vtt, STYLE ::cue, color : attendu yellow, lu rien`
- `film.vtt, sous-titre à 0.000 s, line : attendu 20%, lu 80%`

Pour rejouer la version de départ, extraire `comparer_rendus.py` de `c79e576` dans un fichier, donner le chemin de ce fichier dans la variable `OUTIL` et celui du dossier de la chaîne dans `PYTHONPATH`.

**Cause.** `cues`, dans `check_manifest.py`, saute tout bloc sans minutage : le style n'était jamais lu. Elle rend aussi les temps -1 et -1 pour tout minutage suivi d'un réglage. Deux sous-titres positionnés avaient donc toujours les mêmes temps, même avec des places ou des fins différentes.

## Ce qui est comparé maintenant

`cues` garde sa lecture d'origine, qui sert au contrôle de la fiche. Sur demande, elle rend aussi ce qu'elle laissait de côté. Le comparateur en tire trois résultats.

1. **FAIL** : texte, balise, temps ou réglage changé sur un sous-titre d'une autre scène ; style qui vaut pour tous, ou dont un de ces sous-titres porte tout ce qu'il nomme ; région qu'un de ces sous-titres cite ; identifiant changé si un style le vise ; première ligne `WEBVTT` perdue.
2. **UNVERIFIED**, avec sa raison : même valeur peut-être écrite autrement, style sans cible connue, écriture que l'outil ne lit pas.
3. **Aucune différence** : ordre des réglages, espaces et commentaires isolés d'une feuille de style, notes, titre du fichier, lignes vides en plus, identifiant qu'aucun style ne vise.

Un défaut établi l'emporte : un bloc illisible ailleurs dans le fichier ne le cache pas. Sans scène annoncée, le texte entier du fichier est comparé, comme avant.

## Essais

Deux films de 4 secondes, en deux scènes. La scène 2 est annoncée changée. Le sous-titre de la scène 1 va de 0,5 à 1,7 s. « Avant » est la révision `c79e576`, « Après » la révision `fca2ede`. Les mêmes cas sont gardés dans `test_comparer_rendus.py`, classe `SousTitresTests`.

### Pertes et changements établis

| Format | Changement du fichier d'arrivée | Ce qu'il touche | Avant | Après |
|---|---|---|---|---|
| WebVTT | Bloc `STYLE` supprimé | tous les sous-titres | PASS | FAIL |
| WebVTT | Couleur commune `yellow` devenue `white` | tous les sous-titres | PASS | FAIL |
| WebVTT | Seconde règle ajoutée, qui remplace la couleur | tous les sous-titres | PASS | FAIL |
| WebVTT | Couleur d'une classe que le sous-titre porte | sous-titre à 0,5 s | PASS | FAIL |
| WebVTT | Style déplacé après un sous-titre, donc sans effet | tous les sous-titres | PASS | FAIL |
| WebVTT | Style placé dans une note, donc sans effet | tous les sous-titres | PASS | FAIL |
| WebVTT | `line:20%` devenu `line:80%` | sous-titre à 0,5 s | PASS | FAIL |
| WebVTT | `line:20%` retiré | sous-titre à 0,5 s | FAIL | FAIL |
| WebVTT | `line:20%` gardé, fin déplacée de 1,7 à 1,9 s | sous-titre à 0,5 s | PASS | FAIL |
| WebVTT | Largeur d'une région que le sous-titre cite | sous-titre à 0,5 s | PASS | FAIL |
| WebVTT | Identifiant visé par un style, renommé | sous-titre à 0,5 s | PASS | FAIL |
| WebVTT | Première ligne `WEBVTT` supprimée | tout le fichier | PASS | FAIL |
| WebVTT | Style perdu, à côté d'un bloc illisible | tous les sous-titres | PASS | FAIL |
| SRT | Balise de couleur retirée du texte | sous-titre à 0,5 s | FAIL | FAIL |
| SRT | Ligne vide perdue : le sous-titre suivant passe dans le texte de celui de la scène annoncée | sous-titre à 3,8 s | FAIL | FAIL |

### Changements que l'outil ne sait pas juger

| Format | Changement du fichier d'arrivée | Raison du doute | Avant | Après |
|---|---|---|---|---|
| WebVTT | `yellow` devenu `#ffff00` | même couleur, autre écriture | PASS | UNVERIFIED |
| WebVTT | `line:20%` devenu `line:20.0%` | même place, autre écriture | PASS | UNVERIFIED |
| WebVTT | Règles de style dans un autre ordre | l'ordre peut changer l'effet | PASS | UNVERIFIED |
| WebVTT | Style d'une classe qu'aucun sous-titre gardé ne porte | aucun effet connu | PASS | UNVERIFIED |
| WebVTT | Feuille avec `@media` perdue | feuille non lue | PASS | UNVERIFIED |
| WebVTT | Fin changée d'un minutage sans les heures | minutage non lu | PASS | UNVERIFIED |
| SRT | Sous-titre déjà collé à celui de la scène annoncée, dans les deux films, puis changé | séparation perdue | PASS | UNVERIFIED |
| SRT | Coordonnées `X1:` retirées | écriture non lue | FAIL | UNVERIFIED |
| ASS | Couleur changée | format non lu | PASS | UNVERIFIED |

Une ligne perd en sévérité : les coordonnées `X1:` d'un SRT. Leur retrait donnait `FAIL`, car il changeait les temps lus. L'outil ne sait pas si un lecteur vidéo les suit : il donne maintenant `UNVERIFIED`, code 2, et jamais `PASS`. Il en va de même pour un réglage que WebVTT ne définit pas, comme `align:middle`.

### Fichiers sains

| Changement du fichier d'arrivée | Avant | Après |
|---|---|---|
| Réglages écrits dans un autre ordre | PASS | PASS |
| Note ajoutée | PASS | PASS |
| Feuille de style réécrite sur plusieurs lignes | PASS | PASS |
| Fins de ligne Windows | PASS | PASS |
| Région placée avant le style | PASS | PASS |
| Place changée dans la scène annoncée | PASS | PASS |
| Place ajoutée dans la scène annoncée | FAIL | PASS |
| Texte changé dans la scène annoncée | PASS | PASS |

Avant la correction, positionner le seul sous-titre de la scène annoncée était refusé à tort.

### Deux erreurs de la première correction

La révision `487e0ef` contenait deux défauts, trouvés en cherchant à la prendre en faute, puis corrigés.

- **Un SRT découpé comme un WebVTT.** Une ligne vide perdue après le sous-titre annoncé donnait `PASS`, alors que `c79e576` refusait. Corrigé dans `061ac29`.
- **Une classe confondue avec une voix.** Un style de la classe `alice`, retiré ou ajouté, donnait `FAIL` si un autre sous-titre portait seulement la voix `alice`. Corrigé dans `fca2ede`.

## Où les sous-titres sont écrits, convertis ou recopiés

Inventaire relevé par lecture du code, et par essai quand c'est dit.

### Fichiers externes

- `film-chain/build_from_fiche.py` écrit les SRT et VTT depuis la fiche. Il garde le texte et les temps, et perd style, régions et places, sans message (essai ci-dessous).
- `film-chain/comparer_rendus.py`, `check_manifest.py`, `recette.py` et `av-qa-v3/qa.py` les lisent sans les modifier.
- `film-chain/copier_approuves.py` et le lanceur `guarded_hyperframes_v2.py` les copient sans les ouvrir : tout est gardé.
- `film-chain/retouche_locale.py` ne touche pas aux fichiers de sous-titres.
- `film-unique-chapitres/fabriquer.py` et `essai-builder-commun/assembler_film_unique.py` relisent des VTT et en écrivent de nouveaux. Les blocs `STYLE` ne sont pas repris. Leur motif de lecture n'admet aucun réglage : un sous-titre suivi de `line:20%` n'est pas repris du tout, texte compris (motif essayé seul). Ces deux scripts ne passent pas par le comparateur.
- `ff59-insert-anime/build_insert.py`, `opquast-dix-commandements-v2/extrait/build_extrait.py` et `opquast-dix-commandements-v2/maitre/film/build_film.py` écrivent des SRT neufs, sans présentation.
- `essai-builder-composants/serie/livrer.py` crée des liens physiques vers les SRT : rien n'est réécrit.

### Piste interne

- `ff10-lock-guard-pilot/guarded_export.py` est le seul script trouvé qui place un SRT dans le MP4, au format `mov_text`. Il vérifie le texte et les temps, pas la présentation.
- Une piste interne perdue donne déjà `FAIL`, et une piste changée `UNVERIFIED`, depuis l'issue 131. Cette correction n'y touche pas.
- **Essai de conversion** : FFmpeg perd le bloc `STYLE`, la région, `line:20%` et la classe d'un VTT, et garde l'italique. C'est vrai vers `mov_text` comme vers un autre VTT. Il écrit aussi les minutages sans les heures.

```bash
cd "$(mktemp -d)"
printf 'WEBVTT\n\nSTYLE\n::cue(.a) { color: yellow; }\n\n00:00:00.000 --> 00:00:00.400 line:20%%\n<c.a>Un</c> <i>mot</i>.\n' > avant.vtt
ffmpeg -v error -i avant.vtt apres.vtt
cat apres.vtt
```

### Sous-titres incrustés

Ils sont dessinés par la page du film, puis font partie de l'image. Le comparateur les voit comme de l'image, réduite à 96 × 54 cases, avec un seuil de 16 sur 255. Un changement plus petit qu'une case peut passer. Cette correction n'y change rien.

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

Elles donnent 265 et 0. La correction protège donc des présentations à venir.

## Limites

Ces défauts gardent un `PASS` :

- des espaces ordinaires ajoutés ou retirés en début ou en fin de ligne de texte ;
- un identifiant visé seulement par une page web ou un script ;
- un style écrit dans la page qui montre la vidéo ;
- un fichier de sous-titres que la fiche ne cite pas ;
- un défaut présent dans les deux films.

Ces fichiers peut-être sains donnent `FAIL` :

- un réglage par défaut écrit ou retiré, comme `align:center` ;
- une région renommée partout ;
- une couleur remplacée par son synonyme, comme `aqua` et `cyan` ;
- un style sans effet visible, ajouté ou retiré ;
- un minutage réécrit sans les heures, ou avec d'autres espaces autour de la flèche ;
- dans un SRT, un point à la place de la virgule des millièmes ;
- une espace insécable ajoutée ou retirée en début ou en fin de ligne.

Ces fichiers peut-être sains donnent `UNVERIFIED` :

- une feuille de style réécrite de façon équivalente ;
- une règle de style ajoutée pour la seule scène annoncée ;
- une ligne d'en-tête comme `Kind: captions`, ajoutée ou retirée ;
- un fichier ASS changé, même dans la scène annoncée.

Chaque limite a son essai dans `SousTitresTests`, sauf deux : le style écrit dans la page, que l'outil ne lit pas, et le défaut présent dans les deux films.

## Faits, déductions et points non vérifiés

**Faits, relevés par essai**

- À la révision `b41a74e`, avant la correction, `python3 -B -m unittest test_comparer_rendus.SousTitresTests` donne `Ran 31 tests` et `FAILED (failures=151)`. Un test compte plusieurs cas, d'où un nombre d'échecs plus grand.
- À la révision `fca2ede`, la même commande donne `Ran 34 tests` et `OK`.
- À la révision `fca2ede`, la suite complète, `python3 -B -m unittest -v`, donne `Ran 601 tests` et `OK (skipped=16)`. Les 16 essais sautés demandent Playwright (13) ou HyperFrames 0.8.33 (3), absents de ce poste.

**Déductions**

- Un style placé après un sous-titre, dans une note ou dans l'en-tête n'agit plus : c'est la règle de lecture du [format WebVTT](https://www.w3.org/TR/webvtt1/), pas une observation dans un lecteur vidéo.
- Une valeur par défaut écrite puis retirée est tenue pour un changement : un lecteur vidéo peut avoir ses propres réglages.

**Non vérifié (UNVERIFIED)**

- L'affichage réel des styles et des places dans un lecteur vidéo.
- La lisibilité des sous-titres pour une personne.
- La lecture de ce rapport avec VoiceOver.
- L'effet d'un style sur un film réel du dépôt : aucun n'en porte.

## Questions pour Alex

1. `check_manifest.py` doit-il accepter un sous-titre positionné ? Aujourd'hui il le refuse, avec un message qui parle de repères différents.
2. `build_from_fiche.py` doit-il prévenir avant d'effacer un style ajouté à la main ?
