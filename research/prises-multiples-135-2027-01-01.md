# Plusieurs prises d'une phrase inchangée

Travail sur l'[issue nº 135](https://github.com/Alexmacapple/frameforge/issues/135), parti de la révision `20f24f8`. Tests rouges `d049ade` et `2ed3d2c`, code vert `369cc8e`. Ce rapport décrit `369cc8e`.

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

À `369cc8e`, le même script, avec un faux moteur qui rend toujours le même son :

```text
phrase inchangée, --corriger : rien_a_corriger
Essai en cours sur voice1.wav : Bonjour.
Original : 1,000 s, graine 0, empreinte 56d4af65.
Prise 1 : 1,000 s, graine 357502, empreinte 56d4af65. Même son que : original.
Prise 2 : 1,000 s, graine 423460, empreinte 56d4af65. Même son que : original.
Toutes les prises sont identiques à l'original : ces graines n'ont rien changé à cette phrase.
Dans le film : original.
```

Les graines sont tirées au hasard : elles changent à chaque passage. `--corriger` répond comme avant.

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
- **Graine tirée au hasard, notée dans l'entrée du clip.** Un nouvel essai tire d'autres graines. Le contrôle des réglages de l'issue nº 134 la lit déjà à cet endroit.
- **Prises hors du rapport de voix**, dans `local/prises/`, que Git ignore (`.gitignore`, ligne 24). Dans le rapport, une entrée en trop rendrait le film `UNVERIFIED`.
- **Aucun état « choisi » enregistré.** Le son en place se déduit de l'empreinte du clip et du rapport : il ne peut pas contredire le film.
- **Dépôt existant.** `garder` passe par `replace_files`, qui met déjà de côté les anciens fichiers dans `local/voix-remplacees/`.
- **Contrôles de `--corriger` extraits, pas recopiés**, dans `draft_clips` et `still_says`.
- **Rien n'est effacé.** Les prises abandonnées vont dans `local/prises-closes/`, à vider à la main.

## Essais

Faux moteurs, sur un brouillon de trois phrases d'une seconde. Les tests sont dans `test_prises.py`.

**Avant, à `20f24f8`** : aucune de ces situations ne peut se présenter. Sur un brouillon, une phrase inchangée répond `rien_a_corriger`, et aucune commande ne permet de demander, d'écouter ou de garder une prise. Les 43 tests y échouent.

**Après** :

| Situation | Résultat à `369cc8e` | Test |
| --- | --- | --- |
| Phrase inchangée, trois voix | Trois prises, film intact, trois graines différentes | `test_unchanged_sentence_gets_three_takes_and_keeps_its_sound` |
| Prise plus courte ou plus longue | Acceptée ; écart avec le créneau de la fiche annoncé | `test_chosen_take_replaces_only_its_clip` |
| Prise identique à l'original ou à une autre | Signalée sur sa ligne | `test_identical_takes_are_named` |
| Toutes identiques | Dit que ces graines n'ont rien changé | même test |
| Cible par scène ou par clip | Même phrase | `test_target_is_a_scene_or_a_clip_written_exactly` |
| Cible ambiguë ou inconnue | Refus avant la voix, avec la liste des choix | `test_ambiguous_target_is_refused_before_any_sound` |
| Plus de trois prises | Refus, code 2 au clavier | `test_more_than_three_takes_are_refused` |
| Panne, Ctrl-C, son absent ou illisible | Rien n'est déposé | `test_failure_or_interruption_leaves_no_take` |
| Deuxième demande pendant un essai | Refus ; une autre phrase reste possible | `test_second_request_waits_for_the_first_to_be_closed` |
| Essai arrivé, ou clip remplacé, pendant que la voix parle | Refus, rien d'écrasé | `test_film_changed_while_the_voice_speaks_is_left_alone` |
| Choix d'une prise | Seuls le clip et son entrée changent ; anciens mis de côté | `test_chosen_take_replaces_only_its_clip` |
| Prise 1, puis 3, puis 2, puis original | Film identique à l'octet au départ | `test_original_comes_back_to_the_byte` |
| Numéro de prise absent, ou choix oublié | Refus | `test_choice_is_always_explicit_and_exists` |
| Film rendu, relu, approuvé ou retiré | Refus à la demande et au choix | `test_wrong_state_between_the_request_and_the_choice_is_refused` |
| Prise humaine posée à la main ou annoncée par la fiche | Refus à la demande et au choix | même test |
| Texte, lexique ou voix changés entre la demande et le choix | Refus | même test |
| Clé écrite deux fois, clip décrit deux fois, fiche tronquée | Refus | même test |
| `essai.json` incomplet ou contradictoire, 35 cas | Refus en bloc ; `clore` reste possible | `test_contradictory_trial_is_refused_as_a_whole` |
| Entrées d'`essai.json` retirées, doublées ou échangées | Aucun son ne prend le nom d'un autre | `test_sound_is_never_given_the_name_of_another` |
| Fichier d'une prise abîmé | Elle seule est refusée ; l'original revient | `test_take_changed_on_the_disk_is_refused_alone` |
| Abandon | Film inchangé, essai rangé entier | `test_closing_changes_nothing_in_the_film_and_erases_nothing` |
| `--corriger` sur une autre phrase | La prise gardée et sa graine restent | `test_correction_and_kept_take_live_together` |
| Terminal sans accents | La commande faite rend 0 | `test_terminal_without_accents_does_not_turn_a_choice_into_a_failure` |

## Points d'interruption

Les tests arrêtent la commande avant chacune de ses écritures, telles que Python les annonce à ses crochets d'audit : ouverture en écriture, création, lien, renommage, suppression, lancement d'un programme. Aucun point n'est choisi à la main. L'écriture faite par un programme lancé, FFmpeg par exemple, n'est pas découpée.

Comptes relevés à `369cc8e` avec ces mêmes crochets :

| Commande | Arrêt | Points | États trouvés |
| --- | --- | --- | --- |
| Demande de deux prises | Processus tué | 15 | Film inchangé à chaque fois ; essai absent 11 fois, entier 4 fois |
| `garder` | Processus tué | 11 | Ancien état 8 fois, inachevé 2 fois, nouvel état 1 fois |
| `garder` | Erreur de disque | 11 | Ancien état 9 fois avec code 1 ; choix fait 2 fois avec code 0 |
| `garder` | Ctrl-C | 11 | Ancien état 10 fois, nouvel état 1 fois ; code 1 |
| `clore` | Processus tué | 3 | Film et essai inchangés |

**État inachevé** : le nouveau clip est posé, le rapport décrit encore l'ancien. La recette le voit (« clip remplacé depuis la voix »), la liste dit « Aucun son sûr dans le film », `clore` refuse. Relancer `garder` avec la prise l'achève, avec `original` l'annule : les deux sont éprouvés. L'original est dans l'essai à chaque point.

## Après le choix

Essai complet dans `test_longer_take_moves_the_cues_and_names_the_gesture_left_behind`, avec les outils existants et une prise de 2 secondes à la place d'une :

1. Juste après `garder`, `check_manifest.py` rend `FAIL` à `measured_audio` : `voice2.wav : durée réelle 2.000 s, créneau 1.0 s`.
2. Après `place_cues.py` et `build_from_fiche.py`, la troisième phrase passe de 6,2 à 7,2 s. Les contrôles `timeline`, `texts`, `captions`, `composition` et `measured_audio` sont `PASS`.
3. La capture n'a pas bougé : `gestures` rend `FAIL`, `scene-3 : résultat à 6.9 s, hors du sous-titre qui l'annonce`. C'est à l'auteur de trancher.
4. Retour à l'original, mêmes outils : tous les fichiers du film sont identiques à l'octet à ceux d'avant.

Si la fiche porte `voice_settings`, la recette rend `FAIL` sur la graine, `seed attendu 20261123, lu …`, jusqu'à ce que l'auteur la change dans la fiche. `garder` l'annonce, aucun outil ne l'écrit.

La transcription réelle par `controler_narration.py` n'a pas été lancée sur une prise : elle demande un moteur d'écoute.

## Limites

Ce que l'outil laisse passer :

- **Différence à l'oreille.** Deux empreintes différentes ne disent pas deux interprétations différentes.
- **Essai récrit à la main avec des valeurs plausibles.** `"seed": 42` sur une prise est cru.
- **Prise humaine décrite comme une synthèse.** Son empreinte recopiée dans le rapport, sans `voice_settings` qui l'annonce dans la fiche : les prises sont acceptées. Elle reste l'original de l'essai.
- **Film rendu que la fiche ne dit pas rendu.** `film.mp4` présent, `output_sha256` absent : c'est un brouillon, comme pour `--corriger`.
- **`--corriger` sur la phrase gardée.** Si son texte change, elle est redite avec la graine du film, et non celle de la prise. L'essai ouvert est alors à clore.
- **Deux commandes en même temps**, ou un clip remplacé pendant que `garder` écrit : non protégé. Seul un essai déposé entre-temps sur la même phrase est éprouvé, et il n'est pas écrasé.
- **Second Ctrl-C** pendant la remise en place : vaut un arrêt brutal. Déduit du code, non essayé.
- **Coupure de courant** : non essayée.
- **`ecouter` rend 0** quand `afplay` a fini, pas quand un son est sorti.
- **Restes d'un arrêt brutal** : un dossier `local/.prises-…`, sans effet, à supprimer à la main.

Ce que l'outil refuse alors que le film est peut-être sain :

- **Cible écrite autrement** : `VOICE2.WAV`, ou `scene-2` suivi d'une espace.
- **Clip avec ses propres réglages** dans le rapport, autres que la graine : `"voice": "am_adam"` sur une entrée.
- **Entrée illisible ailleurs dans le rapport** : `{"audio_ref": 3}` pour `voice1.wav` arrête aussi `voice2.wav`.
- **Mesure illisible dans l'entrée de l'original** : `"duration_s": "\ud800"` est refusé après que la voix a parlé. Rien n'est déposé.
- **Phrase retirée de la fiche** pendant un essai : cible inconnue, essai non listé. Ses fichiers restent dans `local/prises/`.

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

Le second commit de tests vient d'un essai sur le code avant son dépôt. Des fichiers abîmés au hasard avaient montré deux défauts : une prise prenait le nom de l'original quand une entrée d'`essai.json` disparaissait, et un créneau démesuré dans la fiche faisait échouer `garder` après le remplacement.

Suite complète à `369cc8e`, sans les deux classes `RealSynthesisTests`, avec le script de la section « Relevés » du [rapport de l'issue nº 134](voix-reglages-134-2027-01-01.md)  : 629 tests, `OK (skipped=19)`. Référence à `20f24f8` : 586 tests, aucun échec, 19 sautés.

Contrôles retirés un à un à `369cc8e`, le module modifié étant chargé en mémoire à la place du vrai :

- les 60 mutations déclarées pour `prises.py` et les 3 des graines dans les voix : un test échoue à chaque fois. Au premier passage, trois avaient survécu et une avait bloqué les tests ; les tests ont été complétés ;
- 25 retraits écrits à la main sur des lignes que la déclaration ne couvre pas : un test échoue à chaque fois. Un vingt-sixième avait survécu : c'était un contrôle fait deux fois, le second a été retiré du code.

Fichiers abîmés au hasard : 2 800 tirages sur `essai.json`, le rapport ou la fiche, avec cinq commandes chacun, puis 2 100 demandes de prise. Aucune trace Python, aucun fichier changé après un refus, aucun son mal nommé. Une demande a été refusée après que la voix a parlé, le cas `\ud800` des limites. Ces relevés ne sont pas rejouables depuis le dépôt et ne garantissent pas chaque branche.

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
