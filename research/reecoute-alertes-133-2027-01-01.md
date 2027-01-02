# Réécouter au clavier les alertes de parole

[Issue nº 133](https://github.com/Alexmacapple/frameforge/issues/133), correctif des 1er et 2 janvier 2027. Départ : `588b613`, dont le code sous `experiments/` est celui de `b97335c`. Les fichiers cités sans dossier sont dans `experiments/2026-11-23-macbook-pro/film-chain/`.

## Résultat

- **Le rapport de recette garde de quoi retrouver chaque alerte de parole qu'il liste** : identifiant, scène, textes prévu et entendu, niveau, instant dans l'extrait, instant dans le film, empreinte du fichier examiné.
- **Une commande en lignes de texte, `reecouter.py`**, liste les alertes, joue l'une d'elles avec son contexte, note une décision et reprend la revue. Elle n'ajoute ni dépendance à installer ni écran à redessiner. Le seul fichier qu'elle garde est dans le dossier du film.
- **Une décision ne passe pas d'un fichier de film à un autre.** La liste dit combien de carnets elle laisse de côté.
- **Un rapport ou un carnet dont les données se contredisent est refusé en entier**, sans réparation. Les contradictions vues sont dans « Reprise » et « Retouche finale » ; celles qui ne le sont pas, dans « Limites ».
- **L'essai avec VoiceOver n'a pas été fait** : il reste `UNVERIFIED`. Son protocole est plus bas.

Aucun vrai moteur d'écoute n'a été appelé. La première suite complète, elle, a lancé ses essais ordinaires de synthèse de voix (`RealSynthesisTests`) ; les suivantes les écartent. Aucun son n'a été joué. Aucun film, référence ou fiche n'a été modifié.

## Ce qui est conservé, et où

**Dans le rapport de recette**, le champ `alertes_parole` s'ajoute aux cinq champs d'avant, inchangés.

- Une liste : une entrée par écart que la recette demandait déjà d'écouter (niveaux `nombre`, `confirme` et `incertain`).
- Une liste vide : la parole a été mesurée, rien à réécouter. La réécoute ne le dit que si l'unique contrôle `parole` du rapport vaut `PASS`. Elle ne revérifie pas l'écoute elle-même : voir « Limites ».
- `null` : la parole n'a pas été mesurée, et le contrôle `parole` dit pourquoi.

Une entrée, pour le cas de l'issue :

```json
{
  "id": "phrase-1-mot-1",
  "statut": "UNVERIFIED",
  "scene": "s3",
  "prevu": "marie",
  "entendu": "sylvie",
  "niveau": "confirme",
  "instant_extrait_s": 1.25,
  "instant_film_s": 13.25,
  "repere": "mesuré",
  "film_sha256": "b66f9665aa55d87d0c96a0da9e4d8eb546b73321ad9ffcd885887b79d927bc3b"
}
```

`repere` vaut `mesuré`, `estimé` (aucun mot entendu à cette place) ou `impossible : raison`. Dans ce dernier cas, `instant_film_s` vaut `null` et l'alerte garde ses textes.

**Dans le dossier du film**, `reecoute-EMPREINTE.json` garde les alertes écoutées, les décisions et la dernière place. Le nom reprend les seize premiers caractères de l'empreinte du MP4 ; le contenu porte l'empreinte entière, qui est relue à chaque commande.

## Reprise du 2 janvier 2027

Une vérification indépendante a refusé la première version, `2719bca`. Chaque constat a un test, rouge sur cette version et vert depuis `0d6761c`. Les tests sont dans `test_reecouter.py`.

| Constat | Test | Avant, à `2719bca` | Après |
|---|---|---|---|
| Trois pertes de 0,085 s dans la piste son | `test_gap_in_the_sound_does_not_move_the_place` | Repère à 13,16 s pour un mot dit à 13,25 s | 13,25 s |
| Même film, contexte de 1 s puis de 5 s | `test_passage_is_the_same_whatever_the_context` | Le centre du passage est à 13,16 s, puis à 13,245 s | 13,25 s dans les deux cas |
| Place de chaque son intact, quatre suites de pertes | `test_every_intact_sound_stays_at_its_place` | Jusqu'à 4 096 échantillons d'écart, soit 85 ms | Aucun écart, à l'échantillon près |
| Deux contrôles `parole` contraires | `test_report_that_contradicts_itself_is_unverified` | « Aucune alerte », code 0 | `UNVERIFIED`, code 2 |
| Alerte retirée de la liste, liste vidée, alertes malgré une « mesure impossible » | Le même | Liste acceptée | `UNVERIFIED`, code 2 |
| Identifiant ou alerte en double | Le même | Reprise à la mauvaise alerte, décision comptée deux fois | `UNVERIFIED`, code 2 |
| Instant négatif, mot absent dit « mesuré », booléen à la place d'un nombre | `test_one_damaged_alert_makes_the_report_unverified` | Alerte jouée et acceptée, ou seule écartée | `UNVERIFIED`, code 2, avec le rang de l'alerte |
| Alerte illisible prise pour la place de reprise | Le même | Reprise à la troisième alerte au lieu de la première | Rapport refusé : plus de place à confondre |
| Entrée du carnet annoncée illisible, et utilisée | `test_one_damaged_entry_refuses_the_whole_notebook` | Accord possible sans nouvelle écoute | Carnet refusé, code 1, laissé tel quel |
| Entrée du carnet en double | Le même | La première servait | Carnet refusé, code 1 |
| Place abîmée dans le carnet | `test_damaged_place_is_said` | Retour au début sans le dire | Carnet refusé, code 1 |
| Place sur une alerte que la nouvelle recette n'a plus | `test_place_on_an_alert_that_left_the_report_is_said` | Retour au début sans le dire | Retour au début, annoncé par la liste ; par tous les gestes depuis la retouche finale |
| Instant booléen donné par le moteur | `test_instant_that_is_no_number_is_not_a_place` | `true` devenait 1 s, repère « mesuré » | Parole `UNVERIFIED` |
| Départ du film `NaN` ou infini | `test_start_that_is_no_number_gives_no_place` | `NaN` accepté, repère « mesuré » | Repère impossible |
| Résultat d'écoute auquel il manque une phrase | `test_result_of_the_listening_follows_the_sentences`, nommé autrement à cette révision | `PASS`, liste vide | Parole `UNVERIFIED` |
| Trouvé pendant la reprise : instant d'un million de secondes ou plus | `test_instant_outside_the_extract_gives_no_place` | Alerte écrite par la recette, illisible à la réécoute | Alerte listée, repère impossible |

**Une seule règle ferme les contradictions entre le contrôle `parole` et la liste d'alertes.** Ce contrôle se déduit entièrement des scènes et des textes de la liste ; les instants lui échappent, et la retouche finale les compare entre eux. La réécoute le recalcule avec la fonction qui l'écrit dans la recette, puis compare. S'il manque, se répète ou diffère, rien n'est repris. Le tri des alertes lisibles et illisibles a été retiré.

**Un rapport que la recette écrit doit se relire.** Chaque rapport écrit par la recette dans `test_reecouter.py` est relu par la réécoute. Hors du dépôt, 20 000 rapports tirés au hasard, soit 54 450 alertes, ont été relus sans refus : mots, nombres, noms de scène étranges, instants aberrants, toutes les raisons de repère impossible. Les alertes y viennent des fonctions de la recette, sans passer par un film. Ce tirage n'est pas une preuve générale : il avait manqué une phrase placée à un million de secondes, corrigée par la retouche finale.

**Réglage du calage.** `min_hard_comp` est l'écart à partir duquel FFmpeg comble un trou : 0,1 s par défaut, 0,001 s maintenant.

- Trou unique, trous successifs, trame seule perdue, son en retard de 0,02 s, 0,09 s ou 12,5 s, 8 kHz, 44,1 kHz, MP3, Opus : l'écart restant est nul à 0,2 ms près.
- Horloge du son qui dérive de 0,05 à 1 % : l'écart atteignait 76 ms, il ne dépasse plus 1,02 ms.
- Le réglage 0,01 donne les mêmes résultats sur les trous. Le plus fin est gardé : c'est la précision des instants du rapport.
- Une trame sur deux perdue sur tout le film : non mesuré à l'échantillon près, il ne reste aucun bloc intact à comparer.

**Contrôles retirés un à un.** Sur les fonctions reprises, 218 retraits ont été essayés, en s'arrêtant au premier test en défaut : 47 fois, c'est par une erreur d'exécution et non par une assertion. Un seul de ces retraits n'est vu par aucun test : la borne exacte d'un trentième de seconde au départ du film, sans effet observable. La seconde vérification, avec d'autres retraits, en a trouvé treize : voir « Retouche finale ». Des six retraits que la vérification avait trouvés sans test, trois portaient sur du code qui a été retiré : découpage de la liste des formats, limite de trois décimales, chiffres ASCII seulement. Le découpage n'était pas inutile, `nonmp4` passait sans lui : la retouche finale l'a remis. Les trois autres ont un test : six chiffres au plus, raison affichée sans caractère de commande, place absente.

## Retouche finale du 2 janvier 2027

Une seconde vérification a refusé `35bde57`. Cette retouche se limite aux points ci-dessous ; les cas très rares qui restent sont dans « Limites ». Tests dans `test_reecouter.py`, sauf mention contraire.

| Constat | Test | Avant, à `35bde57` | Après |
|---|---|---|---|
| Clé JSON répétée dans le rapport ou le carnet | `test_repeated_key_is_refused` | La dernière valeur gagnait : « Aucune alerte », ou accord sans écoute | Refus, code 1, à tous les niveaux du fichier |
| Place perdue, puis `ecouter` ou `decider` alors que des décisions existent | `test_lost_place_is_said_even_when_the_review_goes_on` | Place remplacée sans le dire | Annoncé une fois, même si le passage ne se joue pas |
| Deux alertes d'une phrase, début déduit à 12 s puis à 3 s | `test_alerts_of_one_sentence_share_its_scene_and_its_start` | Passage joué à 4,25 s au lieu de 13,25 s, accord possible | Rapport `UNVERIFIED`, code 2 |
| Deux scènes pour une même phrase | Le même | Liste acceptée | Rapport `UNVERIFIED`, code 2 |
| Résultat d'écoute permuté, ou une phrase remplacée par une autre | `test_result_of_the_listening_follows_the_sentences` | Écart attribué à une autre scène, ou `PASS` | Parole `UNVERIFIED` |
| Réponse du moteur où `words` n'est pas une liste | `test_reponse_inutilisable_refusee`, dans `test_controler_narration.py` | `PASS` possible si l'autre modèle est conforme | Parole `UNVERIFIED` |
| Réponse du moteur qui est une liste nue, `[]` | Le même | Recette arrêtée sans rapport | Parole `UNVERIFIED` |
| Format `nonmp4`, départ `false` | `test_unreadable_shape_of_the_file_keeps_the_alert` | Repère « mesuré » | Repère impossible |
| Phrase placée à 1 000 000 s ou plus | `test_sentence_outside_any_film_gives_no_place` | Rapport écrit, puis refusé à la réécoute | Repère impossible, rapport relu |
| Rapport, carnet ou fiche tronqué | `test_report_that_says_nothing_of_this_film_is_not_used`, `test_damaged_notebook_is_refused_and_left_alone`, `test_film_or_sheet_that_cannot_be_read_is_refused` | Refus sans dire quoi faire | Repasser la recette, renommer le carnet ou rétablir la fiche |

Deux débuts déduits peuvent différer d'un millième dans un rapport sain, car l'instant du film est arrondi. Au-delà, le rapport est refusé.

**Retraits que la vérification a trouvés sans test.** Treize. Neuf protègent un comportement réel et ont maintenant un test : nom de format entier, trois conseils de repasser la recette, conseil de renommer le carnet, repère qui n'est pas un texte, chiffres d'un autre alphabet dans un identifiant, double espace dans un texte, infini négatif. Quatre restent sans test :

- la borne exacte d'un trentième de seconde au départ du film : aucun effet observable ;
- l'exclusion d'une place absente au moment de reprendre : sans effet sur les carnets que la commande accepte ;
- le contexte écrit avec plus de trois décimales ou avec des chiffres d'un autre alphabet : accepté, comme « 999999,5 » malgré le maximum annoncé. Le passage reste borné au film.

Sur les fonctions touchées, 247 autres retraits ont été essayés. Un seul échappe aux tests : la borne d'un trentième de seconde, déjà citée.

## Rouge et vert

Depuis `film-chain`, `python3 -B -m unittest test_reecouter` à chaque révision :

| Révision | Contenu | Sortie |
|---|---|---|
| `c760fe1` | Rouge : tests des repères, sans correction | 13 tests, 21 échecs, aucune erreur |
| `e9122f0` | Vert : repères dans le rapport de recette | 13 tests, `OK` |
| `9192248` | Rouge du durcissement | 20 tests, 8 échecs, aucune erreur |
| `9577374` | Vert du durcissement | 20 tests, `OK` |
| `88bb7f0` | Commande de réécoute et ses tests | 51 tests, `OK` |
| `61faa7d` | Rouge de la reprise | 56 tests, 101 échecs, aucune erreur |
| `a78f58e` | Rouge : calage mesuré à l'échantillon près | 57 tests, 105 échecs, aucune erreur |
| `f77b75d` | Rouge : bornes des repères | 57 tests, 113 échecs dans 14 tests, aucune erreur |
| `0d6761c` | Vert de la reprise | 57 tests, `OK` |
| `4505ba8` | Rouge de la retouche finale | 61 tests, 40 échecs dans 10 tests, aucune erreur |
| `0808f71` | Vert de la retouche finale | 61 tests, `OK` |
| `fd7844a` | Raison d'un instant hors de l'extrait, tenue par un test | 61 tests, `OK` |

À `4505ba8`, `test_controler_narration` ajoute 3 échecs dans 1 test.

La commande est nouvelle : elle n'a pas de rouge avant elle. Les retraits de contrôles qui doivent faire échouer ses tests sont déclarés dans `mutants_outils.py`.

Suites complètes, par `python3 -B -m unittest` :

| Révision | Tests | Sautés | Résultat |
|---|---:|---:|---|
| `588b613`, départ | 534 | 16 | `OK` |
| `88bb7f0`, première version | 585 | 16 | `OK` |
| `0d6761c`, reprise, sans les trois `RealSynthesisTests` | 588 | 16 | `OK` |
| `fd7844a`, retouche finale, sans les trois `RealSynthesisTests` | 592 | 16 | `OK` |

Le dernier total vaut 534 tests de départ, plus les 61 de `test_reecouter.py`, moins les trois essais de vraie synthèse écartés. Les sautés demandent Playwright (13) ou HyperFrames 0.8.33 dans le cache npm (3). Le commit qui suit `fd7844a` ne change que ce rapport et le README.

## Rejouer l'essai de l'issue

La phrase commence à 12 s et l'écart est à 1,25 s de l'extrait. La mire porte un son dont la hauteur monte avec le temps : elle dit de quel instant du film vient ce qu'on entend, sans passer par l'outil. Une seconde mire a perdu ses paquets son de 12,3 à 12,9 s.

La même commande se lance aux deux révisions. `c760fe1` est le commit des tests, sans la correction.

```bash
RACINE="$(git rev-parse --show-toplevel)"
ATELIER="$(mktemp -d)"
cat > "$ATELIER/essai.py" <<'PY'
import contextlib, io, json, sys, tempfile
from pathlib import Path
from unittest import mock
sys.path.insert(0, ".")
import recette, test_reecouter as t

dossier = Path(tempfile.mkdtemp())
sain, troue = dossier / "sain.mp4", dossier / "troue.mp4"
t.mire(sain)
t.ffmpeg("-i", sain, "-c", "copy", "-bsf:a", "noise=drop='between(pts*tb,12.3,12.9)'", troue)
lus = []
def ecouter(_moteur, audio, _modele, _ecoutes):
    lus.append(round(t.heure_du_film(audio, 1.25), 2))
    return t.dit("Sylvie arrive maintenant", 1.25, 1.75, 2.25)
for film in (sain, troue):
    fiche = {"film": {"output_ref": film.name}, "scenes": [t.phrase("s3", 12, 3, "Marie arrive maintenant.")]}
    with mock.patch.object(recette.controler_narration, "ecouter", ecouter), contextlib.redirect_stderr(io.StringIO()):
        rendu = recette.parole(fiche, dossier, "http://127.0.0.1:1")
    print(film.name, ": son du film à 1,25 s de l'extrait :", lus[-1], "s")
    print(json.dumps(rendu, ensure_ascii=False))
PY
for REV in c760fe1 HEAD; do
  mkdir "$ATELIER/$REV"
  git -C "$RACINE" archive "$REV" experiments/2026-11-23-macbook-pro/film-chain | tar -x -C "$ATELIER/$REV"
  (cd "$ATELIER/$REV/experiments/2026-11-23-macbook-pro/film-chain" && python3 -B "$ATELIER/essai.py")
done
```

- **Avant, les deux films** : `["s3 : prévu « marie », entendu « sylvie »"]`. Ni instant, ni niveau.
- **Après, les deux films** : l'entrée montrée plus haut, `instant_film_s` à 13,25, avec l'empreinte propre à chaque film. Ces empreintes dépendent de la version de FFmpeg qui fabrique la mire.
- **Film troué, avant** : 1,25 s de l'extrait faisait entendre le film à 13,85 s. Ajouter 12 à l'instant de l'extrait n'aurait donc pas suffi : le repère aurait été faux de 0,6 s.
- **Film troué, après** : 1,25 s de l'extrait fait entendre le film à 13,25 s.

L'extrait est maintenant calé sur l'horloge du film par le filtre `aresample` de FFmpeg, réglé pour combler tout trou de plus d'un millième de seconde. C'est le seul changement de ce que le moteur d'écoute reçoit.

## Effet du calage sur les films présents

Mesuré sur les films de la copie de travail dont le MP4 est présent ; les médias ne sont pas dans Git. Depuis `film-chain` :

```bash
python3 -B - <<'PY'
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, ".")
import recette
films = phrases = identiques = 0
with tempfile.TemporaryDirectory() as t:
    entier, avant, apres = (Path(t, n) for n in ("entier.wav", "avant.wav", "apres.wav"))
    for p in sorted(Path("..").rglob("provenance-manifest.json")):
        fiche = json.loads(p.read_bytes())
        video = (p.parent / fiche.get("film", {}).get("output_ref", "absent")).resolve()
        if not video.is_file():
            continue
        films += 1
        assert recette.sans_repere(video) == "", p
        for s in fiche["scenes"]:
            debut, duree = (str(s["narration"][c]) for c in ("start_s", "duration_s"))
            recette.ffmpeg("-y", "-ss", debut, "-i", str(video), "-t", duree, "-vn", "-ac", "1", str(avant))
            recette.extrait_son(video, debut, duree, apres, "-ac", "1", "-y")
            phrases += 1
            if avant.read_bytes() == apres.read_bytes():
                identiques += 1
                continue
            recette.ffmpeg("-y", "-i", str(video), "-vn", "-ac", "1", str(entier))
            for nom, wav in (("avant", avant), ("après", apres)):
                # Place du même morceau dans le film lu en entier, en échantillons de deux octets.
                place = entier.read_bytes().find(wav.read_bytes()[20078:30078]) - 20078
                print(p.parent.name, s["scene_id"], nom, place // 2 - round(float(debut) * 48000))
print(films, "films,", phrases, "phrases,", identiques, "extraits identiques")
PY
```

```text
essai-builder-deplacer annuler avant 256
essai-builder-deplacer annuler après 0
47 films, 235 phrases, 234 extraits identiques
```

- **Aucun de ces 47 films n'est privé de repère** par les nouvelles conditions : une seule piste son, départ à zéro, MP4.
- **234 extraits sur 235 sont identiques à l'octet.** Le dernier commençait 256 échantillons trop tard, soit 5,3 ms ; il commence maintenant à l'instant demandé.
- **Le réglage de la reprise ne change aucun des 235 extraits** par rapport au premier calage, à l'octet près. Aucun de ces films n'a de trou dans sa piste son.

## Essais

« Avant » est l'état à `588b613` : la recette ne garde que la scène et les deux textes, et aucune commande de réécoute n'existe. Chaque ligne « après » est tenue par le test cité, dans `test_reecouter.py`.

| Cas | Avant | Après | Test |
|---|---|---|---|
| Phrase à 12 s, écart à 1,25 s | Ni instant ni niveau | Repère à 13,25 s, vérifié dans le son | `test_alert_keeps_what_finds_it_in_the_film` |
| Ce passage demandé avec 5 s de contexte | Recherche à la main | Joué de 8,25 s à la fin du film, 16 s | `test_asked_alert_is_played_with_its_context` |
| Mot absent, fin absente, phrase absente | Instant perdu | Repère dit « estimé » | `test_missing_word_has_an_estimated_place` |
| Alertes au début et à la fin du film | Instant perdu | Repères à 0 et à 15,9 s | `test_alerts_at_both_ends_and_at_the_same_instant` |
| Ces deux alertes jouées avec 1 s de contexte | Recherche à la main | Joué de 0 à 1 s, puis de 14,9 à 16 s | `test_alerts_at_both_ends_of_the_film_are_played` |
| Contexte plus long que le film | Sans objet | Film joué en entier, sans dépasser | `test_context_is_bounded_by_the_film` |
| Alerte répétée six fois | Six lignes sans place | Six numéros, six passages | `test_repeated_alert_gives_each_of_its_places` |
| Deux alertes au même instant | Instant perdu | Deux identifiants, deux décisions | `test_alerts_at_the_same_instant_keep_their_own_decisions` |
| Aucune alerte | `PASS` | `PASS`, liste vide, « Aucune alerte » | `test_no_alert_differs_from_no_measure` |
| Moteur absent, écoute non demandée | `UNVERIFIED` | `UNVERIFIED`, `null`, code 2 à la réécoute | `test_absent_measure_is_not_an_absence_of_alert` |
| Film absent | `UNVERIFIED` | `UNVERIFIED`, `null` ; refus, code 1 à la réécoute | `test_no_alert_differs_from_no_measure`, `test_film_or_sheet_that_cannot_be_read_is_refused` |
| Place impossible à écrire, disque plein par exemple | Sans objet | Refus, rien n'est joué | `test_place_that_cannot_be_kept_stops_before_the_sound` |
| Film remplacé après des décisions | Sans objet | Ancien rapport refusé ; après une nouvelle recette, carnet neuf et mention du carnet laissé de côté | `test_replaced_film_does_not_inherit_decisions` |
| Film changé pendant l'écoute de la recette, ou avant elle | Alertes d'un autre fichier que l'empreinte | `UNVERIFIED`, aucune alerte datée | `test_film_changed_while_it_is_heard_is_not_dated`, `test_film_changed_before_it_is_heard_is_not_dated` |
| Instant infini rendu par le moteur | Recette arrêtée sans rapport | `UNVERIFIED`, rapport écrit | `test_infinite_instant_does_not_lose_the_report` |
| Demi-caractère Unicode dans la fiche | Recette arrêtée sans rapport | `UNVERIFIED`, rapport écrit | `test_text_that_cannot_be_written_does_not_lose_the_report` |
| Une phrase non mesurée : film sans son, ou écart sans instant | `UNVERIFIED` | `UNVERIFIED`, `null` pour tout le film, raison dite | `test_one_unmeasured_sentence_leaves_the_whole_film_unmeasured` |
| Forme du fichier illisible par ffprobe | Instant perdu | Repère impossible, alerte gardée | `test_unreadable_shape_of_the_file_keeps_the_alert` |
| Instant hors de l'extrait, puis à son bord | Instant perdu | Repère impossible, puis repère juste | `test_instant_outside_the_extract_gives_no_place` |
| Film changé pendant la préparation du passage | Sans objet | Refus, rien n'est joué | `test_film_changed_during_the_extraction_is_not_played` |
| Interruption pendant l'écoute | Sans objet | Place gardée avant la lecture, reprise à la même alerte | `test_review_resumes_where_it_stopped` |
| Recette rejouée sur le même film | Aucun identifiant | Mêmes identifiants, même avec une alerte de plus | `test_identifier_survives_another_run` |
| Même film, phrase déplacée dans la fiche ou niveau changé | Sans objet | Décision non reprise, et dite | `test_alert_changed_by_another_run_is_to_be_decided_again` |
| Rapport d'avant ce correctif, rapport d'un autre film | Sans objet | Code 2 et raison ; code 1 et raison | `test_report_that_says_nothing_of_this_film_is_not_used` |
| Carnet tronqué, ou copié depuis un autre film sous le nom attendu | Sans objet | Refus, fichier laissé tel quel | `test_damaged_notebook_is_refused_and_left_alone`, `test_notebook_of_another_film_is_refused_under_this_name` |
| Une seule entrée abîmée, dans le rapport ou le carnet | Sans objet | Rapport `UNVERIFIED`, carnet refusé, fichiers laissés tels quels | `test_one_damaged_alert_makes_the_report_unverified`, `test_one_damaged_entry_refuses_the_whole_notebook` |
| Trou ou retard de la piste son | Extrait décalé du film | Repère et passage justes | `test_gap_in_the_sound_does_not_move_the_place`, `test_gap_or_late_sound_still_plays_the_right_passage` |
| Deux pistes son, départ décalé, liste de lecture nommée en `.mp4` | Instant perdu | Repère impossible, alerte gardée `UNVERIFIED` | `test_film_whose_sound_or_start_is_ambiguous_gives_no_place` |
| Nom de film avec `%d`, accolades, accent, espaces | Instant perdu | Repère juste | `test_unusual_file_name_is_heard_in_the_right_place` |

## Limites

Ce que les outils laissent passer :

- **Justesse du moteur d'écoute.** L'instant d'un mot est celui que le moteur donne. Un moteur qui se trompe déplace le repère sans que rien ne le signale. Le contexte par défaut, cinq secondes de chaque côté, est là pour cela.
- **Trous de la piste son.** Ils sont comblés à leur place. Il peut rester un décalage d'un millième de seconde, sous le seuil du réglage.
- **Départ du film.** Un décalage d'une image au plus, soit un trentième de seconde, est admis et s'ajoute au repère.
- **Phrase sans son dans le film.** Une phrase que la fiche place après la fin du son, ou du film, garde un repère `estimé` au début prévu : 40 s dans un film de 16 s, par exemple. L'écoute est alors refusée, `UNVERIFIED`.
- **Écart plus long que le contexte.** Le passage va aussi loin après le début de l'écart qu'avant : la suite peut manquer. Si le son du film s'arrête juste après le repère, le passage joué s'arrête là aussi, et ses bornes sont affichées.
- **Écarts des deux modèles qui se touchent.** Le contrôleur ne garde que celui du premier modèle. Celui du second disparaît, même sur un autre mot et même sur un nombre : un cas est rejoué plus bas. L'étude nº 125 en décrit la cause ; ce n'est pas corrigé ici.
- **Un des deux modèles n'entend rien.** Si l'autre redit la phrase prévue, l'écart n'est vu que par un modèle : la parole passe, sauf si la phrase contient un nombre. C'est la règle du contrôleur, inchangée.
- **Résultat interne du contrôleur falsifié.** La recette vérifie que les phrases se suivent, pas le reste. Une liste d'écarts vidée, même quand la liste des modèles est vide aussi, ou un niveau inconnu, « confirmé » à la place de `confirme`, donnent `PASS` et « Aucune alerte ». Ce résultat ne quitte pas le programme : il faudrait en modifier le code.
- **Rapport dont un autre contrôle a échoué.** La réécoute ne lit que le contrôle `parole`. Un rapport récrit avec `decodage` à `FAIL`, `parole` à `PASS` et une liste vide donne « Aucune alerte », alors que la recette n'écoute jamais un film qui ne se décode pas.
- **Fiche corrigée après la recette, sur le même MP4.** Les alertes restent celles du rapport, et l'outil ne le dit pas. Il faut repasser la recette.
- **Écoute réelle.** L'accord demande que `afplay` ait fini sans erreur. Un son coupé ou un casque débranché ne se voit pas.
- **Fichiers récrits à la main.** Un rapport ou un carnet sans contradiction, avec la bonne empreinte, est cru : rien n'est signé. Exemple : dans une phrase qui n'a qu'une alerte, l'instant du film changé de 6 s à 1,5 s fait jouer le passage à 1,5 s, et l'accord est possible. Un carnet effacé emporte ses décisions. Un carnet recopié sous un autre nom, comme `reecoute-copie.json`, n'est ni lu ni annoncé.
- **Débuts d'une même phrase écartés de moins de 2 ms.** Dans un rapport récrit avec plus de trois décimales, 12,49951 s et 13,25149 s pour des instants relatifs de 0,5 s et 1,25 s sont acceptés : chaque début est arrondi au millième avant d'être comparé. La recette n'écrit que trois décimales.
- **Cache du contrôleur lancé seul.** Avec `--ecoutes`, `controler_narration.py` relit une écoute gardée sans vérifier le type de `words` : `{}` ou `""` pour un modèle donne `PASS` si l'autre est conforme. Ce défaut existait déjà, et la recette n'emploie pas ce cache.
- **Fiche à clé répétée.** Une clé écrite deux fois dans `provenance-manifest.json`, même dans une partie inutilisée, fait maintenant refuser la réécoute, avec le conseil de rétablir la fiche.
- **Film remplacé puis remis à l'identique** pendant une même commande : non vu. Deux commandes lancées au même instant sur un film : la dernière écriture l'emporte.
- **Sortie réglée pour ne pas écrire les accents** (`PYTHONIOENCODING=ascii`). Une commande déjà faite dit « Refus » : la liste, lue autrement, montre ce qui est noté.

Le cas des écarts qui se touchent, depuis `film-chain` :

```bash
python3 -B - <<'PY'
import controler_narration as c
prevu = c.mots("Marie prend trois pommes")
entendus = ("Sylvie prend trois pommes", "Marie vend sept pommes")
print(c.classer([c.comparer(prevu, [(mot, 0.0) for mot in c.mots(e)]) for e in entendus]))
PY
```

```text
[{'instant_s': 0.0, 'niveau': 'incertain', 'prevu': 'marie', 'entendu': 'sylvie', 'position': 0}]
```

Ni « vend » ni « sept » n'y figurent : la recette ne peut pas les lister. Dans `controler_narration.py`, ce correctif n'ajoute que deux refus : un instant booléen, et des mots entendus qui ne forment pas une liste.

Ce qui reste `UNVERIFIED` alors que le film peut être bon :

- plusieurs pistes son, départ à plus d'une image de zéro, autre format que MP4 ou MOV : l'alerte est listée, ne se joue pas et ne peut pas être acceptée ;
- un seul extrait illisible, un seul écart dont le moteur ne donne pas l'instant, une réponse du moteur mal formée, ou un nom de scène que UTF-8 ne sait pas écrire : la parole de tout le film n'est pas mesurée, `alertes_parole` vaut `null` et le contrôle `parole` donne la raison ;
- sur le même film, le moteur date le même écart autrement : la décision est à reprendre ;
- une seule alerte abîmée, une clé répétée ou un contrôle `parole` retouché : tout le rapport est refusé, il faut repasser la recette.

Une seule entrée abîmée dans le carnet bloque aussi toutes ses décisions, code 1. Pour repartir d'un carnet neuf, le renommer ; les décisions qu'il porte sont alors à reprendre.

## Ce qui reste `UNVERIFIED`

- **Tout usage avec VoiceOver** : ordre de lecture, voix de VoiceOver par-dessus le passage, prononciation des nombres et des niveaux, temps nécessaire, autonomie.
- **Le son réel de `afplay`** : les tests passent par un faux lecteur.
- **Les alertes d'un vrai moteur** sur un film livré : les réponses d'écoute de ces essais sont fabriquées.

## Protocole VoiceOver

Durée prévue : aucune, elle est à relever. Matériel : ce Mac, VoiceOver, un casque ou les haut-parleurs, l'interface `cohere-transcribe-ui` ouverte par `server.py --full`.

### Préparation

Depuis `film-chain`. La commande copie un film et remplace, dans la fiche de la copie, un mot par « girafe » dans trois phrases tirées au sort. Le film ne dit pas « girafe » : trois écarts sont donc attendus, à des places inconnues. D'autres alertes peuvent s'y ajouter. L'original n'est pas touché.

```bash
export COPIE="$TMPDIR/essai-133/film"
mkdir "$TMPDIR/essai-133" && cp -RL ../ff47-film-fenetres-modales "$COPIE"
python3 - "$COPIE/provenance-manifest.json" <<'PY'
import json, random, sys
chemin = sys.argv[1]
fiche = json.load(open(chemin))
for scene in random.sample(fiche["scenes"], 3):
    mots = scene["narration"]["text"].split()
    mots[random.randrange(1, len(mots) - 1)] = "girafe"
    scene["narration"]["text"] = " ".join(mots)
json.dump(fiche, open(chemin, "w"), ensure_ascii=False)
PY
python3 recette.py "$COPIE" --rapport "$COPIE/recette.json" --ecouter
```

La recette dit `FAIL` pour la fiche et la synthèse : c'est normal, le texte de la copie a été changé. Cette préparation a été essayée à blanc avec un faux moteur ; elle a donné trois alertes.

### Déroulé, sans regarder l'écran

1. **Lister** : `python3 reecouter.py "$COPIE" "$COPIE/recette.json"`. Dire combien il y a d'alertes et à quel instant est la première où « girafe » est prévu.
2. **Écouter** cette alerte : même commande, suivie de `ecouter` et de son numéro. Redire la phrase entendue et le mot prononcé là où « girafe » était prévu.
3. **Décider** : `decider`, le numéro, puis `accepter`.
4. **Interrompre** : lancer `ecouter` avec le numéro de l'alerte suivante, puis Contrôle + C pendant la lecture. Fermer le terminal. En ouvrir un autre, revenir dans `film-chain`, recopier la ligne `export` et lancer `ecouter` sans numéro. Dire quelle alerte est jouée.
5. **Changer de film** : `printf x >> "$COPIE/media/fenetres-modales.mp4"`, puis lister de nouveau. Dire ce que l'outil répond.

### À relever

- Pour chaque étape : réussie ou non, temps, commandes retapées, aide demandée, regard porté sur l'écran.
- VoiceOver a-t-il parlé pendant le passage, et cela a-t-il gêné l'écoute ?
- Les lignes sont-elles comprises à la première lecture : instant, niveau, décision ?
- Le passage joué est-il le bon ? Comparer la phrase redite à celle du film, dans `transcript.txt` de l'original, à l'instant annoncé dans `captions.srt`.
- Cinq secondes de contexte : trop, assez, pas assez ?

**Réussite** : étapes 1 à 4 sans aide ni regard, bon passage à l'étape 2, même alerte à l'étape 4, refus compris à l'étape 5. Tout autre résultat se note tel quel. Effacer ensuite la copie : `rm -r "$TMPDIR/essai-133"`.

## Choix faits, à confirmer

- **Accepter demande d'avoir écouté.** L'issue veut garder `UNVERIFIED` si l'écoute indispensable manque : un accord sans écoute est refusé. « Demander une correction » et « à revoir » restent possibles sans écouter.
- **Un carnet par fichier de film.** Une nouvelle version ne touche pas aux décisions de l'ancienne, qui servent encore si l'ancien fichier revient.
- **Une commande par geste, sans menu.** Chaque ligne se rappelle dans l'historique du terminal. Un mode interactif, avec une invite et des mots courts, serait à décider après l'essai.
