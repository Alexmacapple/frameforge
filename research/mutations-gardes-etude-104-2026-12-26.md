# Mutations et gardes FF-10 : étude de l'issue 104

26 décembre 2026. Deux mutations ciblées ont été exécutées sur une copie jetable, alors que le ticket demandait une autorisation séparée. La consigne donnée à l'agent les permettait à tort. Aucun fichier du dépôt n'a été modifié. `mutation_check.py` n'a pas été rejoué en entier.

## Verdict : REUSE_EXISTING

Le comptage d'images a déjà son propre test, contrairement à l'hypothèse du commentaire du 20 décembre. Retirer cette seule condition fait échouer `test_missing_frames_are_refused`, et lui seul, pour la raison attendue.

FrameForge n'a pas de commande d'annulation : le second cas amont n'est pas applicable tel quel. Les conflits d'écriture qui existent dans `repin.py` sont déjà testés.

Rien n'est à ajouter au banc de mutation. Trois constats secondaires, hors périmètre, sont signalés plus bas.

## Révisions et environnement

- FrameForge : `90dce06f56fb51c5b100847c224c3dfd8112a21b`.
- `film_guard.py` : SHA-256 `c3491d0337349a2c44a0e83f7d55cc7cdf47672ea597e6c5b0b81184a9acabac`.
- `test_guard_main.py` : SHA-256 `bc2b8a2ba94a59d5c33859ea5d7e32340354348920520ded6991b546d4299045`.
- Entre `918c26c11a71d5d8966b39151c1d7dc835a1f9a1`, cité par le ticket, et cette révision, `film-chain` ne gagne que le contrôle de narration et sa documentation.
- PR amont 10280 : `2271343dedf0f74a4627f8aa7bd6767649db3f71`.
- HyperFrames v0.10.46 : `3eaf9df9fe76660a16ca1715b683817d8ee8c83e`.
- PR amont 10465 : `59f0388f573eba910c8e624174395651c2cc64b7`.
- PR amont 10432 : `ec707df1e4efd9e3886669ad2b77c81d37ce5281`.
- PR amont 10478 : `c96ad5b8ab821dca719a51891abf38d616dc047a`.
- HyperFrames retenu : 0.8.33, `6e3308be4f2ab886597fcee7c5896a5f842ec4b6`. Version fixée dans la commande de rendu, `../ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py:43`.
- Python 3.12.14, FFmpeg 9.0.2, macOS 27.2.1.

Sauf mention contraire, les chemins ci-dessous sont relatifs à `experiments/2026-11-23-macbook-pro/film-chain/`.

## Ce qu'apporte la PR amont 10280

- Elle ne change que quatre fichiers de tests. Des assertions restaient vertes quand la fonction testée ne faisait rien : `undefined` égal à `undefined`, tampon resté à zéro, aucun `expect`.
- L'auteur annonce 24 mutants survivants avant, 24 tués après. Ce chiffre n'a pas été rejoué. Ce n'est pas une mesure FrameForge.
- La leçon est générale : prouver que l'action a eu lieu avant de comparer son résultat.
- FrameForge l'applique déjà : témoin accepté avant chaque refus (`test_film_guard.py:133`, `test_guard_main.py:231`) et motif de refus vérifié par son texte.

## Inventaire des mutations déjà couvertes

`python3 -B mutation_check.py --list` rend 125 mutants, code 0.

Dernier banc complet connu : PR 94, tête `1de8956d0976f23e23fb717737fc6b04af803f30`, 125 mutants tués sur 125 en 2 h 51. C'est le résultat déclaré dans la PR, non rejoué ici. Depuis, la PR 96 a modifié `check_manifest.py` sans relancer le banc complet, ce qu'elle indique.

### Garde de rendu, 23 mutants

Chaque mutant retire un `raise self.refuse(` (`mutation_check.py:81-92`). L'association ci-dessous est faite par lecture, sauf pour `output_framerate_invalid`, exécuté.

Précontrôle, dans `test_film_guard.py` sauf mention :

- `reference_or_candidate_changed` : `test_changed_composition_refused`, ligne 214.
- `manifest_changed` : `test_changed_pins_file_refused`, ligne 222.
- `asset_changed` : `test_changed_input_refused`, ligne 229.
- `output_reference_changed` : `test_changed_output_reference_refused`, ligne 235.
- `fiche_incoherent` : `form-pilot-kokoro/test_kokoro_guard.py:73`.
- `files_not_generated_from_fiche` : `form-pilot-kokoro/test_build_from_fiche.py:67`.
- `guard_differs_from_fiche` : `test_review_findings.py:491-505`, trois cas.
- `fiche_revoked` : `test_revoked_film_is_not_rendered`, ligne 333.
- `approval_not_tied_to_inputs` : `test_review_findings.py:511`.

Film produit :

- `output_unreadable` : `test_guard_main.py:175`.
- `output_reference_incomplete` : `test_film_guard.py:157`.
- `output_duration_invalid` : `test_guard_main.py:252`.
- `output_streams_invalid` : `test_film_guard.py:151`.
- `output_video_invalid` : `test_film_guard.py:255`.
- `output_display_altered` : `test_film_guard.py:139-146`.
- `output_framerate_invalid` : `test_guard_main.py:243` et 246, `test_film_guard.py:270`.
- `output_audio_invalid` : `test_guard_main.py:240`, `test_film_guard.py:285`.
- `output_video_changed` : `test_film_guard.py:288`.
- `output_audio_changed` : `test_film_guard.py:303`.
- `output_packets_changed` : `test_film_guard.py:148`.
- `output_tags_changed` : `test_film_guard.py:154`.
- `output_differs_from_approved_film` : `test_film_guard.py:312`.
- `output_without_receipt` : `test_guard_main.py:131`.

### Autres outils, 102 mutants

- **`check_manifest.py`, 62 mutants** : 45 `append`, 3 ajouts de liste, 14 contrôles entiers. Tests : `test_fiche_checks.py`, `test_review_findings.py`, `test_codex_findings.py`, `test_inserts_v4.py`, `test_soustitres_v3.py`.
- **`repin.py`, 19 refus** : `test_repin.py`, `test_review_findings.py`.
- **`build_from_fiche.py`, 5 refus et 1 écriture** : `test_codex_findings.py`, `test_review_findings.py`, `test_outils_fiche.py:200`.
- **`witness_reference.py`, 7 refus, 1 écriture, 1 cadence** : `test_outils_fiche.py`, `test_content_check.py:256-292`, `test_composition_check.py` (classe `Witness`).
- **`place_cues.py`, 5 refus et 1 écriture** : `test_outils_fiche.py`.

### Cas proposés par le ticket

- **Film trop court, cadence correcte** : couvert, durée isolée à `test_guard_main.py:252`.
- **Cadence hors 30 ± 0,01** : couvert, cadence isolée à `test_guard_main.py:246`. Le contrat est à `film_guard.py:275`.
- **Son court ou d'un autre codec** : couvert, voir ci-dessus.
- **Son muet ou voix absente** : testé sur le témoin, `test_content_check.py:270` et 276. Hors du banc de mutation.
- **Sous-titres décalés** : couvert, `test_fiche_checks.py:121` et contrôle `captions`.
- **Empreinte ou approbation retirée** : couvert, voir le précontrôle.
- **Mesure absente** : couvert, `test_composition_check.py:83-98` et `test_guard_main.py:175`.

- **Capture absente, transition sans effet, contrôle de publication neutralisé** : UNVERIFIED, aucun test nommé n'a été rapproché de ces cas dans cette étude.

### Hors du banc de mutation

`composition_check.py`, `content_check.py`, `retouche_locale.py`, `capture_lib.cjs`, `controler_narration.py`, les synthèses vocales et l'enveloppe de rendu `guarded_hyperframes_v2.py`. Ils ont des tests, mais aucun mutant. Le README le dit pour les deux premiers.

## Cas 1 : 484 images au lieu de 485

### Chemin et source du nombre attendu

- Le garde vivant est `film_guard.py:273-278`. Il refuse si `nb_frames < durée × cadence`.
- La durée vient de la fiche : `film.duration_s`, recopiée par `witness_reference.py:145`. Le nombre attendu n'est donc pas pris sur le film produit.
- `place_cues.py:79` pose toujours une durée entière. Les 91 fichiers de référence du dépôt ont tous une durée entière : le produit est exact.
- HyperFrames 0.8.33 planifie l'entier le plus proche si l'écart est infime, sinon l'entier supérieur (`probeStage.ts:99-105`).
- Le pilote V5 exige seulement 480 images (`ff10-web-workflow-entrypoint/local/render_guarded.py:58`). Il ne distingue pas 484 de 485. Mais ce film est archivé, statut `REVOKED`, et ce garde n'est plus la chaîne active. 485 reste une observation, pas un contrat.

### Le test existe déjà

`test_guard_main.py:243-244` présente 299 images au lieu de 300, avec une cadence déclarée de 30/1 et une durée correcte. Seul le comptage peut refuser. Le test vient de `b959e1991503d7a8707c3a8cbf2ec9f3fef4c721`, livré par la PR 29.

Le commentaire du ticket a raison sur un point : le banc retire le refus commun, pas chaque condition. Il ne prouve donc pas seul la couverture du comptage. L'essai ci-dessous le prouve.

### Essai exécuté

Copie : `/private/tmp/claude-501/s/145527211559/scratchpad/mutants-104/`, six dossiers copiés avec leurs médias.

1. **Référence.** `python3 -B -m unittest test_guard_main test_film_guard` : 40 tests, OK, code 0.
2. **Mutant de comptage.** Seule la ligne 276 est retirée. Le mutant se compile.
   - `test_guard_main` : 14 tests, un échec, code 1.
   - `test_film_guard` : 26 tests, OK, code 0.
3. **Mutant de cadence, essai complémentaire.** Seule la ligne 275 est retirée.
   - `test_guard_main` : un échec, `test_other_frame_rate_is_refused`, code 1.
   - `test_film_guard` : 26 tests, OK, code 0.
4. **Remise en état.** `cmp` avec l'original : code 0.

Sortie rouge du mutant de comptage :

```text
FAIL: test_missing_frames_are_refused (test_guard_main.ProbedShapeTests.test_missing_frames_are_refused)
AssertionError: "film_output_framerate_invalid$" does not match "film_output_video_changed"
Ran 14 tests in 0.028s
FAILED (failures=1)
```

L'échec est le bon : sans le comptage, le refus tombe plus loin, sur l'empreinte vidéo. Un plantage n'est pas pris pour une détection.

### Vrais fichiers à 485 et 484 images

Film synthétique 1920 × 1080, 30 images par seconde. La variante perd sa dernière image. Durée de fiche 16,166 s, soit un seuil de 484,98 images.

- **Décodage par `ffprobe -count_frames`** : 485 et 484 images.
- **Identique dans les deux fichiers** : cadence 30/1, durée 16,166667 s, empreinte du son décodé.
- **Garde intact** : 485 accepté ; 484 refusé, `film_output_framerate_invalid`.
- **Sans le comptage** : 485 accepté ; 484 refusé, `film_output_video_changed`.

La protection de bout en bout tient donc deux fois. Codes de sortie du script : 0 dans les deux cas, les refus étant capturés et affichés.

Un premier montage de la variante raccourcissait aussi le son. Il a été corrigé avant de retenir ces résultats.

### Portée du comptage

Pour une image perdue au milieu, la cadence moyenne baisse. Au-delà d'environ 3 000 images, soit 100 s, cet écart passe sous la tolérance de 0,01 : le comptage devient alors le premier contrôle à refuser. C'est un calcul, pas un essai. Trois des quatre parties du film unique dépassent cette durée.

## Cas 2 : annuler sans effacer une correction humaine

### Pas d'équivalent dans FrameForge

- Les PR amont corrigent l'historique du studio HyperFrames : annuler, rétablir, restaurer. FrameForge n'utilise pas ce studio dans sa chaîne.
- Une recherche de « annuler », « undo », « rollback » et « git stash » dans les fichiers `.py` et `.sh` suivis ne trouve que le contenu d'une animation (`ff59-insert-anime/build_insert.py`). Aucune commande d'annulation pour l'utilisateur. Deux retours arrière internes existent : `synthesize_kokoro.py:71-81`, dont la reprise et le conflit sont testés (`test_synthesize_kokoro.py:36` et 55), et `retouche_locale.py:171-176`. Ils sont hors du banc de mutation.
- `retouche_locale.py` ne modifie jamais la source. Il écrit un nouveau brouillon et refuse une sortie existante (lignes 97-98). Annuler revient à supprimer ce brouillon.

Classement : **NOT_APPLICABLE** pour l'annulation d'une action de l'agent ; reprise et conflit de dépôt déjà testés pour la synthèse Kokoro.

### Conflits réellement gérés

- `repin.py:156` refuse si la fiche ou une entrée change pendant l'enregistrement.
- `test_repin.py:189` et 217 vérifient que la modification concurrente est conservée, en comparant le contenu.
- Le refus est muté par le banc : `repin.py:refus#7@L156`. Ce mutant n'a pas été rejoué ici.
- `retouche_locale.py:154` refuse une entrée modifiée pendant l'assemblage. Test : `test_retouche_locale.py:113`. Hors du banc.

### Essai exécuté

Sur une copie du film de réservation :

1. Correction à la main du premier sous-titre dans `captions.srt`.
2. Retouche de 30 images par `retouche_locale.py` : `DRAFT`.
3. Annulation par suppression du brouillon et de son reçu.
4. Résultat : empreinte de `captions.srt` identique avant et après, `c1ecedf72130e6221dcc03b296d9b63d8a01625c11a1fe3c72504cb7eee487c2`. Film source intact. Code 0.

L'ordre diffère de celui du ticket : la correction précède la retouche. La conclusion ne change pas, car l'outil n'ouvre pas le SRT. Script et journal non conservés : résultat déclaré, non reproductible en l'état.

## Constats secondaires, sans correctif engagé

1. **Une correction dans un fichier généré est réécrite.** Relancer `build_from_fiche.py` sur la copie remplace le sous-titre corrigé à la main. Sortie : `{"status": "PASS", "written": ["captions.srt"]}`, code 0. C'est voulu : la fiche est la seule source, et `test_codex_findings.py:83` fixe ce comportement. `--check` signale l'écart avant, code 1. Usage : corriger la fiche, pas le SRT.
2. **Refus à tort possible pour une durée non entière.** Avec 485/30 s, le produit vaut 485,00000000000006 et le garde refuse 485 images. Même effet pour 16,1 s. Sur les durées au dixième de 1 à 400 s, 66 sur 3 991 sont touchées. Aucun film actuel ne l'est, et l'erreur va dans le sens du refus. Si une durée décimale devient utile, comparer à `duration * fps - 1e-6`, avec un test à 16,1 s et 483 images.
3. **Le témoin accepte une image manquante.** `witness_reference.py:113` tolère 0,08 s et ne compte pas les images. Essai avec 449 images au lieu de 450 : `reference()` accepte, puis le garde refuse le même fichier, `film_output_framerate_invalid`. Aucun film faux ne passe, mais l'alerte arrive tard.

Ces points ne justifient pas EXTRACT_ONLY : aucune protection ne manque.

## Limites et UNVERIFIED

- UNVERIFIED : banc complet à la révision `90dce06f56fb51c5b100847c224c3dfd8112a21b`. Il a duré 2 h 51 lors de la PR 94 et n'était pas autorisé.
- UNVERIFIED : association test par test des mutants non exécutés. Elle vient de la lecture.
- UNVERIFIED : les 24 mutants annoncés par la PR amont 10280.
- Contre-revue indépendante faite le 26 décembre 2026 par un second agent, en lecture seule : verdict confirmé, corrections demandées reportées dans ce document.
- Aucun rendu HyperFrames n'a été lancé. Les films d'essai viennent de FFmpeg.
- Mutant survivant, équivalent, invalide ou hors délai dans les essais ciblés : aucun. Mutants exécutés : deux.

## Reproduire

Dans la copie, dossier `film-chain/`, après avoir retiré la ligne 276 de `film_guard.py` :

```sh
python3 -B -m unittest test_guard_main
```

Scripts d'essai, temporaires, dans `/private/tmp/claude-501/s/145527211559/scratchpad/mutants-104/` : `mutate.py`, `essai_485.py`, `essai_temoin.py`.

## Sources

- <https://github.com/heygen-com/hyperframes/pull/10280>
- <https://github.com/heygen-com/hyperframes/pull/10465>
- <https://github.com/heygen-com/hyperframes/pull/10432>
- <https://github.com/heygen-com/hyperframes/pull/10478>
- <https://github.com/Alexmacapple/frameforge/pull/94>
