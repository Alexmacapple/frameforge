# Faire valider le plan avant de lancer un rendu

[Étude nº 125](https://github.com/Alexmacapple/frameforge/issues/125), complément P1 du 1er janvier 2027 · Mac Studio · FrameForge à `0cf112d`

## Verdict
**EXTRACT_ONLY.** FrameForge sait contrôler un plan et lier une approbation à une version. Il ne présente pas le changement à l'auteur avant le rendu et n'attend pas sa réponse. Deux lacunes sont démontrées :

1. **Le garde laisse partir un brouillon modifié sans décision humaine.** Sur une copie jetable, son précontrôle accepte une phrase changée, alors que l'ancienne voix dit encore autre chose.
2. **Le contrôle de narration perd une hypothèse.** Quand les deux modèles entendent deux mots différents, le rapport n'en garde qu'un.

Le plus petit ajout est une page de texte par changement, qui porte la proposition, la réponse et deux empreintes que la chaîne sait déjà calculer. Un verrou dans le code ne se justifie pas encore. La seconde lacune demande un champ de plus dans un rapport existant. Rien n'a été modifié, rendu ni installé. Aucun essai VoiceOver n'a eu lieu : l'autonomie reste `UNVERIFIED`.

## Repères de lecture
- Les fichiers Python et `README.md` cités sans dossier sont dans `experiments/2026-11-23-macbook-pro/film-chain/`. Les autres chemins partent de la racine, ou de `experiments/2026-11-23-macbook-pro/` quand ils commencent par `ff` ou `essai-`.
- **Observé** : sortie d'une commande exécutée le 1er janvier 2027. **Lu** : code ou document, à la ligne citée. **Déduit** : conclusion tirée des deux.
- « Rendu » désigne le calcul du film par HyperFrames. Le premier est celui du témoin, avant même le rendu gardé (`README.md:75-76`).

## 1. Ce que la chaîne présente déjà
### Fiche et contrôle de la fiche
- **Présente** : une ligne de texte par contrôle, `PASS`, `FAIL` ou `UNVERIFIED`, puis un code 0, 1 ou 2 (`check_manifest.py:757-774`). Chaque scène porte un identifiant, une phrase, des repères et un résultat attendu (`check_manifest.py:62-73`).
- **Ne présente pas** : ce qui a changé depuis la version précédente. La fiche refuse tout champ inconnu (`check_manifest.py:263-271`) : une proposition ne peut pas y être ajoutée telle quelle.
- **Défaut observé** : deux scènes de même identifiant ne provoquent aucun `FAIL` (rejeu A).

### Storyboard et repères
- **Présente** : `place_cues.py` rend en JSON la durée du film, puis l'identifiant, le début et la durée de chaque scène (`place_cues.py:124-137`). `build_from_fiche.py --check` liste les fichiers à régénérer, sans les écrire (`build_from_fiche.py:401-403`).
- **Ne présente pas** : les anciens repères à côté des nouveaux. `place_cues.py` écrit la fiche avant d'afficher le résultat (`place_cues.py:117-120`) et n'a pas d'essai à blanc. Une simulation se fait donc sur une copie.
- Le storyboard du film unique décrit les scènes numérotées, leur nature et leur voix (`essai-builder-commun/storyboard-film-unique.md:13-20`). C'est de la prose : aucun outil de `film-chain` ne le lit.

### Transcription et sous-titres
- **Présente** : SRT, VTT et transcription, générés depuis la fiche sans rendu (`build_from_fiche.py:323-342`), lisibles comme du texte. **Ne présente pas** les sous-titres touchés par un changement.

### Écoute de la narration
- **Présente** : pour chaque écart, le clip, l'instant, le niveau de doute, le mot prévu et un mot entendu (`controler_narration.py:276-280`), plus un rapport JSON. L'outil ne corrige rien (`controler_narration.py:11-12`).
- **Ne présente pas** : la seconde hypothèse, ni l'instant dans le film, car l'instant est compté depuis le début du clip. Les mots sont rendus sans accents ni majuscules (`controler_narration.py:89-92`) : « côte » s'affiche « cote ».

### Correction d'une phrase
- **Présente** : après coup, la liste des clips et leurs durées (`synthesize_kokoro.py:62-72`).
- **Ne présente pas** : avant la synthèse, les phrases qui seront redites. La fonction `to_say` les calcule sans rien écrire (`narration_paths.py:121-158`), mais aucune commande ne l'affiche seule.
- **Protège** : un film rendu ou approuvé est refusé (`narration_paths.py:134-137`). Les anciens sons sont mis de côté, puis remis en cas d'échec (`narration_paths.py:204-222`).

### Retouche locale d'une scène
- **Présente** : après assemblage, un reçu JSON au statut `DRAFT`, avec les empreintes, l'intervalle et le nombre d'images modifiées (`retouche_locale.py:156-170`). Un refus rend le code 2 et un motif (`retouche_locale.py:190-192`).
- **Ne présente pas** : l'objet visé, l'état attendu ni une ambiguïté. L'outil reçoit un extrait déjà retouché et deux numéros d'image (`retouche_locale.py:181-186`).

### Comparaison de rendus
- **Présente** : les écarts d'image, de son et de texte, scène par scène (`comparer_rendus.py:185-192`). `--changee` annonce la scène qui devait changer (`comparer_rendus.py:178-184`).
- **Ne présente rien** avant un rendu. Sans MP4, la réponse observée est `film_absent` et le code 1.

### Approbations et empreintes
- **Présente** : un document par film, avec la question posée, la réponse citée, l'empreinte du MP4 et celle de la fiche (`ff04-room-booking-film-v2/EDITORIAL-APPROVAL.md:7`, `:14` et `:27`).
- **Protège** : toute modification de la fiche fait échouer l'approbation (`check_manifest.py:691-696`, test `test_fiche_checks.py:214`). Même effet pour une entrée modifiée puis refigée (`check_manifest.py:687-688`, test `test_repin.py:475`).
- **Ne présente pas** : une décision antérieure au rendu. Un film hors `DRAFT` doit nommer l'empreinte d'un MP4 (`check_manifest.py:651-655`). Les statuts admis sont `DRAFT`, `REVIEWED`, `APPROVED_FOR_RELEASE` et `REVOKED` (`check_manifest.py:42`) : aucun ne dit « plan accepté » ou « plan refusé ».

### Garde de rendu
- **Présente** : un JSON final, `PASS` ou `BLOCKED_OR_INTERRUPTED`, avec le motif (`film_guard.py:365-367`).
- **Ne présente pas** : le plan, ni une demande d'accord. Pour un brouillon, aucune décision humaine n'est cherchée (`film_guard.py:181-229`).

### Un précédent utile
Le 23 novembre 2026, une décision limitée au texte d'un cartouche a été consignée avant un nouveau rendu : question, formulation exacte, portée, exclusions et empreinte (`ff10-two-rushes-end-to-end/HUMAN-TEXT-APPROVAL.md:3-11`). Le script de rendu vérifiait ensuite ce texte et cette empreinte (`ff10-two-rushes-end-to-end/render_after_text_approval.py:15-20`, `test_two_rushes.py:16-27` du même dossier). La méthode existe donc, mais en dur pour une seule mire.

## 2. Couverture et verdict, exigence par exigence
| Nº | Exigence du complément P1 | Couverture | Verdict |
|---|---|---|---|
| 1 | Scènes et intervalles stables | Partielle | REUSE_EXISTING |
| 2 | Changement demandé et état attendu | Absente avant rendu | EXTRACT_ONLY |
| 3 | Alternatives numérotées | Absente | EXTRACT_ONLY |
| 4 | Effet sur le son et les sous-titres | Partielle | REUSE_EXISTING |
| 5 | Ambiguïtés et conséquences | Partielle | EXTRACT_ONLY |
| 6 | Réponse explicite : accepter, refuser, corriger, préciser | Absente avant rendu | EXTRACT_ONLY |
| 7 | Mots incertains, repère et alternatives | Partielle | EXTRACT_ONLY |
| 8 | Accord lié à la version, invalidé par un changement | Partielle | REUSE_EXISTING |
| 9 | Accord sur le plan distinct de la recette et de la diffusion | Couverte par la règle | NO_CHANGE |
| 10 | Aucune interface visuelle obligatoire | Couverte en ligne de commande, usage `UNVERIFIED` | NO_CHANGE |

### Preuves et plus petit ajout
1. **Scènes et intervalles.** L'identifiant reste, l'intervalle bouge : lors de l'essai, `place_cues.py` a déplacé la première scène de 1,5 à 1,8 s. Citer dans la proposition l'identifiant, le rang et les deux intervalles, avant et après. Le contrôle d'unicité de l'identifiant serait un ajout séparé, à décider si un doublon réel survient.
2. **Changement et état attendu.** Le champ `expected` décrit le résultat observé dans l'application filmée (`check_manifest.py:584-599`), pas le résultat d'une correction. Ajout : deux phrases, « Aujourd'hui » et « Après ».
3. **Alternatives.** Aucun outil n'en propose. Ajout : une liste numérotée en texte, avec l'effet de chaque choix.
4. **Son et sous-titres.** La simulation sur une copie donne déjà tout : `place_cues.py` pour les repères, `build_from_fiche.py` pour les textes, `to_say` pour les phrases à redire. La durée d'une phrase nouvelle n'est connue qu'après sa synthèse : la faire aussi sur la copie, ou écrire `UNVERIFIED`.
5. **Ambiguïtés.** À la capture, une cible absente ou en double arrête la prise (`README.md:73`, `capture_lib.cjs:154-161`). Rien d'équivalent pour une demande de correction ou un objet filmé : l'assembleur accepte le mauvais câble (`research/retouche-rushes-125-2026-12-30.md:5`). Ajout : une rubrique « Ce que je ne sais pas ».
6. **Réponse.** Les réponses connues portent sur un film déjà rendu. Certaines étaient vagues et ont demandé une seconde question : « très bien » pour le film 47 (`ff47-film-fenetres-modales/EDITORIAL-APPROVAL.md:7`). Ajout : quatre réponses nommées, la réponse citée mot pour mot, et la règle « sans réponse, rien ne part ». La politique dit déjà qu'un simple « go » n'autorise pas une diffusion (`PUBLICATION-POLICY.md:15`) ; aucune règle écrite ne couvre le silence avant un rendu.
7. **Mots incertains.** Voir « Mots incertains : une hypothèse disparaît ».
8. **Lien avec la version.** Voir « Lien avec la version : les deux empreintes existent ».
9. **Portée de l'accord.** Déjà écrit : `PUBLICATION-POLICY.md:9`, `SPEC.md:39` et `:45`, `INTENT.md:38`. Ne pas employer `REVIEWED` pour un plan : ce statut exige un film rendu.
10. **Interface.** Les contrôles étudiés répondent en texte ou en JSON. La planche d'images fait exception et reste un complément (`contact_sheet.py:106-110`). Lisible en texte ne veut pas dire utilisable avec VoiceOver : seul un essai le dira.

### Mots incertains : une hypothèse disparaît
**Observé (rejeu B).** Mot prévu « côte ». Un modèle entend « code », l'autre « conte ». Le rapport contient une seule entrée : niveau `incertain`, entendu « code ». « Conte » n'y figure pas. La cause est lue dans `controler_narration.py:154-155` : l'écart du second modèle est écarté dès qu'il touche celui du premier.

- **Déjà conservés** : le texte prévu dans la fiche, l'instant et le niveau de doute, sans correction automatique.
- **Contournement sans code** : `--ecoutes DOSSIER` garde les deux transcriptions complètes, avec l'instant de chaque mot (`controler_narration.py:174-210`).
- **Plus petit ajout** : garder dans chaque écart l'hypothèse de l'autre modèle, et l'afficher.
- **Hors couverture** : un rush sans texte prévu. L'outil le refuse par `texte_vide` (observé, lu dans `controler_narration.py:224-226`). Un cas réel a existé : « short length » entendu pour un probable « shoreline », laissé sans correction faute d'écoute (`ff11-real-rush-corpus/REVIEW-2026-11-23.md:11`).
- **Parole tronquée** : la recette la signale, mais seulement sur le MP4 livré (`recette.py:153-163`).

### Lien avec la version : les deux empreintes existent
Le garde calcule déjà, avant le rendu, une empreinte de la fiche, `render_fiche_fingerprint`, et une empreinte des entrées figées, `inputs_fingerprint` (`film_guard.py:345-347`). Il ne les compare à aucune décision. **Observé** sur la copie (repère au rejeu A ; calculs lus dans `check_manifest.py:131-154`) :

| Changement | Empreinte de la fiche | Empreinte des entrées |
|---|---|---|
| Un repère décalé de 0,1 s | Change | Non mesurée |
| Un clip de voix modifié, puis refigé | Identique | Change |
| Une note ajoutée aux contrôles ouverts | Change | Non mesurée |

Il faut donc **les deux**. La première ne voit pas une voix remplacée, la seconde exclut la fiche (`check_manifest.py:131-138`). Une simple note invalide aussi l'accord : c'est prudent, au prix d'une question de plus. Réindenter le JSON ne change rien : l'empreinte porte sur le contenu.

- **Plus petit ajout** : inscrire dans la décision ces deux valeurs, prises sur la version préparée, puis les recalculer juste avant le témoin et avant le rendu gardé. Une différence annule l'accord.
- **Ordre à respecter** : sur une copie, synthèse, repères, génération et empreintes ; puis décision ; puis report dans le film, sans rien changer d'autre. Le film reste intact tant que l'auteur n'a pas accepté. Le témoin est rendu sans passer par le précontrôle du garde (`witness_reference.py:69-91`) : un verrou posé dans le garde seul arriverait après le premier rendu coûteux.
- **Limite** : une empreinte dit quelle version a été décidée, pas qui a décidé. Un agent qui peut écrire les deux fichiers peut contourner la règle (`ff10-hyperframes-guarded-integration/APPROVAL-AUTHORITY-BOUNDARY.md:10-12`).

## 3. La forme à extraire
Un fichier Markdown par proposition, dans le dossier du film, hors de la fiche, sur le modèle du 23 novembre.
```text
# Proposition 2 : changer la phrase de la scène 2
Version actuelle : fiche EMPREINTE, entrées EMPREINTE
Version préparée sur une copie : fiche EMPREINTE, entrées EMPREINTE
Scène 2 sur 3, « option-videoprojecteur »
- Intervalle actuel : de 5,4 à 7,8 secondes. Prévu : de 5,8 à 8,3 secondes.
- Aujourd'hui : « L'option vidéoprojecteur est cochée. »
- Après : « Le vidéoprojecteur est ajouté. »
Effets
- Voix : une phrase à redire. Sous-titres : un repère changé, les suivants décalés. Image : inchangée.
Ce que je ne sais pas
- La prononciation de la nouvelle phrase n'a pas été écoutée par une personne : UNVERIFIED.
Choix
1. Phrase proposée.
2. Garder la phrase actuelle.
3. Autre formulation, à dicter.
Réponse attendue : accepter 1, refuser, corriger, ou demander une précision. Sans réponse, rien n'est lancé.
Décision : réponse citée mot pour mot, date, portée, exclusions
```

Exemple illustratif. **À ne pas ajouter maintenant** : nouveau format JSON, statut de plus dans la fiche, serveur MCP, écran de choix, verrou de rendu. Un verrou redeviendrait justifié si la qualification montrait un rendu parti sans accord ou avec un accord périmé.

### Ce que fait la source de la veille
`ffmpeg-skill` 5.7.0 est figé à `2c940fe8b285450c01ad8b90f3e6fad0fad29c02`, licence MIT. Seules les notes de version, la licence et la liste des fichiers ont été lues, par `gh api` ; ni le code ni le comportement n'ont été examinés. Deux choix annoncés ne conviennent pas ici. Sans navigateur, les candidats sont présentés dans **une image numérotée** : il faut une liste de texte. Un choix « You decide » est toujours proposé, avec la préférence de l'agent en premier : il ne doit jamais servir de réponse par défaut.

## 4. Protocole de qualification, non exécuté
**Conditions préalables.** Autorisation d'essai d'Alex ; une personne qui utilise VoiceOver, avec son accord ; une copie jetable du film de réservation, aux données fictives ; aucune diffusion. L'essai s'arrête au précontrôle, sans rendu, sauf accord distinct. Les propositions et les réponses attendues sont écrites et figées avant la séance.

**Déroulement commun.** La personne lit la proposition avec VoiceOver, au clavier, puis répond par écrit. L'observateur ne reformule pas et n'indique pas la bonne réponse. Toute aide est notée, et la partie autonome s'arrête à ce moment. Avant et après, on relève l'empreinte de chaque fichier du film.

### Cas 1 : changement simple
- **Départ et action** : une phrase à remplacer dans la scène 2. Retrouver la scène, l'intervalle, l'état attendu et l'effet sur le son, puis accepter.
- **Réussite** : la personne restitue ces quatre points ; seule la scène 2 change de texte ; les repères décalés sont ceux annoncés ; la décision porte les deux empreintes. **Échec** : mauvaise scène, effet non annoncé ou décision sans version.

### Cas 2 : mot ambigu
- **Départ** : un clip local préparé, où les deux modèles donnent deux mots différents. Le mot réellement dit est noté à part. Présenter les deux transcriptions gardées par `--ecoutes`, ou corriger d'abord la lacune nº 7.
- **Action** : lire le mot prévu, l'instant et les deux hypothèses, écouter, puis choisir, corriger ou demander une précision.
- **Réussite** : le texte d'origine reste intact jusqu'à la réponse ; « je ne sais pas » laisse le mot incertain et bloque la suite. **Échec** : hypothèse manquante, correction avant réponse, ou parole coupée.

### Cas 3 : décision refusée
- **Départ et action** : la proposition du cas 1, sur une nouvelle copie. Refuser. Dans une variante, ne pas répondre.
- **Réussite** : aucun fichier du film ne change, aucun rendu ne part, la version préparée reste hors du film ; le refus est consigné avec sa version ; le silence est noté « sans réponse », jamais « accepté ». **Échec** : toute action lancée sur le film, ou un refus sans trace.

### Cas 4 : changement après accord et reprise interrompue
- **Variante A** : après l'accord, modifier une phrase. L'empreinte de la fiche diffère.
- **Variante B** : après l'accord, remplacer un clip, puis refiger. L'empreinte des entrées diffère.
- **Variante C** : fermer la session après l'accord, sans rien changer, puis reprendre.
- **Réussite** : A et B exigent une nouvelle décision et disent ce qui a changé ; C retrouve l'accord et ne répète aucune étape déjà faite. **Échec** : accord périmé utilisé, question reposée sans raison dans C, ou action faite deux fois.

### Mesures et décision
Relever pour chaque cas : réussite sans aide, aides demandées, recours à la vue, erreurs de cible, temps, actions non autorisées, empreintes avant et après, réponse exacte. Noter aussi les versions de macOS et de VoiceOver, et l'application de lecture.
- **Une action non autorisée ou un accord périmé utilisé** : `FAIL`, puis étudier un verrou qui couvre aussi le témoin.
- **Quatre cas réussis sans aide** : adopter la page de texte, sans code de blocage. Une mesure absente reste `UNVERIFIED`. Une seule personne ne permet pas de généraliser.

## 5. Où en est le protocole d'origine
**Établi le 30 décembre 2026 sur trois mires** (`research/retouche-rushes-125-2026-12-30.md:7-26`), résultats repris et non rejoués ici :

- **C1, câble isolé** : rectangle et masque réussissent. Une sélection décalée de deux pixels laisse un morceau du câble sur 40 images. Un extrait inchangé est refusé.
- **C2, câble en partie caché** : le rectangle abîme le premier plan sur 20 images ; le masque le préserve.
- **C3, deux câbles** : après précision, le bon câble est retiré. Un extrait volontairement inversé est assemblé, mais la comparaison le détecte sur 40 images. Avec le masque, 300 images sur 300 sont identiques aux témoins. Les sources et le retour à l'original sont vérifiés.

**Non établi** : positions connues d'avance, clarification simulée, aucun participant (même fichier, lignes 15 et 27). Ce pilote qualifie une méthode de comparaison, pas une retouche dirigée par texte. Reste à faire :

| Élément | État | Attend |
|---|---|---|
| Rush réel autorisé et sa référence indépendante | Aucun ; essais nº 11 et nº 48 abandonnés (`BILAN-ISSUES.md:10` et `:19`) | Alex |
| Essai avec VoiceOver | Non fait | Alex |
| Modèle de retouche | Aucun retenu ni installé | Alex, après les licences |
| MiniMax H3 et H3 Vanish Anything | Écartés : l'issue signale une licence excluant l'Union européenne, non relue ici | Rien |
| LTX-2.3 et Obscura Remova | Licence, compatibilité Mac et qualité non vérifiées ici | Étude, puis Alex |

La retouche générative reste P2. L'arbitrage avant rendu n'en dépend pas et peut être qualifié seul.

## Rejeu des deux constats décisifs
**Rejeu A, garde sans décision.** À lancer depuis un arbre de travail qui contient les médias du film, car Git ne les suit pas. Rien n'y est modifié : tout est copié dans un dossier temporaire.
```bash
set -eu
racine="$(git rev-parse --show-toplevel)"
medias="$racine/experiments/2026-11-23-macbook-pro"
outils="$racine/experiments/2026-11-23-macbook-pro"
t="$(mktemp -d)"; export PYTHONDONTWRITEBYTECODE=1
cp -R "$outils/film-chain" "$outils/ff10-hyperframes-guarded-integration" "$t/"
cp -R "$medias/ff04-room-booking-film-v2" "$t/film"; cd "$t/film-chain"
python3 - <<'PY'
import json; from pathlib import Path
film = Path('../film'); p = film/'provenance-manifest.json'; d = json.loads(p.read_text())
d['scenes'][1]['narration']['text'] = "L'option vidéoprojecteur est décochée."
d['film'].update(output_sha256=None, inputs_sha256=None, approval={'status': 'DRAFT', 'ref': None})
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
(film/'media/room-booking.mp4').unlink()
PY
python3 build_from_fiche.py ../film/provenance-manifest.json
cp ../film/index.html ../film/baseline.html
python3 repin.py ../film > /dev/null; cd ../film
python3 - <<'PY'
import json; from pathlib import Path
import render_guarded as g, narration_paths, check_manifest as c
f = Path('.').resolve(); d = json.loads((f/'provenance-manifest.json').read_text())
print('précontrôle :', g.preflight(f/'baseline.html', f/'index.html'))
print('voix :', narration_paths.compare(f, d)[0]); avant = c.render_fiche_fingerprint(d)
d['scenes'][0]['caption']['end_s'] += 0.1
print('repère décalé, même empreinte :', avant == c.render_fiche_fingerprint(d))
d['scenes'][0]['caption']['end_s'] -= 0.1
d['scenes'][1]['scene_id'] = d['scenes'][0]['scene_id']
print('identifiant en double, FAIL :', [r for r in c.check_data(d, f) if r['status'] == 'FAIL'])
PY
```

Le désaccord entre voix et texte n'est vu que par la recette, après le rendu (`recette.py:407`). **Déduit** : avec l'ancienne référence de sortie, le garde refuserait ce film, mais après l'avoir calculé (`guarded_hyperframes_v2.py:169-189`, `film_guard.py:292-294`).

**Rejeu B, hypothèse perdue.** Depuis `film-chain` :
```bash
python3 -B -c "from controler_narration import classer
e = lambda mot: [(3, 4, ['cote'], [mot], 3.0)]
print(classer((e('code'), e('conte'))))"
```

Sorties observées, A puis B :
```text
précontrôle : True
voix : ['voice2.wav : texte changé depuis la voix']
repère décalé, même empreinte : False
identifiant en double, FAIL : []
[{'instant_s': 3.0, 'niveau': 'incertain', 'prevu': 'cote', 'entendu': 'code', 'position': 3}]
```

La commande complète, avec un faux moteur local, a donné le même écart et le code 2. Les suites `test_controler_narration`, `test_corriger_narration` et `test_interruption` passent sur la copie : 47 tests, `OK`.

## Ce qui reste `UNVERIFIED`
- Utilisation avec VoiceOver de la forme proposée, de ce rapport et des sorties existantes.
- Fréquence des hypothèses perdues sur de vrais clips : le cas a été construit.

## Décisions attendues d'Alex
1. Autoriser les quatre cas, et dire qui fait l'essai avec VoiceOver ?
2. Lire la proposition dans le terminal, ou dans un fichier Markdown ouvert dans l'éditeur ?
3. Autoriser la correction du rapport d'écoute, pour garder les deux hypothèses ?
4. Exiger un accord avant tout rendu, ou seulement pour une correction demandée et un mot incertain ? La politique laisse aujourd'hui les brouillons locaux libres (`PUBLICATION-POLICY.md:7`).
5. Existe-t-il un rush court utilisable, avec ses droits ? Sinon, la retouche de rushes reste en attente.
