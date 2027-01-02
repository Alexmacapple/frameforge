# Voix et réglages validés par l'auteur

Correctif de l'[issue nº 134](https://github.com/Alexmacapple/frameforge/issues/134), parti de la révision `588b613`. Rouge : `fd9f459`. Vert : `2dd8f42`.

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

Le script est en annexe. À `2dd8f42`, il ajoute, pour la voix B : `speed attendu 1, lu 1.3` et `voice attendu "A", lu "B"`.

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

Le test `TransmisTests` lit, sur de faux moteurs, ce que chaque adaptateur donne au sien, et le compare au rapport : voix, langue, débit et graine pour Kokoro ; voix, langue et graine pour Libra-TTS ; enregistrement, langue et graine pour Qwen3-TTS.

## Règles du contrôle

- Toute clé du rapport est un réglage, sauf `clips` et, sur un clip, les dix mesures de la constante `MEASURES` (nom, texte, durée, empreinte, niveaux). Une clé inconnue n'est donc pas ignorée : tant que la fiche ne la porte pas, elle donne `UNVERIFIED`.
- Un réglage écrit sur un clip prime sur celui du film.
- Un réglage présent d'un seul côté donne `UNVERIFIED`. Voix, langue et débit sont exigés : écrits d'aucun côté, ils donnent aussi `UNVERIFIED`.
- Le clip présent doit porter l'empreinte que le rapport lui donne. Sinon le rapport ne décrit pas ce clip : `UNVERIFIED` ici, et `FAIL` dans le contrôle `synthese`, qui existait déjà.
- 1 et 1.0 sont égaux. Une autre écriture du même mot, un nombre écrit comme un texte, `true`, `null` ou une liste ne prouvent rien : `UNVERIFIED`.
- `debit_voix` rend `NOT_APPLICABLE` quand toutes les phrases viennent de Libra-TTS ou de Qwen3-TTS, sans débit écrit nulle part. Un débit demandé à l'un des deux reste `UNVERIFIED` : le dire sans objet cacherait une demande non honorée.

## Attaques essayées

« Avant » est le verdict du contrôle `synthese` à `588b613`, pour les mêmes clips et le même rapport. La fonction `compare` qui le rend n'a pas changé. « Après » est le verdict de `reglages_voix` à `2dd8f42` ; chaque ligne est tenue par un test de `test_reglages_voix.py`.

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
| Voix, langue ou débit absent des deux côtés | PASS | UNVERIFIED |
| Majuscules, espaces, accents décomposés | PASS | UNVERIFIED |
| Nombre écrit comme un texte, `true` pour 1 | PASS | UNVERIFIED |
| Clip décrit deux fois | PASS | UNVERIFIED |
| Débit demandé à Libra-TTS | PASS | UNVERIFIED |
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
| Réglage cité d'aucun côté, sauf voix, langue et débit | PASS | PASS, limite |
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

**Conséquence** : sans voix validée, un film ne peut plus obtenir le code de sortie 0 de la recette. Il reste au code 2.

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
- **La valeur lue** est recopiée telle quelle dans le rapport de recette. Nos synthèses n'écrivent aucun chemin dans leur rapport ; un rapport fait à la main pourrait en contenir un.
- **Comparer deux rendus** : `comparer_rendus.py` signale une fiche dont la narration a changé. Poser la référence avant de copier le dossier « avant ».

## Ce qui reste UNVERIFIED

- Le rejeu avec les vrais moteurs Kokoro, Libra-TTS et Qwen3-TTS. Ils n'ont pas été lancés : la mémoire de la machine était presque pleine.
- L'écoute : timbre, débit entendu, intonation. Un nom de voix et une empreinte ne prouvent pas un timbre.
- La lecture du rapport de recette avec VoiceOver.

## Ce que l'issue nº 135 peut réutiliser

- `voice_settings` dit ce que l'auteur a choisi pour une phrase. Garder une autre prise, c'est changer ce champ : sans ce choix écrit, une prise faite avec une autre graine donne `FAIL`.
- Une prise peut écrire ses propres réglages sur son clip, dans le rapport : `compare_settings` les lit déjà.
- `MEASURES` sépare les mesures d'un clip de ses réglages. Une nouvelle mesure écrite dans le rapport est à y ajouter, sinon elle passe pour un réglage non validé.
- À traiter par #135 (déduction, lue dans `narration_paths.py`) : `to_say` compare les réglages du film, pas ceux d'un clip, et `deposit` récrit l'entrée du clip refait. Corriger plus tard le texte d'une phrase dont la prise a ses propres réglages la ramènerait aux réglages du film. La recette le signalerait alors.

## Relevés

Mac Studio, Python 3.12.14, depuis `"$(git rev-parse --show-toplevel)"/experiments/2026-11-23-macbook-pro/film-chain`.

```bash
python3 -B -m unittest test_reglages_voix test_fiche_checks
```

- Rouge, `fd9f459` : 64 tests, `FAILED (failures=86)`, aucune erreur. Les échecs sont comptés par sous-cas.
- Vert, `2dd8f42` : 64 tests, `OK`.
- Suite complète à `2dd8f42`, une fois : 558 tests, `OK (skipped=19)`. Trois de ces sauts sont de mon fait : `RealSynthesisTests`, dans `test_synthesize_libra.py` et `test_synthesize_qwen.py`, charge les vrais moteurs quand ils sont installés, et a été sauté en mémoire. Les 16 autres existaient à `588b613`.

Les mutations des contrôles ajoutés sont déclarées dans `mutants_outils.py`, sauf celles que `mutation_check.py` fabrique seul. Chaque contrôle a été retiré en mémoire : au moins une assertion échoue à chaque fois, sans erreur. `mutation_check.py` lui-même n'a pas été lancé : son résultat reste `UNVERIFIED`.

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
    valide = {"voice": "A", "lang": "fr", "speed": 1}
    fiche = {"scenes": [{"scene_id": "s1", "narration": {**clip, "voice_settings": valide}}]}
    (film / "provenance-manifest.json").write_text(json.dumps(fiche))
    clip["sha256"] = sha256((film / "voice1.wav").read_bytes()).hexdigest()
    for nom, debit in (("A", 1), ("B", 1.3)):
        rapport = {"voice": nom, "lang": "fr", "speed": debit, "clips": [clip]}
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

À partir de `2dd8f42`, avec les clips des films présents en local.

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
