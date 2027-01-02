# Plusieurs prises d'une phrase inchangée

Travail sur l'[issue nº 135](https://github.com/Alexmacapple/frameforge/issues/135), parti de la révision `20f24f8`. Premier tour : tests rouges `d049ade` et `2ed3d2c`, code `369cc8e`. Une vérification indépendante l'a refusé : des entrées abîmées passaient encore. Second tour : tests rouges `ddb6853`, code `9bde0fe`, refusé à son tour pour trois entrées. Troisième tour : tests rouges `082c18c`, code `53010ee`. Ce rapport décrit `53010ee` ; les défauts des deux premiers tours sont dans « Reprise après vérification ».

Trois sortes d'affirmations sont séparées : les faits observés, avec leur commande ou leur test ; les déductions, annoncées comme telles ; ce qui reste `UNVERIFIED`.

## Résultat

- Une phrase inchangée d'un brouillon peut être redite une à trois fois, sans toucher au texte ni au lexique. L'original reste dans le film pendant tout l'essai.
- Seule la commande `garder` change le film. Elle pose une prise ou remet l'original, vérifié par empreinte.
- Aucun vrai moteur n'a parlé et aucun son n'a été écouté. Rien ne prouve encore que trois prises donnent trois interprétations : c'est `UNVERIFIED`, et le protocole plus bas sert à le savoir.

## Défaut reproduit

L'essai de l'issue, rejoué à `20f24f8` sur le Mac Studio, Python 3.12.14. Le script est en annexe.

```text
phrase inchangée, --corriger : rien_a_corriger
prises.py : absent
```

À `9bde0fe`, le même script, avec un faux moteur qui rend toujours le même son :

```text
phrase inchangée, --corriger : rien_a_corriger
Essai en cours sur voice1.wav : Bonjour.
Original : 1,000 s, graine 0, empreinte 56d4af65.
Prise 1 : 1,000 s, graine 357502, empreinte 56d4af65. Même son que : original.
Prise 2 : 1,000 s, graine 423460, empreinte 56d4af65. Même son que : original.
Toutes les prises sont identiques à l'original : ces graines n'ont rien changé à cette phrase.
Dans le film : original.
```

Les graines sont tirées au hasard, de 1 à 999 999 : elles changent d'un passage à l'autre, sans que rien n'interdise d'en retomber sur une. `--corriger` répond comme avant.

## Parcours

1. **Demander.** La commande de la voix du film, avec `--prises CIBLE`, et `--nombre 1` ou `--nombre 2` pour moins de trois prises. La cible est l'identifiant de la scène ou le nom du clip.
2. **Lire la liste.** `python3 prises.py FILM` : une ligne par son, avec durée, graine et empreinte, puis le son qui est dans le film.
3. **Écouter.** `ecouter CIBLE 2`, puis `ecouter CIBLE 2 --voisines`.
4. **Choisir.** `garder CIBLE 2`, ou `garder CIBLE original`, autant de fois que voulu.
5. **Contrôler.** `place_cues.py`, `build_from_fiche.py`, `check_manifest.py`, `controler_narration.py` : la commande `garder` les rappelle, elle ne les lance pas.
6. **Finir ou abandonner.** `clore CIBLE`. L'essai est rangé, pas effacé.

Le mode d'emploi est dans le README de `film-chain`, section « Essayer d'autres prises d'une phrase inchangée ».

## Choix faits

- **Ce qui change d'une prise à l'autre : la graine, et rien d'autre.** C'est le seul réglage commun aux trois voix qui ne change ni la voix ni le débit demandés. Aucun réglage d'intonation n'est promis.
- **Graine tirée au hasard, notée dans l'entrée du clip.** Un essai ne contient jamais deux fois la même, celle d'une prise gardée devenue l'original comprise : si le tirage retombe dessus, la demande est refusée en entier et il suffit de redemander. Un nouvel essai tire de nouveau, sans exclure les graines des essais clos. Le contrôle des réglages de l'issue nº 134 la lit déjà à cet endroit.
- **Prises hors du rapport de voix**, dans `local/prises/`, que Git ignore (`.gitignore`, ligne 24). Dans le rapport, une entrée en trop rendrait le film `UNVERIFIED`.
- **Aucun état « choisi » enregistré.** Le son en place se déduit du clip, du rapport et des fichiers intacts de l'essai. Il n'est nommé que si les trois s'accordent ; sinon la liste dit qu'aucun son n'est sûr ou qu'aucun choix n'est possible.
- **Une seule définition de ce qu'est un essai**, dans `valid` et `heard`, appliquée avant le dépôt puis à chaque ouverture : description possible, clip demandé, graines différentes, empreinte, au moins un échantillon décodé par FFmpeg, durée à 20 ms près en millisecondes entières. Ce qui se contredit est refusé en bloc, sans chercher quelle moitié est juste.
- **Dépôt existant.** `garder` passe par `replace_files`, qui met déjà de côté les anciens fichiers dans `local/voix-remplacees/`.
- **Contrôles de `--corriger` extraits, pas recopiés**, dans `draft_clips` et `still_says`.
- **Rien n'est effacé.** Les prises abandonnées vont dans `local/prises-closes/`, à vider à la main.

## Essais

Faux moteurs, sur un brouillon de trois phrases d'une seconde. Les tests sont dans `test_prises.py`.

**Avant, à `20f24f8`** : aucune de ces situations ne peut se présenter. Sur un brouillon, une phrase inchangée répond `rien_a_corriger`, et aucune commande ne permet de demander, d'écouter ou de garder une prise. Les 43 tests du premier tour échouent à `2ed3d2c`, sur l'absence du parcours : ce rouge ne reproduit pas chaque défaut un par un. Ceux de `ddb6853` et de `082c18c` le font.

**Après** :

| Situation | Résultat à `53010ee` | Test |
| --- | --- | --- |
| Phrase inchangée, trois voix | Trois prises, film intact, trois graines différentes | `test_unchanged_sentence_gets_three_takes_and_keeps_its_sound` |
| Prise plus longue que le créneau | Acceptée ; écart annoncé | `test_chosen_take_replaces_only_its_clip` |
| Prise plus courte que le créneau | Acceptée ; écart annoncé | `test_take_that_lies_about_its_length_is_not_deposited` |
| Prise identique à l'original ou à une autre | Signalée sur sa ligne | `test_identical_takes_are_named` |
| Mêmes échantillons dans un autre fichier | Signalée de même ; l'empreinte du fichier reste celle du rapport | `test_same_samples_in_another_file_are_the_same_sound` |
| Toutes identiques | Dit que ces graines n'ont rien changé | les deux mêmes tests |
| Cible par scène ou par clip | Même phrase | `test_target_is_a_scene_or_a_clip_written_exactly` |
| Cible ambiguë ou inconnue | Refus avant la voix, avec la liste des choix | `test_ambiguous_target_is_refused_before_any_sound` |
| Plus de trois prises | Refus, code 2 au clavier | `test_more_than_three_takes_are_refused` |
| Panne ou Ctrl-C pendant que la voix parle | Rien n'est déposé | `test_failure_or_interruption_leaves_no_take` |
| Son absent, illisible, vidéo sans piste audio, ou piste audio sans aucun échantillon | Rien n'est déposé | `test_take_without_a_readable_sound_is_refused` |
| Durée annoncée nulle, `NaN`, infinie, ou à 21 ms du fichier | Rien n'est déposé ; à 20 ms, dans les deux sens, la prise est acceptée | `test_take_that_lies_about_its_length_is_not_deposited` |
| Original mal décrit par le rapport | Refus avant la voix | `test_original_that_contradicts_its_description_gives_no_take` |
| Original de 15 ms annoncé à 0 s, donc dans la tolérance | Refus avant la voix | `test_original_shorter_than_the_tolerance_still_needs_its_length` |
| Essai qui se contredit pendant son écriture | Rien n'est déposé | `test_trial_damaged_while_it_is_written_is_never_deposited` |
| Deuxième demande pendant un essai | Refus ; une autre phrase reste possible | `test_second_request_waits_for_the_first_to_be_closed` |
| Clip remplacé pendant le chargement du moteur, ou essai arrivé pendant que la voix parle | Refus, rien d'écrasé | `test_film_changed_while_the_voice_speaks_is_left_alone` |
| Clip remplacé pendant que la voix parle | Essai déposé ; aucun choix ne touche au nouveau clip | même test |
| Choix d'une prise, clips sans lien entre eux | Seuls le clip et son entrée changent ; anciens mis de côté | `test_chosen_take_replaces_only_its_clip` |
| Prise 1, puis 3, puis 2, puis original | Film identique à l'octet au départ | `test_original_comes_back_to_the_byte` |
| De même, rapport de voix remis en forme par un autre outil | Clip identique à l'octet ; rapport de même contenu, mais réécrit dans notre mise en forme | `test_unusual_clip_name_goes_through_the_whole_path` |
| Numéro de prise absent, ou choix oublié | Refus | `test_choice_is_always_explicit_and_exists` |
| Film rendu, relu, approuvé ou retiré | Refus à la demande et au choix | `test_wrong_state_between_the_request_and_the_choice_is_refused` |
| Fiche qui cite un accord sans statut | Refus à la demande et au choix ; `--corriger` inchangé | même test, et `test_agreement_without_a_status_does_not_stop_a_correction` |
| Prise humaine posée à la main ou annoncée par la fiche | Refus à la demande et au choix | même test |
| Texte, lexique ou voix changés entre la demande et le choix | Refus | même test |
| Voix humaine ou autre réglage annoncés par la fiche, clip absent ou remplacé par une autre prise | Refus au choix | même test |
| Clip visé ou voisin qui est un lien, ou même fichier pour deux phrases | Refus à la demande et au choix | même test |
| Clé écrite deux fois, clip décrit deux fois, fiche tronquée | Refus | même test |
| `essai.json` incomplet ou contradictoire, 53 cas | Refus en bloc, à l'écoute comme au choix ; `clore` reste possible. Une exception : si seuls les réglages de l'essai nomment une autre voix que le film, ses sons s'écoutent, mais aucun ne se garde | `test_contradictory_trial_is_refused_as_a_whole` |
| Entrées d'`essai.json` retirées, doublées ou échangées | Aucun son ne prend le nom d'un autre | `test_sound_is_never_given_the_name_of_another` |
| Fichier d'une prise abîmé, autre son dans le film | Elle seule est refusée ; l'original revient | `test_take_changed_on_the_disk_is_refused_alone` |
| Fichier abîmé ou absent pour la prise qui est dans le film | Tout choix refusé jusqu'à ce que l'auteur la sorte du film ; ensuite l'original revient | `test_sound_is_never_given_the_name_of_another` |
| Prise humaine dont l'empreinte n'est recopiée que dans `essai.json` | Protégée | `test_unknown_sound_described_by_a_changed_trial_is_protected` |
| Son changé pendant sa copie | Refus, film inchangé | `test_sound_changed_while_it_is_copied_is_never_deposited` |
| Abandon | Film inchangé, essai rangé entier | `test_closing_changes_nothing_in_the_film_and_erases_nothing` |
| `clore` avec un essai illisible | Accepté si le clip est celui du rapport ; sinon refus, avec la réparation | `test_unreadable_trial_closes_only_if_the_clip_is_the_reported_one` |
| Phrase retirée de la fiche pendant un essai | Essai annoncé comme orphelin, avec son dossier | `test_trial_of_a_sentence_that_left_the_fiche_is_told` |
| Deux `--prises` dans une commande, même identiques | Refus, code 2 | `test_command_line_of_each_voice_asks_for_takes` |
| `--corriger` sur une autre phrase | La prise gardée et sa graine restent | `test_correction_and_kept_take_live_together` |
| Terminal sans accents | La commande faite rend 0 | `test_terminal_without_accents_does_not_turn_a_choice_into_a_failure` |

## Points d'interruption

Les tests arrêtent la commande avant chacune de ses écritures, telles que Python les annonce à ses crochets d'audit : ouverture en écriture, création, lien, renommage, suppression, lancement d'un programme. Aucun point n'est choisi à la main. L'écriture faite par un programme lancé, FFmpeg par exemple, n'est pas découpée.

Comptes relevés à `9bde0fe` avec ces mêmes crochets, par les scripts de la vérification indépendante : 114 arrêts, un seul par passage. Il y a plus de points qu'au premier tour, car chaque son est maintenant décodé par FFmpeg.

| Commande | Arrêt | Points | États trouvés |
| --- | --- | --- | --- |
| Demande de deux prises | Processus tué | 23 | Film inchangé à chaque fois ; essai absent 16 fois, entier 7 fois |
| Demande de deux prises | Ctrl-C | 23 | Les mêmes, code 1 |
| Demande de deux prises | Erreur de disque | 23 | Film inchangé ; essai absent 15 fois, entier 8 fois, dont 2 avec code 0 |
| `garder` | Processus tué | 12 | Ancien état 9 fois, inachevé 2 fois, nouvel état 1 fois |
| `garder` | Ctrl-C | 12 | Ancien état 11 fois, nouvel état 1 fois ; code 1 |
| `garder` | Erreur de disque | 12 | Ancien état 10 fois avec code 1 ; choix fait 2 fois avec code 0 |
| `clore` | Les trois | 3 | Film inchangé ; essai entier, rangé une fois avec code 0 après une erreur de disque |

**État inachevé** : le nouveau clip est posé, le rapport décrit encore l'ancien. La recette le voit (« clip remplacé depuis la voix »), la liste dit « Aucun son sûr dans le film ». `clore` refuse, même si l'essai est devenu illisible, si la fiche est approuvée entre-temps ou si le clip manque. L'original est dans l'essai à chaque point.

Deux sorties, éprouvées toutes les deux :

- relancer `garder`, avec la prise pour achever, avec `original` pour annuler ;
- si `garder` refuse, recopier sur le clip le son que décrit le rapport, puis `clore`.

**Erreur de disque qui dure** : si elle touche aussi la remise en place, `garder` rend 1 et laisse ce même état inachevé. Essayé dans `test_disk_failure_that_lasts_is_told_and_repaired_by_a_new_choice` ; la même réparation suffit quand le disque répond de nouveau.

## Après le choix

Essai complet dans `test_longer_take_moves_the_cues_and_names_the_gesture_left_behind`, avec les outils existants et une prise de 2 secondes à la place d'une :

1. Juste après `garder`, `check_manifest.py` rend `FAIL` à `measured_audio` : `voice2.wav : durée réelle 2.000 s, créneau 1.0 s`.
2. Après `place_cues.py` et `build_from_fiche.py`, la troisième phrase passe de 6,2 à 7,2 s. Les contrôles `timeline`, `texts`, `captions`, `composition` et `measured_audio` sont `PASS`.
3. La capture n'a pas bougé : `gestures` rend `FAIL`, `scene-3 : résultat à 6.9 s, hors du sous-titre qui l'annonce`. C'est à l'auteur de trancher.
4. Retour à l'original, mêmes outils : tous les fichiers du film sont identiques à l'octet à ceux d'avant.

Si la fiche porte `voice_settings`, la recette rend `FAIL` sur la graine, `seed attendu 20261123, lu …`, jusqu'à ce que l'auteur la change dans la fiche. Si la fiche ne porte pas de graine, elle rend `UNVERIFIED`. `garder` l'annonce, aucun outil ne l'écrit.

La transcription réelle par `controler_narration.py` n'a pas été lancée sur une prise : elle demande un moteur d'écoute.

## Reprise après vérification

### Première vérification

Chaque défaut ci-dessous a été reproduit sur `369cc8e` par la vérification indépendante. Il a son test, rouge à `ddb6853` et vert à `9bde0fe`.

| Entrée abîmée | À `369cc8e` | À `9bde0fe` |
| --- | --- | --- |
| `"spoken": null` sur une prise | Gardée, puis retour à l'original refusé | Refus en bloc |
| Graine `-7`, `1000000`, ou égale à une autre de l'essai | Gardée ; la liste pouvait nommer une autre prise | Refus en bloc |
| Moteur qui annonce `NaN` ou 1,8 s pour 0,8 s | Essai déposé, puis illisible ou refusé au choix | Rien n'est déposé |
| Écart d'exactement 20 ms | Refusé ou accepté selon le sens | Accepté dans les deux sens |
| Vidéo sans piste audio, nommée `prise-1.wav` | Gardée | Refusée à la demande et à l'ouverture |
| Original décrit avec `"seed": false`, `"duration_s": -17` | Ces valeurs revenaient dans le rapport | Refus avant la voix, ou en bloc à l'ouverture |
| `voice1.wav`, lien vers `voice2.wav` | Le voisin changeait avec la prise | Refus |
| Voix humaine, `am_adam` ou débit 1,9 dans la fiche, clip mis de côté | Gardée | Refus |
| Prise humaine dont l'empreinte est recopiée sur une prise d'`essai.json` | Remplacée, ancien fichier mis de côté | Protégée |
| Choix interrompu, puis `essai.json` tronqué | `clore` rangeait l'essai, clip et rapport en désaccord | `clore` refuse et dit comment réparer |
| Accord cité sans statut | Accepté comme brouillon | Refus |
| Même son, commentaire différent dans le fichier | Présenté comme une autre prise | « Même son que » |
| `--prises scene-1 --prises scene-2` | La dernière cible l'emportait | Refus, code 2 |
| Phrase retirée de la fiche | Essai absent de la liste | Essai annoncé comme orphelin |

Une conséquence est plus stricte qu'avant : si le fichier de la prise en place est abîmé dans l'essai, il faut la sortir du film pour pouvoir revenir à l'original. Ce son est peut-être le dernier exemplaire.

`prises.py` passe de 469 à 528 lignes.

### Seconde vérification

Trois entrées passaient encore à `9bde0fe`. Chacune a son test, rouge à `082c18c` et vert à `53010ee`.

| Entrée abîmée | À `9bde0fe` | À `53010ee` |
| --- | --- | --- |
| `"spoken": null` sur tous les sons de l'essai | Jouée par `ecouter`, refusée par `garder` ; déposée si elle est écrite pendant la demande | Refus en bloc ; rien n'est déposé |
| `"audio_ref": "voice1.wav"` sur tous les sons de l'essai de `voice2.wav` | Jouée par `ecouter`, refusée par `garder` ; déposée si elle est écrite pendant la demande | Refus en bloc ; rien n'est déposé |
| Piste audio déclarée, aucun échantillon | Déposée et gardée | Refusée à la demande, à l'écoute et au choix |

La deuxième est une régression de `9bde0fe` : `e20125d` la refusait. Le contrôle avait été retiré comme inutile parce que `garder` refusait déjà plus loin ; `ecouter`, non.

Les contrôles de `e20125d` ont donc été relus ligne à ligne, puis comparés par l'exécution : 896 valeurs abîmées, une par une, dans l'essai, le rapport ou la fiche, avec `ecouter` et `garder`, sur la prise et sur l'original. `9bde0fe` acceptait 36 cas sur 3 584 que `e20125d` refusait, tous à l'écoute et sur tous les sons à la fois : le clip demandé, et un texte ou une prononciation en liste ou en objet. `53010ee` n'en accepte aucun. Ce relevé n'est pas rejouable depuis le dépôt et ne combine pas deux valeurs abîmées.

`prises.py` passe de 528 à 536 lignes.

## Limites

Ce que l'outil laisse passer :

- **Différence à l'oreille.** Deux empreintes différentes ne disent pas deux interprétations différentes.
- **Essai récrit à la main avec des valeurs plausibles.** `"seed": 42` sur une prise est cru. Une même prononciation fausse, `"spoken": "Faux."`, récrite sur tous les sons passe au dépôt et à l'écoute ; le choix la refuse.
- **Prise humaine décrite comme une synthèse.** Son empreinte recopiée dans le rapport, sans `voice_settings` qui l'annonce dans la fiche : les prises sont acceptées. Elle reste l'original de l'essai.
- **Film rendu que la fiche ne dit pas rendu.** `film.mp4` présent, `output_sha256` absent : c'est un brouillon, comme pour `--corriger`.
- **`--corriger` sur la phrase gardée.** Si son texte change, elle est redite avec la graine du film, et non celle de la prise. L'essai ouvert est alors à clore.
- **Graine déjà employée dans un essai clos** : le tirage ne relit pas `local/prises-closes/`. Une graine gardée dans un essai clos peut ressortir, et redonner la même prise si le moteur rend toujours le même son pour une graine.
- **Mot écrit deux fois dans `prononciation.json`** : `{"SIRET": "a", "SIRET": "b"}`, la dernière valeur l'emporte sans refus. C'est la lecture commune à `--corriger`, non modifiée ici.
- **Fichier qui entre dans le film pendant une commande** : pendant que la voix parle, l'essai est déposé, puis tout choix est refusé. Pendant que `garder` écrit : non protégé. Observé en déposant un son étranger par renommage : entré avant la mise de côté de l'ancien clip, il est remplacé et sa copie reste dans `local/voix-remplacees/` ; entré après, il est écrasé sans copie.
- **Fichier plus long que son audio** : une vidéo d'une seconde avec 0,1 s de son est acceptée comme prise d'une seconde, et même avec un seul échantillon. `ffprobe` rend la durée du fichier, et le contrôle `measured_audio` de la fiche fait de même.
- **Accord cité avec le statut `DRAFT`** : `"approval": {"ref": "accord.md", "status": "DRAFT"}` est un brouillon, les prises sont acceptées. Seul un accord sans statut est refusé.
- **Deux `--nombre`** : `--nombre 1 --nombre 3` demande trois prises, le dernier l'emporte.
- **Dernière phrase retirée de la fiche** pendant un essai : la liste répond `Refus : aucune_phrase`, sans annoncer l'essai orphelin.
- **Deux commandes en même temps** : non protégé. Seul un essai déposé entre-temps sur la même phrase est éprouvé, et il n'est pas écrasé.
- **Erreur de disque qui dure** pendant la remise en place : état inachevé, décrit plus haut.
- **Second Ctrl-C** pendant la remise en place : vaut un arrêt brutal. Déduit du code, non essayé.
- **Coupure de courant** : non essayée.
- **`ecouter` rend 0** quand `afplay` a fini, pas quand un son est sorti.
- **Restes d'un arrêt brutal** : un dossier `local/.prises-…`, sans effet, à supprimer à la main.

Ce que l'outil refuse alors que le film est peut-être sain :

- **Cible écrite autrement** : `VOICE2.WAV`, ou `scene-2` suivi d'une espace.
- **Clip avec ses propres réglages** dans le rapport, autres que la graine : `"voice": "am_adam"` sur une entrée.
- **Entrée illisible ailleurs dans le rapport** : `{"audio_ref": 3}` pour `voice1.wav` arrête aussi `voice2.wav`.
- **Original mal décrit** : `"duration_s": 9` pour un son d'une seconde, ou `"lufs": null`. Refusé avant la voix. Aucun des 495 clips présents dans la copie principale du dépôt n'est dans ce cas : durée annoncée et durée lue y sont égales au millième.
- **Réglage écrit autrement dans la fiche** : `"voice": "FF_Siwis"` pour `ff_siwis`, ou réglage validé que le rapport ne donne pas. La recette rend `UNVERIFIED` ; les prises refusent.
- **Clip cité par un lien**, même si aucune autre phrase ne l'utilise.
- **Phrase retirée de la fiche** pendant un essai : cible inconnue, donc ni `garder` ni `clore`. La liste annonce l'essai orphelin et les deux gestes possibles.

## Ce qui reste UNVERIFIED

- **Diversité des prises avec Kokoro, Libra-TTS et Qwen3-TTS.** Un test prouve que chaque adaptateur transmet la graine de la prise à son moteur, remplacé par un faux. L'effet sur le son n'est pas prouvé. Déduction de lecture : Libra-TTS et Qwen3-TTS tirent au sort pendant la génération, leurs prises devraient différer. Pour Kokoro, rien n'a été lu ni essayé ici : il n'est pas installé dans cette copie. Hypothèse à vérifier en premier : s'il ne tire rien au sort, ses trois prises seront identiques, et la liste le dira.
- **Qualité** d'une prise, et préférence à l'écoute.
- **Lecture réelle** par `afplay` : seuls l'ordre et le choix des fichiers sont prouvés.
- **Parcours avec VoiceOver** : ni temps, ni aide, ni confort.
- **`mutation_check.py`** : non lancé.

## Protocole d'écoute

À faire par l'auteur, sur un film d'essai hors du dépôt. Les vrais moteurs parlent : lancer depuis la racine du dépôt où les voix sont installées.

### Préparer

```bash
OUTILS=experiments/2026-11-23-macbook-pro/film-chain
FILM=$(mktemp -d)
python3 - "$FILM" <<'FIN'
import json, sys
from pathlib import Path

phrases = (
    "Ouvrez la page des réservations.",
    "Le formulaire garde vos réponses, même si vous revenez en arrière.",
    "Validez, puis attendez la confirmation.",
)
scenes = [
    {"scene_id": f"scene-{n}", "narration": {"text": texte, "audio_ref": f"voice{n}.wav"}}
    for n, texte in enumerate(phrases, 1)
]
fiche = {"film": {}, "scenes": scenes}
Path(sys.argv[1], "provenance-manifest.json").write_text(json.dumps(fiche), "utf-8")
FIN
.venv-qwen/bin/python $OUTILS/synthesize_qwen.py "$FILM" --voice alex
.venv-qwen/bin/python $OUTILS/synthesize_qwen.py "$FILM" --voice alex --prises scene-2
```

Refaire ensuite tout le protocole avec les deux autres voix, chacune dans un nouveau `FILM` : `.venv-libra/bin/python $OUTILS/synthesize_libra.py "$FILM" --voice nina`, puis `.venv-voice/bin/python $OUTILS/synthesize_kokoro.py "$FILM"`, avec `HF_HUB_OFFLINE=1` devant.

### Écouter

1. Seules : `python3 $OUTILS/prises.py "$FILM" ecouter scene-2 original`, puis `1`, `2` et `3`.
2. Avec leurs voisines : les mêmes commandes, avec `--voisines`.
3. `python3 $OUTILS/prises.py "$FILM" garder scene-2 N` pour la préférée, puis `garder scene-2 original`.
4. `python3 $OUTILS/prises.py "$FILM" clore scene-2`.

### Relever

Pour chaque voix, et pour chaque prise :

- la ligne de la liste : durée, graine, empreinte, et « Même son que » s'il y est ;
- différence entendue avec l'original : oui, non, ou doute ;
- défaut : mot avalé, coupure, souffle, accent déplacé ;
- avec les voisines : le raccord passe, ou ce qui gêne (ton, rythme, niveau) ;
- préférée à l'original : oui ou non.

Lecture du résultat, voix par voix :

- **Toutes les empreintes sont égales** : la graine ne change rien pour cette phrase, et l'outil n'apporte rien à cette voix.
- **Empreintes différentes, aucune différence entendue** : même conclusion pour l'auteur.
- **Au moins une prise préférée à l'original** : l'outil sert pour cette voix, sur cette phrase. Une seule phrase ne permet pas de généraliser.

### Mesurer avec VoiceOver

Même parcours, terminal et VoiceOver ouverts, film préparé d'avance. Chronométrer de la commande `--prises` au retour à l'original, en notant à part le temps de calcul de la voix. Relever :

- temps total, et temps de calcul ;
- nombre d'aides : question posée à quelqu'un, retour au mode d'emploi ;
- commandes refusées ou retapées ;
- lignes de la liste relues plusieurs fois ;
- VoiceOver a-t-il parlé pendant le son ? `ecouter` n'écrit rien avant la fin de la lecture, mais l'écho du clavier reste possible.

## Question ouverte

**Faut-il entendre la pause exacte du film entre les phrases ?** `--voisines` enchaîne les trois fichiers sans elle. La forme la plus simple : poser les trois sons à leurs instants de la fiche dans un fichier provisoire, avec FFmpeg, après `place_cues.py`, puis le jouer. Cela demande de reposer les repères pour une prise non choisie, donc sur une copie de la fiche. Ce n'est pas livré : l'écoute dira si c'est utile.

## Relevés

Mac Studio, Python 3.12.14, FFmpeg 9.0.2, depuis `"$(git rev-parse --show-toplevel)"/experiments/2026-11-23-macbook-pro/film-chain`.

```bash
python3 -B -m unittest test_prises
```

- Rouge `d049ade` : 41 tests, `FAILED (failures=59)`, aucune erreur.
- Rouge `2ed3d2c` : 43 tests, `FAILED (failures=61)`, aucune erreur. Les 43 tests échouent ; les échecs sont comptés par sous-cas.
- Vert `369cc8e` : 43 tests, `OK`.
- Reprise, rouge `ddb6853` : 53 tests, `FAILED (failures=70)`, aucune erreur. Quinze tests échouent. Les autres tiennent des contrôles déjà présents, ou des limites.
- Reprise, vert `9bde0fe` : 53 tests, `OK`.
- Troisième tour, rouge `082c18c` : 55 tests, `FAILED (failures=8)`, aucune erreur. Quatre tests échouent. Les autres ajouts tiennent des contrôles déjà présents.
- Troisième tour, vert `53010ee` : 55 tests, `OK`.

Le second commit de tests du premier tour vient d'un essai sur le code avant son dépôt. Des fichiers abîmés au hasard avaient montré deux défauts : une prise prenait le nom de l'original quand une entrée d'`essai.json` disparaissait, et un créneau démesuré dans la fiche faisait échouer `garder` après le remplacement.

Suite complète à `53010ee`, sans les deux classes `RealSynthesisTests`, avec le script de la section « Relevés » du [rapport de l'issue nº 134](voix-reglages-134-2027-01-01.md) : 641 tests, `OK (skipped=19)`. Pour comparaison, `9bde0fe` : 639 tests, `OK (skipped=19)` ; `369cc8e` : 629 tests, `OK (skipped=19)` ; `20f24f8` : 586 tests, aucun échec, 19 sautés.

Contrôles retirés un à un à `53010ee`, le module modifié étant chargé en mémoire à la place du vrai :

- les 91 mutations déclarées pour `prises.py` : un test échoue à chaque fois, par une assertion. Quatre d'entre elles passaient tous les tests à `9bde0fe` : écoute sans contrôle de l'essai, prise sans graine, même cible deux fois, durée nulle annoncée. À `369cc8e`, quatre des 63 mutations déclarées alors ne se voyaient que par une trace Python ;
- 15 retraits écrits à la main, même résultat. Ils comprennent la plage de graines. Les quatre autres retraits qui survivaient à la vérification sont maintenant déclarés : tirage avec remise, copie non contrôlée, dossier d'essai derrière un lien, durée non contrôlée ;
- au premier passage du deuxième tour, cinq retraits avaient survécu. Les tests ont été complétés pour quatre d'entre eux. Le cinquième était un contrôle déjà fait ailleurs : il a été retiré du code.

Les trois mutations de la graine dans les voix, vues à `369cc8e`, n'ont pas été rejouées : ce code n'a pas changé.

Les arrêts provoqués par ce module l'ont été de nouveau à `53010ee`. Le relevé plus large des interruptions et celui qui suit n'ont pas été refaits : aucune écriture n'a changé depuis `9bde0fe`.

Fichiers abîmés au hasard à `9bde0fe` : 660 tirages sur `essai.json`, le rapport ou la fiche, soit 181 demandes et 1 916 commandes. Aucune trace Python, aucun fichier changé après un refus, aucun faux original, aucune autre phrase touchée. Ni ce relevé ni les retraits à la main ne sont rejouables depuis le dépôt. Ils ne garantissent pas chaque branche : au premier tour, un relevé semblable n'avait pas vu les défauts ci-dessus.

## Annexe : essai de l'issue

À lancer depuis `film-chain`.

```bash
python3 -B - <<'FIN'
import sys, tempfile, wave
from pathlib import Path

sys.path.insert(0, ".")
import narration_paths as voix

with tempfile.TemporaryDirectory() as dossier:
    film = Path(dossier)
    (film / "provenance-manifest.json").write_text(
        '{"film": {}, "scenes": [{"scene_id": "scene-1",'
        ' "narration": {"text": "Bonjour.", "audio_ref": "voice1.wav"}}]}'
    )

    def dire(cible, texte):
        with wave.open(str(cible), "wb") as son:
            son.setparams((1, 2, 8000, 0, "NONE", ""))
            son.writeframes(bytes(16000))
        return {"duration_s": 1.0}

    reglages = {"voice": "A", "speed": 1, "seed": 0}
    voix.deposit(film, reglages, voix.to_say(film, reglages), dire)
    try:
        print("à dire :", voix.to_say(film, reglages, redo=True))
    except ValueError as refus:
        print("phrase inchangée, --corriger :", refus)
    try:
        from prises import prepare, record

        graines = []

        def redire(cible, texte, seed):
            graines.append(seed)
            return dire(cible, texte)

        clip = prepare(film, reglages, "scene-1", 2)
        print("\n".join(record(film, reglages, clip, 2, redire)))
    except ImportError:
        print("prises.py : absent")
FIN
```
