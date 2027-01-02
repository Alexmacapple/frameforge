# Voix et réglages validés par l'auteur

Correctif de l'[issue nº 134](https://github.com/Alexmacapple/frameforge/issues/134), parti de la révision `588b613`. Premier correctif : rouge `fd9f459`, vert `2dd8f42`. Reprise après vérification, en deux temps : rouge `0a6f35e` et vert `c2c8336` pour les constats, rouge `4c35246` et vert `73d4fa2` pour les défauts voisins. Sauf mention contraire, ce rapport décrit `73d4fa2`.

Trois sortes d'affirmations sont séparées : les faits observés, avec leur commande ou leur fichier ; les déductions, annoncées comme telles ; ce qui reste `UNVERIFIED`.

## Résultat

- La recette rend un contrôle de plus, `reglages_voix`. Il compare, phrase par phrase, les réglages annoncés par `narration-synthesis.json` à ceux que l'auteur a écrits dans la fiche.
- Écart entre deux mots ou deux nombres : `FAIL`, avec la scène, le réglage, la valeur attendue et la valeur lue.
- Preuve absente, dont toute fiche sans voix validée : `UNVERIFIED`.
- Le contrôle porte sur la provenance annoncée. Il n'écoute rien : timbre, débit entendu et intonation restent `UNVERIFIED`.

## Défaut reproduit

L'essai de l'issue, rejoué à `588b613` sur le Mac Studio, Python 3.12.14 : même clip, même empreinte, seules les métadonnées du rapport changent.

```text
A 1 compare : ([], [])
B 1.3 compare : ([], [])
correction demandée avec A / 1 : autre_voix_ou_reglage:speed
```

La comparaison de la narration ne voit rien. La correction, elle, refuse déjà l'autre voix : ce refus n'est pas touché.

Le script est en annexe. À `73d4fa2`, il ajoute, pour la voix B : `speed attendu 1, lu 1.3` et `voice attendu "A", lu "B"`.

Au commit rouge, la même situation est jouée par la recette, avec des clips et des rapports sortis des trois synthèses. Deux motifs d'échec : la fiche n'a pas de place pour la voix validée, et la recette ne signale rien.

## Où se lit la référence

**Emplacement retenu** : `scenes[].narration.voice_settings`, dans la fiche `provenance-manifest.json`. Champ facultatif, un objet de mots et de nombres.

Raisons :

- La fiche est écrite par l'auteur ; le rapport est écrit par la synthèse. Aucun outil n'écrit `voice_settings` : `git grep -n voice_settings -- '*.py'` ne montre, hors des tests, que deux lecteurs, `check_manifest.py` et `narration_paths.py`.
- La fiche est déjà découpée par scène : chaque personnage garde sa voix.
- L'approbation la protège déjà. Le document de validation d'un film `REVIEWED` porte l'empreinte du contenu de la fiche ; `check_manifest.py` refuse une fiche qui n'y correspond plus.
- Les autres outils la transportent sans changement : aucune nouvelle lecture, aucun nouveau fichier.

Emplacements écartés :

- **Le rapport de synthèse lui-même**, ou son ancienne version rangée dans `local/voix-remplacees` : il sort du moteur, le contrôle se comparerait à lui-même.
- **Les constantes des scripts** (`VOICE`, `SPEED`) : c'est ce qu'il faut contrôler.
- **`EDITORIAL-APPROVAL.md`** : 34 documents sur 36 ont une ligne « Voix libra-tts » ou « Voix Kokoro » (`git grep -l 'Voix libra-tts\|Voix Kokoro' -- '*EDITORIAL-APPROVAL.md' | wc -l`). C'est du texte libre, pour le film entier, sans révision, écrit après le rendu.
- **`input-pins.json`** : aucun ne cite le rapport de voix (`git grep -l narration-synthesis -- '*input-pins.json'` ne rend rien). L'y ajouter dirait que le rapport n'a pas bougé, pas qu'il est conforme à la demande, et `repin.py` le refigerait.
- **Un fichier à part**, comme `prononciation.json` : rien ne le lierait à l'approbation.
- **Un champ unique pour le film** : il ne dirait pas quelle voix revient à quel personnage.
- **Une empreinte des réglages** : elle dirait qu'il y a un écart, pas lequel.

## Ce que chaque synthèse règle vraiment

Lu dans les scripts à `2dd8f42`, et dans les bibliothèques installées pour Libra-TTS et Qwen3-TTS.

- **Kokoro** (`synthesize_kokoro.py`) : voix `ff_siwis`, langue `f`, débit 1,2, graine 20261123. Ce sont des constantes, sans option de commande. Le rapport écrit `voice`, `lang`, `speed` et `seed`. Il ne dit ni le moteur, ni le modèle, ni sa révision.
- **Libra-TTS** (`synthesize_libra.py`) : huit voix au choix, langue `fr`, graine 0, niveau visé. Le rapport écrit en plus le moteur, le commit du code, le modèle et sa révision. Les fichiers du modèle sont vérifiés par empreinte avant la synthèse ; le commit du code est une constante inscrite, pas une mesure. La bibliothèque accepte aussi un style et un rythme « lent » ou « rapide » : le script ne les transmet pas. Aucun débit chiffré.
- **Qwen3-TTS** (`synthesize_qwen.py`) : un enregistrement au choix, langue `french`, graine 0, niveau visé, silence final. Le rapport écrit en plus le moteur, le modèle, sa révision, le nom de la voix et l'empreinte de l'enregistrement. La bibliothèque a un paramètre `speed`, que sa documentation dit non pris en charge : le script ne le transmet pas.

Le test `TransmisTests` appelle chaque adaptateur avec un faux moteur et relève certains des paramètres qu'il lui donne : voix, langue, débit et graine pour Kokoro ; voix, langue et graine pour Libra-TTS ; enregistrement, langue et graine pour Qwen3-TTS. Il les compare à un rapport écrit à part, par la même synthèse avec un autre faux moteur. Il ne prouve ni une synthèse complète, ni le modèle qui a tourné.

## Règles du contrôle

- Toute clé du rapport est un réglage, sauf `clips` et, sur un clip, les dix mesures de la constante `MEASURES` (nom, texte, durée, empreinte, niveaux).
- La constante `SETTINGS` donne, pour chacune des trois synthèses, les réglages qu'elle écrit toujours dans son rapport. Chacun est exigé des deux côtés ; absent d'un côté ou des deux, il donne `UNVERIFIED`.
- Un réglage hors de cette liste n'est jamais validé, même égal des deux côtés : un débit pour Libra-TTS, un moteur nommé pour Kokoro, un style pour n'importe lequel. Un moteur absent de la liste ne valide rien. Deux mots ou deux nombres différents donnent `FAIL`, comme pour un réglage de la liste.
- Un réglage écrit sur un clip prime sur celui du film.
- Une entrée du rapport décrit un clip si son chemin réel est le sien, sans tenir compte de la casse ni de la forme des accents. Deux entrées pour un clip : `UNVERIFIED`. Une autre entrée qui porte la même empreinte, ou qui mène au même fichier par un lien dur, avec d'autres réglages : `UNVERIFIED`, sauf écart prouvé sur le clip lui-même.
- Chaque entrée est lue seule. Une entrée mal formée est nommée par son rang ; les autres scènes sont jugées. Le contrôle `synthese` suit la même règle.
- Le clip présent doit porter l'empreinte que le rapport lui donne. Sinon le rapport ne décrit pas ce clip : `UNVERIFIED` ici, et `FAIL` dans le contrôle `synthese`, qui existait déjà.
- 1 et 1.0 sont égaux, sans tolérance. Un accord ou un écart demande, des deux côtés, un nombre fini pour le débit, la graine, le niveau visé et le silence final, et un mot lisible pour les autres réglages de la liste. Un mot lisible, blancs en bord retirés, a au moins une lettre ou un chiffre et aucun caractère non imprimable au sens de Python. Le reste donne `UNVERIFIED`, même écrit à l'identique des deux côtés.
- Une voix dont le nom contient « humain » est une prise humaine : elle n'est jamais validée.
- Le détail ne recopie qu'un nombre ou un mot simple d'un réglage de l'une des trois listes, de 64 caractères au plus, et « enregistrement humain ». Le reste est annoncé par sa nature.
- `debit_voix` rend `NOT_APPLICABLE` quand toutes les phrases viennent de Libra-TTS ou de Qwen3-TTS, sans débit écrit nulle part. Un débit demandé à l'un des deux reste `UNVERIFIED`, que le rapport l'annonce ou non : le dire sans objet cacherait une demande non honorée.

## Attaques essayées

« Avant » est le verdict du contrôle `synthese` à `588b613`, pour les mêmes clips et le même rapport. Depuis la reprise, la fonction `compare` qui le rend lit chaque entrée seule ; elle donne le même résultat qu'à `588b613` sur les fiches du dépôt (script en annexe). « Après » est le verdict de `reglages_voix` à `73d4fa2` ; chaque ligne est tenue par un test de `test_reglages_voix.py`. Les cas ajoutés par la reprise ont leur propre section.

| Attaque ou témoin | Avant | Après |
|---|---|---|
| Témoin conforme, trois synthèses | PASS | PASS |
| Plusieurs voix, chacune respectée | PASS | PASS |
| Phrase corrigée avec `--corriger` | PASS | PASS |
| Vitesse changée puis validée dans la fiche | PASS | PASS |
| 1.0 pour 1 | PASS | PASS |
| Autre voix annoncée | PASS | FAIL |
| Vitesse 1,3 annoncée au lieu de 1,2 | PASS | FAIL |
| Autre langue, graine, modèle, révision ou commit | PASS | FAIL |
| Autre moteur, même nom de voix, Libra-TTS et Qwen3-TTS | PASS | FAIL |
| Autre enregistrement sous le même nom de voix | PASS | FAIL |
| Vitesse changée pour une seule scène | PASS | FAIL |
| Réplique dite avec la voix d'un autre personnage | PASS | FAIL |
| Synthèse annoncée à la place d'une prise humaine | PASS | FAIL |
| Vitesse changée dans le code de Kokoro | PASS | FAIL |
| Moteur ajouté au rapport de Kokoro, même voix | PASS | UNVERIFIED |
| Réglage absent du rapport, ou de la fiche | PASS | UNVERIFIED |
| Réglage que la synthèse écrit toujours, absent des deux côtés | PASS | UNVERIFIED |
| Majuscules, espaces, accents décomposés | PASS | UNVERIFIED |
| Nombre écrit comme un texte dans le rapport, `true` pour 1 | PASS | UNVERIFIED |
| Clip décrit deux fois sous le même nom | PASS | UNVERIFIED |
| Débit demandé à Libra-TTS, absent du rapport | PASS | UNVERIFIED |
| Fiche sans voix validée | PASS | UNVERIFIED |
| Scène ajoutée, sans voix validée | PASS | UNVERIFIED |
| Scène ajoutée, absente du rapport | UNVERIFIED | UNVERIFIED |
| Prise humaine, hors du rapport | UNVERIFIED | UNVERIFIED |
| Clip remplacé, rapport inchangé | FAIL | UNVERIFIED |
| Rapport d'un autre film | FAIL | UNVERIFIED |
| Clip absent du dossier | UNVERIFIED | UNVERIFIED |
| Rapport absent | UNVERIFIED | UNVERIFIED |
| Rapport mal formé | UNVERIFIED | UNVERIFIED |
| Fiche et rapport d'un brouillon changés ensemble | PASS | PASS, limite |
| Clip remplacé et empreinte recopiée dans le rapport | PASS | PASS, limite |
| Clé écrite deux fois, la bonne valeur en dernier | PASS | PASS, limite |

Pour « clip remplacé » et « rapport d'un autre film », le `FAIL` d'origine est conservé : il vient du contrôle `synthese`, et la recette échoue toujours.

## Films du dépôt

Essai en mémoire sur les fiches suivies par Git, sans rien écrire (script en annexe) :

```text
81 avec la voix conforme PASS
4 avec la voix conforme UNVERIFIED
82 première scène en voix sam FAIL
3 première scène en voix sam UNVERIFIED
87 sans voix validée UNVERIFIED
```

Aucune fiche existante n'échoue. Les quatre films `UNVERIFIED` avec la voix conforme ont des phrases absentes de leur rapport de synthèse ; pour trois d'entre eux, c'est le cas de la première.

**Conséquence** : sans voix validée, un film ne peut plus obtenir le code de sortie 0 de la recette. Il reste au code 2 si aucun autre contrôle n'échoue, et au code 1 sinon.

Un film déjà approuvé ne peut pas recevoir `voice_settings` après coup sans nouvelle validation : sa fiche changerait, et `approval` échouerait. Aucune fiche existante n'a été modifiée.

## Ce qui empêche de changer la fiche et le rapport ensemble

- **Brouillon** : rien. Seule la relecture des deux fichiers, ou de leur historique Git, le montre.
- **Film `REVIEWED`** : la fiche changée ne correspond plus à l'empreinte écrite dans le document de validation, et la recette échoue. Ce refus existait ; `test_voice_validated_after_the_approval_invalidates_it` le vérifie pour ce champ.
- **Document de validation récrit aussi**, avec l'empreinte recalculée : rien ne l'empêche. C'est une trace humaine.

## Ce que le contrôle ne dit pas

- **Le son du MP4.** La recette compare les clips du dossier. Un brouillon rendu avec d'anciens clips n'est pas signalé par ce contrôle.
- **La vérité du rapport.** Rien dans un clip ne dit quelle voix l'a produit. Un rapport récrit à la main, empreinte comprise, est cru.
- **Le modèle de Kokoro**, absent de son rapport, et le texte de référence de Qwen3-TTS, dont seul l'enregistrement a une empreinte.
- **Les mesures d'un clip** (gain, niveaux, durée) : elles ne sont pas comparées ici.
- **Le moment de l'écart.** La synthèse ne lit pas `voice_settings` : une erreur de voix se voit à la recette, pas avant.
- **La vraisemblance des valeurs.** Un débit 0 ou une voix qui n'existe pas, écrits des deux côtés, donnent `PASS`.
- **Deux décimaux très proches.** Python lit un décimal en nombre flottant de 64 bits : `1.20000000000000001` se lit comme `1.2` et donne `PASS`. `1.20000000000001`, qui a 15 chiffres significatifs, donne `FAIL`. Déduction, tirée de ce format : deux nombres d'au plus 15 chiffres significatifs, de grandeur ordinaire, ne sont pas confondus.
- **Un marqueur de prise humaine écrit autrement.** « prise au micro », accompagné de réglages de synthèse des deux côtés, donne `PASS`. Une voix de synthèse nommée « surhumain » reste `UNVERIFIED`.
- **Une copie du clip décrite sans son empreinte.** `{"audio_ref": "copie.wav", "voice": "am_adam"}`, sans `sha256`, est ignorée : `copie.wav` est un autre fichier, que la fiche ne cite pas. Le clip lui-même garde son `PASS`.
- **L'écart d'un clip décrit deux fois.** Il n'est pas comparé : `UNVERIFIED`, même si les deux descriptions s'écartent de la fiche.
- **Un mot simple mais privé.** Un prénom donné comme voix est recopié dans le détail, comme le nom en un mot d'un réglage inconnu.
- **Comparer deux rendus** : `comparer_rendus.py` signale une fiche dont la narration a changé. Poser la référence avant de copier le dossier « avant ».

## Ce qui reste UNVERIFIED

- Le rejeu avec les vrais moteurs Kokoro, Libra-TTS et Qwen3-TTS. Ils n'ont pas été lancés : la mémoire de la machine était presque pleine.
- L'écoute : timbre, débit entendu, intonation. Un nom de voix et une empreinte ne prouvent pas un timbre.
- La lecture du rapport de recette avec VoiceOver.

## Reprise après la première vérification

Un vérificateur indépendant a refusé la version `2dd8f42`. Chaque ligne donne le constat, le test qui le tient dans `test_reglages_voix.py`, le résultat à `6e2e4c6` et à `73d4fa2`.

| Constat | Test | Avant | Après |
|---|---|---|---|
| Débit fictif, écrit des deux côtés, Libra-TTS et Qwen3-TTS | `test_setting_the_synthesis_does_not_send_is_never_validated` | PASS | UNVERIFIED |
| Clip décrit deux fois, sous deux écritures du chemin | `test_clip_described_twice_is_seen_whatever_path_is_written` | PASS | UNVERIFIED |
| Écart prouvé, et une autre entrée sans nom ou `null` | `test_malformed_entry_never_hides_a_proven_gap` | UNVERIFIED, écart perdu | FAIL, l'écart et l'entrée sont nommés |
| Valeur vide ou faite d'espaces dans le rapport | `test_value_that_says_nothing_is_not_a_certain_gap` | FAIL | UNVERIFIED |
| Débit `"1.2"` en texte des deux côtés | `test_same_value_of_the_wrong_nature_on_both_sides_is_unverified` | PASS | UNVERIFIED |
| Prise humaine avec des réglages de synthèse des deux côtés | `test_human_recording_with_synthesis_settings_is_unverified` | PASS | UNVERIFIED |
| Substitut Unicode isolé dans une valeur | `test_broken_unicode_never_prevents_the_report` | Plantage, aucun rapport | UNVERIFIED, rapport écrit |
| Objet, chemin ou phrase à la place d'une voix | `test_unexpected_value_is_named_without_being_copied` | Recopié en entier | Nature seule |
| Décimaux confondus par la lecture en flottant | `test_speed_has_no_tolerance` | PASS, non dit | PASS, limite écrite |
| Modèle et révision absents des deux côtés | `test_model_and_revision_missing_on_both_sides_are_unverified` | PASS | UNVERIFIED |
| Retrait non vu : autre apostrophe | `test_other_apostrophe_is_neither_accepted_nor_refused` | UNVERIFIED, sans test | UNVERIFIED, avec test |
| Retrait non vu : tolérance de 0,00001 sur le débit | `test_speed_has_no_tolerance` | FAIL, sans test | FAIL, avec test |
| Retrait non vu : réglage inconnu annoncé pour tout le film | `test_setting_the_synthesis_does_not_send_is_never_validated` | UNVERIFIED, sans test | UNVERIFIED, avec test |

La règle sur le modèle et la révision est étendue à tous les réglages que la synthèse écrit toujours, graine comprise. Un rapport Kokoro sans graine, qu'aucune de nos synthèses ne produit, ne donne donc plus `PASS`.

Voisins essayés, tenus par les mêmes tests et par ceux que la ligne cite :

| Voisin | Avant | Après |
|---|---|---|
| Chemin du second clip : `a/../`, `.//`, barre finale, casse, accents décomposés, absolu, lien symbolique, dossier lié | PASS | UNVERIFIED |
| Clip cité une seule fois, sous une de ces écritures | UNVERIFIED | PASS |
| Même empreinte sous un autre nom, autre voix (`test_same_sound_with_other_settings_elsewhere_is_unverified`) | PASS | UNVERIFIED |
| Deux phrases au même son et aux mêmes réglages (même test) | PASS | PASS |
| Scène retirée de la fiche, encore au rapport (même test) | PASS | PASS |
| Lien dur vers le clip, autre voix, sans empreinte (même test) | PASS | UNVERIFIED |
| Deux phrases liées au même fichier, mêmes réglages (même test) | PASS | PASS |
| Copie sous un autre nom, sans empreinte (`test_limits_that_still_pass_or_stay_unverified`) | PASS | PASS, limite |
| Réglage d'une autre synthèse, ou inconnu, égal des deux côtés | PASS | UNVERIFIED |
| Le même, présent d'un seul côté | UNVERIFIED | UNVERIFIED |
| Le même, différent des deux côtés | FAIL | FAIL |
| Moteur inconnu, tout le reste égal, débit compris (`test_unknown_engine_validates_nothing`) | PASS | UNVERIFIED |
| `clips` : `null`, nombre, texte ou objet | UNVERIFIED | UNVERIFIED, liste nommée |
| Entrée `null`, nombre, vrai, texte, liste ou objet vide, avec un écart ailleurs | UNVERIFIED, écart perdu | FAIL, entrée nommée |
| `audio_ref` : `null`, nombre, liste, objet, vide, espaces, caractère nul, substitut isolé, avec un écart ailleurs | FAIL, entrée passée sous silence | FAIL, entrée nommée |
| Rapport qui n'est pas un objet (`test_absent_or_malformed_report_is_unverified`) | UNVERIFIED | UNVERIFIED |
| Empreinte absente ou en liste sur une scène, écart sur l'autre | FAIL | FAIL |
| Clip que le disque refuse de lire, écart sur l'autre scène | UNVERIFIED, écart perdu | FAIL, scène nommée |
| `null`, liste, objet, vrai ou faux | UNVERIFIED | UNVERIFIED |
| Nombre infini ou non-nombre, espace sans chasse, tiret seul | FAIL | UNVERIFIED |
| Texte de 20 000 caractères, nombre de 401 chiffres | FAIL, recopié | FAIL, non recopié |
| Nom de réglage long, en phrase ou en chemin | UNVERIFIED, recopié | UNVERIFIED, non recopié |
| Nom de scène, de clip ou de film au substitut isolé, côté fiche | Plantage | UNVERIFIED, rapport écrit |
| Texte, prononciation ou clip changés, et une autre entrée mal formée ou incomplète : contrôle `synthese` (`test_malformed_entry_never_hides_a_changed_sentence_or_clip`) | UNVERIFIED, écart perdu | FAIL, l'écart et l'entrée sont nommés |
| Clip que le disque refuse de lire : contrôle `synthese` (même test) | Chemin du poste recopié | Clip nommé, sans chemin |
| Valeur de 64 puis 65 caractères, nom de réglage de 40 puis 41 | Recopiés | Recopiés à 64 et à 40 seulement |
| Deux moteurs dans un film, nom de fichier inhabituel, clip lié, voix nommée en plusieurs mots (`test_sound_films_with_unusual_names_or_engines_pass`) | PASS | PASS |

Les défauts de `synthese` et du substitut isolé dans le nom d'un clip ou du film existaient avant ce contrôle, à `588b613`. Ils sont fermés ici parce qu'ils touchent le même rapport de voix.

Les deux contrôles partagent maintenant la lecture des entrées (`entries`) et l'empreinte d'un clip (`fingerprint`). Le rapport reste ouvert deux fois et chaque empreinte calculée deux fois, une par contrôle : n'en garder qu'une changerait la signature de `compare`, que des tests existants appellent.

## Ce que l'issue nº 135 peut réutiliser

- `voice_settings` dit ce que l'auteur a choisi pour une phrase. Garder une autre prise, c'est changer ce champ : sans ce choix écrit, une prise faite avec une autre graine donne `FAIL`.
- Une prise peut écrire ses propres réglages sur son clip, dans le rapport : `compare_settings` les lit déjà.
- **Un nouveau réglage doit entrer dans `SETTINGS`**, pour la synthèse qui l'écrit. Sinon il reste `UNVERIFIED`, même égal des deux côtés. Un réglage de cette liste est exigé de tous les films de cette synthèse : un numéro de prise écrit seulement dans certains rapports demanderait une règle de plus.
- **Le rapport ne peut décrire qu'une prise par clip.** Une prise écartée, laissée dans `clips` sous le même chemin, rend la scène `UNVERIFIED`.
- `MEASURES` sépare les mesures d'un clip de ses réglages. Une nouvelle mesure écrite dans le rapport est à y ajouter, sinon elle passe pour un réglage non validé.
- À traiter par #135 (déduction, lue dans `narration_paths.py`) : `to_say` compare les réglages du film, pas ceux d'un clip, et `deposit` récrit l'entrée du clip refait. Corriger plus tard le texte d'une phrase dont la prise a ses propres réglages la ramènerait aux réglages du film. La recette le signalerait alors.

## Relevés

Mac Studio, Python 3.12.14, depuis `"$(git rev-parse --show-toplevel)"/experiments/2026-11-23-macbook-pro/film-chain`.

```bash
python3 -B -m unittest test_reglages_voix test_fiche_checks
```

- Premier correctif, rouge `fd9f459` : 64 tests, `FAILED (failures=86)`, aucune erreur. Les échecs sont comptés par sous-cas.
- Premier correctif, vert `2dd8f42` : 64 tests, `OK`.
- Reprise, rouge `0a6f35e` : 79 tests, `FAILED (failures=199)`, aucune erreur.
- Reprise, vert `c2c8336` : 79 tests, `OK`.
- Défauts voisins, rouge `4c35246` : 80 tests, `FAILED (failures=27)`, aucune erreur.
- Défauts voisins, vert `73d4fa2` : 80 tests, `OK`.

Suite complète, sans les deux classes `RealSynthesisTests`, qui chargent les vrais moteurs quand ils sont installés. Elles sont sautées en mémoire :

```bash
python3 -B - <<'FIN'
import sys, unittest

sys.path.insert(0, ".")
charger = unittest.TestLoader.loadTestsFromTestCase


def sans_moteur(self, classe):
    if classe.__name__ == "RealSynthesisTests":
        classe = unittest.skip("vrai moteur de voix")(classe)
    return charger(self, classe)


unittest.TestLoader.loadTestsFromTestCase = sans_moteur
unittest.main(module=None, argv=["unittest", *sys.argv[1:]])
FIN
```

Pour quelques modules seulement, écrire leurs noms après `python3 -B -`.


- `2dd8f42` : 558 tests, `OK (skipped=19)`.
- `c2c8336` : 573 tests, `OK (skipped=19)`.
- `73d4fa2` : pas de suite complète. Les huit modules qui lisent les outils changés depuis `c2c8336` ont été rejoués, avec le même saut : `test_reglages_voix`, `test_fiche_checks`, `test_corriger_narration`, `test_synthesize_kokoro`, `test_synthesize_libra`, `test_synthesize_qwen`, `test_recette` et `test_measure_audio`. Résultat : 192 tests, `OK (skipped=3)`.

Trois des 19 sauts viennent de ce choix. Les 16 autres demandent Playwright ou HyperFrames et existaient à `588b613`.

Les mutations des contrôles ajoutés sont déclarées dans `mutants_outils.py`, sauf celles que `mutation_check.py` fabrique seul. Celles de `narration_paths.py` et de `recette.py` qui portent sur le rapport de voix ont été essayées en mémoire avec `test_reglages_voix`, comme le retrait de chaque élément de `SETTINGS`, `NUMBERS` et `MEASURES` : une assertion échoue à chaque fois. Ce relevé n'est pas rejouable depuis le dépôt ; `mutation_check.py` lui-même n'a pas été lancé et son résultat reste `UNVERIFIED`.

## Annexe : essai de l'issue

Il tourne aussi à `588b613`, où la comparaison des réglages n'existe pas.

```bash
python3 -B - <<'FIN'
import json, sys, tempfile, wave
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, ".")
import narration_paths as voix

with tempfile.TemporaryDirectory() as dossier:
    film = Path(dossier)
    with wave.open(str(film / "voice1.wav"), "wb") as son:
        son.setparams((1, 2, 24000, 0, "NONE", ""))
        son.writeframes(b"\0\1" * 24000)
    clip = {"audio_ref": "voice1.wav", "text": "Bonjour."}
    valide = {"voice": "A", "lang": "fr", "speed": 1, "seed": 0}
    fiche = {"scenes": [{"scene_id": "s1", "narration": {**clip, "voice_settings": valide}}]}
    (film / "provenance-manifest.json").write_text(json.dumps(fiche))
    clip["sha256"] = sha256((film / "voice1.wav").read_bytes()).hexdigest()
    for nom, debit in (("A", 1), ("B", 1.3)):
        rapport = {"voice": nom, "lang": "fr", "speed": debit, "seed": 0, "clips": [clip]}
        (film / voix.REPORT).write_text(json.dumps(rapport))
        print(nom, debit, "compare :", voix.compare(film, fiche))
        if hasattr(voix, "compare_settings"):
            print(nom, debit, "compare_settings :", voix.compare_settings(film, fiche))
    fiche["scenes"][0]["narration"]["text"] = "Autre phrase."
    (film / "provenance-manifest.json").write_text(json.dumps(fiche))
    try:
        voix.to_say(film, valide, redo=True)
    except ValueError as refus:
        print("correction demandée avec A / 1 :", refus)
FIN
```

## Annexe : films du dépôt

À partir de `2dd8f42`, avec les clips des films présents en local. Mêmes nombres à `73d4fa2`.

```bash
python3 -B - <<'FIN'
import collections, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, ".")
import check_manifest
import narration_paths
from test_reglages_voix import VALIDES

racine = Path("../../..").resolve()
liste = ["git", "ls-files", "*provenance-manifest.json"]
fiches = subprocess.check_output(liste, text=True, cwd=racine).split()
compte = collections.Counter()


def juger(film, fiche):
    assert check_manifest.schema_problems(fiche) == []
    defauts, manques, _ = narration_paths.compare_settings(film, fiche)
    return "FAIL" if defauts else "UNVERIFIED" if manques else "PASS"


for nom in fiches:
    film = (racine / nom).parent
    fiche = json.loads((racine / nom).read_text("utf-8"))
    compte["sans voix validée", juger(film, fiche)] += 1
    rapport = film / narration_paths.REPORT
    if rapport.is_file():
        moteur = json.loads(rapport.read_text("utf-8")).get("engine")
        for scene in fiche["scenes"]:
            voix = VALIDES["libra" if moteur == "libra-tts" else "kokoro"]
            scene["narration"]["voice_settings"] = dict(voix)
        compte["avec la voix conforme", juger(film, fiche)] += 1
        fiche["scenes"][0]["narration"]["voice_settings"]["voice"] = "sam"
        compte["première scène en voix sam", juger(film, fiche)] += 1
for (cas, statut), nombre in sorted(compte.items()):
    print(nombre, cas, statut)
FIN
```

## Annexe : contrôle `synthese` avant et après

La fonction `compare` de `588b613` et celle de la révision courante, sur chaque fiche suivie par Git, avec les clips présents en local.

```bash
git show 588b613:./narration_paths.py > "${TMPDIR:-/tmp}/narration_588b613.py"
python3 -B - "${TMPDIR:-/tmp}/narration_588b613.py" <<'FIN'
import collections, importlib.util, json, subprocess, sys
from pathlib import Path


def charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


avant, apres = charger("avant", sys.argv[1]), charger("apres", "narration_paths.py")
racine = Path("../../..").resolve()
liste = ["git", "ls-files", "*provenance-manifest.json"]
compte = collections.Counter()
for nom in subprocess.check_output(liste, text=True, cwd=racine).split():
    film, fiche = (racine / nom).parent, json.loads((racine / nom).read_text("utf-8"))
    pareil = avant.compare(film, fiche) == apres.compare(film, fiche)
    compte["même résultat" if pareil else "résultat différent"] += 1
print(dict(compte))
FIN
```

```text
{'même résultat': 87}
```
