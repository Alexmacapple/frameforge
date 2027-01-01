# Faire valider le plan avant de lancer un rendu

[Étude nº 125](https://github.com/Alexmacapple/frameforge/issues/125), complément P1 du 1er janvier 2027 · Mac Studio · FrameForge à `0cf112d`, sources relues à `b97335c` (code identique entre les deux) · rapport corrigé le même jour après deux relectures indépendantes

## Verdict
**EXTRACT_ONLY**, inchangé après deux relectures. FrameForge sait contrôler un plan et lier l'approbation d'un film rendu à une version. La chaîne commune ne présente pas le changement à l'auteur avant le rendu et n'attend pas sa réponse. Deux lacunes sont démontrées :

1. **Le précontrôle du garde accepte un brouillon modifié sans décision humaine.** Sur une copie jetable, il accepte une phrase changée, alors que le rapport de synthèse rattache encore l'ancien texte au clip. Aucun rendu n'a été lancé, et le clip n'a pas été écouté.
2. **Le contrôle de narration perd une hypothèse.** Quand les deux modèles entendent deux mots différents, le rapport n'en garde qu'un.

Le plus petit ajout tient en deux courts fichiers de texte par changement : la proposition, puis la décision. La décision porte la réponse, l'empreinte de la proposition et deux empreintes que la chaîne sait déjà calculer. Un verrou dans le code ne se justifie pas encore. La seconde lacune demande un champ de plus dans un rapport existant. Aucun outil ni film n'a été modifié, rien n'a été rendu ni installé. Aucun essai VoiceOver n'a eu lieu : l'autonomie reste `UNVERIFIED`.

## Repères de lecture
- Les fichiers Python et `README.md` cités sans dossier sont dans `experiments/2026-11-23-macbook-pro/film-chain/`. Les autres chemins partent de la racine, ou de `experiments/2026-11-23-macbook-pro/` quand ils commencent par `ff` ou `essai-`.
- Les numéros de ligne valent pour la révision `b97335c` ; ils peuvent bouger si le code change ensuite.
- **Observé** : sortie d'une commande exécutée le 1er janvier 2027. **Lu** : code ou document, à la ligne citée. **Déduit** : conclusion tirée des deux.
- « Rendu » désigne le calcul du film par HyperFrames. Le premier est celui du témoin, avant même le rendu gardé (`README.md:75-76`).

## 1. Ce que la chaîne présente déjà
### Fiche et contrôle de la fiche
- **Présente** : une ligne de texte par contrôle, `PASS`, `FAIL` ou `UNVERIFIED`, puis un code 0, 1 ou 2 (`check_manifest.py:757-774`). Chaque scène porte un identifiant, une phrase, des repères et un champ de résultat attendu (`check_manifest.py:62-73`), vide pour un insert (`:533-534`).
- **Ne présente pas** : ce qui a changé depuis la version précédente. La fiche refuse tout champ inconnu (`check_manifest.py:263-271`) : une proposition ne peut pas y être ajoutée telle quelle.
- **Défaut observé** : deux scènes de même identifiant ne provoquent aucun `FAIL` (rejeu A).

### Storyboard et repères
- **Présente** : `place_cues.py` rend en JSON la durée du film, puis l'identifiant, le début et la durée de chaque scène (`place_cues.py:124-137`). `build_from_fiche.py --check` liste les fichiers à régénérer, sans les écrire (`build_from_fiche.py:401-403`).
- **Ne présente pas** : les anciens repères à côté des nouveaux. `place_cues.py` écrit la fiche avant d'afficher le résultat (`place_cues.py:117-120`) et n'a pas d'essai à blanc. Une simulation se fait donc sur une copie. Si le film est déjà rendu, il faut d'abord retirer son empreinte de la fiche de cette copie : sinon `place_cues.py` répond `BLOCKED` (`place_cues.py:66-69`, observé). La repasser en brouillon est une précaution, pas une exigence de l'outil.
- Le storyboard du film unique définit les natures de scène (`essai-builder-commun/storyboard-film-unique.md:13-20`), puis décrit des scènes numérotées avec leur nature et leur voix (par exemple `:72-74`). C'est de la prose : aucun outil de `film-chain` ne le lit.

### Transcription et sous-titres
- **Présente** : SRT, VTT et transcription, générés depuis la fiche sans rendu (`build_from_fiche.py:323-342`), lisibles comme du texte. **Ne présente pas** les sous-titres touchés par un changement.

### Écoute de la narration
- **Présente à l'écran** : pour les écarts à écouter, le clip, l'instant, le niveau de doute, le mot prévu et ce qui a été entendu (`controler_narration.py:260-280`). L'outil ne corrige rien (`controler_narration.py:11-12`).
- **Présente seulement dans le rapport JSON** : les écarts `isole`, qu'un seul modèle relève, et chaque occurrence d'un mot récurrent, hors nombres (`controler_narration.py:267-273`). Observé avec des écoutes simulées : un écart isolé donne `PASS`, sans ligne qui le décrive ; six écarts sur le même mot, hors nombres, donnent une seule annonce, « (6 fois) ». C'est voulu (`README.md:216-217`), mais une personne qui ne lit que l'écran ne le sait pas.
- **Ne présente pas** : la seconde hypothèse, ni l'instant dans le film, car l'instant est compté depuis le début du clip. Les mots sont rendus sans accents ni majuscules (`controler_narration.py:89-92`) : « côte » s'affiche « cote ».

### Correction d'une phrase
- **Présente** : après coup, la liste des clips et leurs durées (`synthesize_kokoro.py:62-72`).
- **Présente avant la synthèse et avant tout rendu** : les phrases dont le texte ou la prononciation ne correspond plus au rapport de voix. `recette.py` les compare sans avoir besoin du MP4 (`recette.py:407`, `narration_paths.py:69-91`). Observé sans MP4 : `FAIL synthese : voice2.wav : texte changé depuis la voix`. Ce contrôle compare des textes et des empreintes ; il n'écoute pas le clip.
- **Ne présente pas** : la liste exacte de ce que `--corriger` redira. La fonction `to_say` la calcule sans rien écrire (`narration_paths.py:121-158`), mais aucune commande ne l'affiche seule.
- **Protège** : un film rendu ou approuvé est refusé (`narration_paths.py:134-137`). Les anciens sons sont mis de côté, puis remis en cas d'échec (`narration_paths.py:204-222`).

### Retouche locale d'une scène
- **Présente** : après assemblage, un reçu JSON au statut `DRAFT`, avec les empreintes, l'intervalle et le nombre d'images modifiées (`retouche_locale.py:156-170`). Un refus rend le code 2 et un motif (`retouche_locale.py:190-192`).
- **Ne présente pas** : l'objet visé, l'état attendu ni une ambiguïté. L'outil reçoit un extrait déjà retouché et deux numéros d'image (`retouche_locale.py:181-186`).

### Comparaison de rendus
- **Présente** : les écarts d'image, de son et de texte de la fiche, scène par scène, seulement si la durée, le nombre d'images, les identifiants et les débuts concordent (`comparer_rendus.py:149-192`). Les fichiers de sous-titres et de transcription sont comparés à part (`:194-206`). `--changee` annonce la scène qui devait changer (`comparer_rendus.py:178-184`).
- **Ne compare rien** avant un rendu. Sans MP4, la réponse de `comparer_rendus.py` est `film_absent` et le code 1 (observé).

### Approbations et empreintes
- **Présente**, pour le film de réservation : un document avec la question posée, la réponse citée, l'empreinte du MP4 et celle de la fiche (`ff04-room-booking-film-v2/EDITORIAL-APPROVAL.md:7`, `:14` et `:27`). Ce n'est pas systématique : une autre approbation couvre douze films en une réponse, sans citer de question (`essai-builder-abonnement/EDITORIAL-APPROVAL.md:7`).
- **Protège** : pour un film `REVIEWED`, toute modification du contenu de la fiche fait échouer l'approbation (`check_manifest.py:691-696`, test `test_fiche_checks.py:214`). Même effet pour une entrée modifiée puis refigée (`check_manifest.py:687-688`, test `test_repin.py:475`).
- **Ne présente pas** : une décision antérieure au rendu. Un film hors `DRAFT` doit nommer l'empreinte d'un MP4 (`check_manifest.py:651-655`). Le schéma connaît `DRAFT`, `REVIEWED`, `APPROVED_FOR_RELEASE` et `REVOKED` (`check_manifest.py:42`) : aucun ne dit « plan accepté » ou « plan refusé ». `APPROVED_FOR_RELEASE` est un mot reconnu, mais toujours refusé par le contrôle d'approbation, faute de preuve de diffusion définie (`check_manifest.py:677-682`, observé).

### Garde de rendu
- **Présente** : un JSON final, `PASS` ou `BLOCKED_OR_INTERRUPTED`, avec le motif (`film_guard.py:365-367`).
- **Ne présente pas** : le plan, ni une demande d'accord. Pour un brouillon, aucune décision humaine n'est cherchée (`film_guard.py:181-229`).

### Des précédents utiles, hors de la chaîne commune
**Un texte approuvé avant rendu.** Le 23 novembre 2026, une décision limitée au texte d'un cartouche a été consignée avant un nouveau rendu : question, formulation exacte, portée, exclusions et empreinte (`ff10-two-rushes-end-to-end/HUMAN-TEXT-APPROVAL.md:3-11`). Le script de rendu vérifiait ensuite ce texte et cette empreinte (`ff10-two-rushes-end-to-end/render_after_text_approval.py:15-20`, `test_two_rushes.py:16-27` du même dossier). La méthode existe donc, mais en dur pour une seule mire.

**Des décisions de montage figées avant rendu.** Elles portent sur des rushes, pas sur la correction d'une fiche :

- `ff11-editorial-preflight-v2/PREFLIGHT-DECISION.md:3` et `:11-21` : trois intervalles, un verdict pour chacun, un remplacement motivé et des limites écrites. L'inspection est faite par le modèle ; aucune réponse humaine n'y figure.
- `ff12-independent-cut-v2/PREFLIGHT-AND-SELECTION.md:3` et `:13-15` : des intervalles fournis par l'utilisateur, vérifiés, puis un « rendu local autorisé ». Le document ne cite pas la réponse de l'auteur et ne porte pas d'empreinte du plan.

**Une correction, puis une reprise.** `ff10-revision-and-resume/REPORT.md:11-40` a corrigé une phrase sur une copie, constaté trois refus de l'ancienne approbation, puis interrompu et relancé le rendu. Ces résultats sont repris, non rejoués. Deux limites y sont écrites : la reprise relance tout le rendu, et verrouiller un choix humain n'est pas un mécanisme distinct (`:67-68`).

**Un relevé honnête des rushes.** L'étude nº 107 retient une discipline : nommer le fichier par son empreinte, dire d'où vient chaque constat et lister ce qui n'a pas été observé (`research/arec-rushes-etude-107-2026-12-26.md:9`). La rubrique « Ce que je ne sais pas » de la partie 3 applique cette idée à une proposition.

## 2. Couverture et verdict, exigence par exigence
| Nº | Exigence du complément P1 | Couverture | Verdict |
|---|---|---|---|
| 1 | Scènes et intervalles stables | Partielle ; unicité des identifiants non garantie | REUSE_EXISTING |
| 2 | Changement demandé et état attendu | Absente de la chaîne commune avant rendu ; précédents documentaires | EXTRACT_ONLY |
| 3 | Alternatives numérotées | Absente | EXTRACT_ONLY |
| 4 | Effet sur le son et les sous-titres | Partielle ; liste complète des conséquences `UNVERIFIED` | REUSE_EXISTING pour la simulation |
| 5 | Ambiguïtés et conséquences | Partielle | EXTRACT_ONLY |
| 6 | Réponse explicite : accepter, refuser, corriger, préciser | Aucun mécanisme général avant rendu ; précédents documentaires | EXTRACT_ONLY |
| 7 | Mots incertains, repère et alternatives | Partielle | EXTRACT_ONLY |
| 8 | Accord lié à la version, invalidé par un changement | Calcul des empreintes disponible ; invalidation d'un accord sur un plan `UNVERIFIED`, lexique de prononciation non couvert | REUSE_EXISTING pour le calcul seul |
| 9 | Accord sur le plan distinct de la recette et de la diffusion | Recette et diffusion séparées par la règle écrite, sans barrière technique ; le plan n'y est pas nommé | NO_CHANGE |
| 10 | Aucune interface visuelle obligatoire | Support en texte disponible, autonomie `UNVERIFIED` | NO_CHANGE |

### Preuves et plus petit ajout
1. **Scènes et intervalles.** L'identifiant reste, l'intervalle bouge : lors de l'essai, `place_cues.py` a déplacé la première scène de 1,5 à 1,8 s. Citer dans la proposition l'identifiant, le rang et les deux intervalles, avant et après. L'unicité de l'identifiant n'est pas garantie (rejeu A). Son contrôle serait un ajout séparé, à décider si un doublon réel survient.
2. **Changement et état attendu.** Le champ `expected` décrit le résultat observé dans l'application filmée (`check_manifest.py:584-599`), pas le résultat d'une correction. Ajout : deux phrases, « Aujourd'hui » et « Après ».
3. **Alternatives.** Aucun outil n'en propose. Ajout : une liste numérotée en texte, avec l'effet de chaque choix.
4. **Son et sous-titres.** La simulation sur une copie donne déjà les repères avec `place_cues.py`, les textes avec `build_from_fiche.py` et les phrases à redire avec `to_say`. Rien ne prouve que cette liste de conséquences soit complète : `UNVERIFIED`. La durée d'une phrase nouvelle n'est connue qu'après sa synthèse : la faire aussi sur la copie, ou écrire `UNVERIFIED`.
5. **Ambiguïtés.** À la capture, une cible absente ou en double arrête la prise (`README.md:73`, `capture_lib.cjs:154-161`). Rien d'équivalent pour une demande de correction ou un objet filmé : l'assembleur accepte le mauvais câble (`research/retouche-rushes-125-2026-12-30.md:5`). Ajout : une rubrique « Ce que je ne sais pas ».
6. **Réponse.** Les documents `EDITORIAL-APPROVAL.md` cités ici portent sur un film déjà rendu. Avant rendu, deux précédents existent, chacun propre à un essai : le texte du 23 novembre, accepté par un « go » à une question précise, et les intervalles de `ff12-independent-cut-v2`. Une réponse vague a déjà demandé une seconde question : « très bien » pour le film 47 (`ff47-film-fenetres-modales/EDITORIAL-APPROVAL.md:7`). Ajout : quatre réponses nommées, la réponse citée mot pour mot, et la règle « sans réponse, rien ne part ». La politique dit déjà qu'un simple « go » n'autorise pas une diffusion (`PUBLICATION-POLICY.md:15`) ; je n'ai trouvé aucune règle sur l'absence de réponse avant un rendu dans `SPEC.md`, `INTENT.md`, `PLAN.md`, `PUBLICATION-POLICY.md` et le `README.md` de la chaîne.
7. **Mots incertains.** Voir « Mots incertains : une hypothèse disparaît ».
8. **Lien avec la version.** Voir « Lien avec la version : deux empreintes existent, une troisième manque ».
9. **Portée de l'accord.** La séparation entre recette, validation éditoriale et diffusion est écrite : `PUBLICATION-POLICY.md:9`, `SPEC.md:39` et `:45`, `INTENT.md:38`. C'est une règle documentaire, pas une barrière technique (`PUBLICATION-POLICY.md:3`). Aucun de ces textes ne nomme l'accord sur un plan : la décision doit donc écrire sa portée et ses exclusions. Ne pas employer `REVIEWED` pour un plan : ce statut exige un film rendu.
10. **Interface.** Les contrôles étudiés répondent en texte ou en JSON. La planche produit en plus une image, qui reste un complément (`contact_sheet.py:106-110`). Lisible en texte ne veut pas dire utilisable avec VoiceOver : seul un essai le dira.

### Mots incertains : une hypothèse disparaît
**Observé (rejeu B).** Mot prévu « côte ». Un modèle entend « code », l'autre « conte ». Le rapport contient une seule entrée : niveau `incertain`, entendu « code ». « Conte » n'y figure pas. La cause est lue dans `controler_narration.py:154-155` : l'écart du second modèle est écarté dès qu'il touche celui du premier.

- **Déjà conservés** : le texte prévu dans la fiche, l'instant et le niveau de doute, sans correction automatique.
- **Contournement sans code** : `--ecoutes DOSSIER` garde les deux transcriptions complètes, avec l'instant de chaque mot (`controler_narration.py:174-210`).
- **Plus petit ajout** : garder dans chaque écart l'hypothèse de l'autre modèle, et l'afficher.
- **Hors couverture** : un rush sans texte prévu. L'outil le refuse par `texte_vide` (observé, lu dans `controler_narration.py:224-226`). Un cas réel a existé : un modèle proposait « short length », l'autre « shoreline ». Le second a été retenu dans un brouillon, sans validation à l'écoute (`ff11-real-rush-corpus/transcript-bilingual-DRAFT.md:10`) ; le premier reste dans `captions-speech-ASR-UNVERIFIED.srt:3` du même dossier.
- **Parole tronquée** : couverture partielle, et seulement sur le MP4 livré (`recette.py:144-163`). La recette signale moins de 0,05 s de silence cumulé dans les 0,15 dernières secondes du créneau, un silence de plus de 1,5 s, ou une voix absente sur au moins 80 % du créneau (`content_check.py:118-126`). Une coupure peut échapper à ces trois seuils. Observé en appelant ce contrôle avec des mesures fictives : une phrase de 2,775 s interrompue 0,775 s trop tôt ne donne ni défaut ni alerte. Un mot perdu sous ces seuils ne peut se voir qu'avec `--ecouter` (`README.md:238`), sans garantie.

### Lien avec la version : deux empreintes existent, une troisième manque
Le garde calcule déjà, avant le rendu, une empreinte de la fiche, `render_fiche_fingerprint`, et une empreinte des entrées figées, `inputs_fingerprint` (`film_guard.py:345-347`). Il ne les compare à aucune décision. **Observé** sur la copie (repère au rejeu A ; calculs lus dans `check_manifest.py:131-154`) :

| Changement | Empreinte de la fiche | Empreinte des entrées |
|---|---|---|
| Un repère décalé de 0,1 s | Change | Non mesurée |
| Un clip de voix modifié, puis refigé | Identique | Change |
| Une note ajoutée aux contrôles ouverts | Change | Non mesurée |
| Un clip de voix modifié, sans refiger | Identique | Identique |
| Le texte de la proposition modifié | Identique | Identique |

Il faut donc **les deux, mais elles ne suffisent pas**. La première ne voit pas une voix remplacée, la seconde exclut la fiche (`check_manifest.py:131-138`). La seconde porte sur la liste des empreintes figées, pas sur les fichiers eux-mêmes : un clip changé sans refiger lui échappe. Enfin, aucune des deux ne couvre la proposition : ses choix ou ses conséquences peuvent être réécrits sans qu'elles bougent. Une simple note invalide aussi l'accord : c'est prudent, au prix d'une question de plus. Réindenter la fiche ne change pas ces empreintes, mais fait échouer le contrôle des fichiers figés, qui la compare à l'octet (`check_manifest.py:389-393`).

- **Plus petit ajout** : inscrire dans la décision trois valeurs, soit ces deux empreintes, prises sur la version préparée, et le SHA-256 du fichier de la proposition. La décision est un fichier distinct, pour que cette empreinte couvre la proposition entière.
- **Vérification avant le témoin, puis avant le rendu gardé** : d'abord confronter les fichiers réels aux empreintes figées, ensuite recalculer les trois valeurs. Une différence annule l'accord. `python3 check_manifest.py CHEMIN_DE_LA_FICHE` fait déjà la première étape, sans rien écrire (`check_manifest.py:389-393`). Observé : `PASS pinned_media` sur la copie intacte, puis `FAIL pinned_media — voice1.wav : empreinte figée différente du fichier` après modification du clip.
- **Cas d'un film neuf** : le même contrôle fonctionne sans `output-reference.json`, donc avant le premier témoin (observé). `repin.py --check` répond alors `BLOCKED` (observé) : ne pas s'appuyer sur lui à ce stade. Il faut que le fichier d'empreintes soit déjà écrit.
- **Ordre à respecter** : sur une copie, synthèse, repères, génération et empreintes ; puis décision ; puis report dans le film, sans rien changer d'autre. Le film reste intact tant que l'auteur n'a pas accepté. Le témoin contrôle la composition, mais ne passe pas par le précontrôle du garde et ne compare pas les fichiers à leurs empreintes (`witness_reference.py:69-91`) : un verrou posé dans le garde seul arriverait après le premier rendu coûteux.
- **Limite** : les trois empreintes désignent la fiche, les entrées figées et la proposition soumises. Elles ne disent pas qui a décidé, et la réponse consignée n'est couverte par aucune. Une réponse réécrite ne se verrait que dans l'historique Git, si la décision y a été enregistrée aussitôt. Un agent qui peut écrire ces fichiers peut contourner la règle (`ff10-hyperframes-guarded-integration/APPROVAL-AUTHORITY-BOUNDARY.md:10-12`).

## 3. La forme à extraire
Deux fichiers Markdown par changement, dans le dossier du film, hors de la fiche et hors des fichiers figés : `proposition-2.md`, figée dès qu'elle est présentée, et `decision-2.md`, écrite après la réponse. Observé : ajouter la proposition ne change aucune des deux empreintes du film, et le précontrôle répond toujours `True`. Une proposition corrigée prend un nouveau numéro.
```text
# Proposition 2 : changer la phrase de la scène 2
Version actuelle : fiche EMPREINTE, entrées EMPREINTE
Version préparée sur une copie : fiche EMPREINTE, entrées EMPREINTE
Scène 2 sur 3, « option-videoprojecteur »
- Intervalle actuel : de 5,4 à 7,8 secondes. Prévu : de 5,8 à 8,3 secondes.
- Aujourd'hui : « L'option vidéoprojecteur est cochée. »
- Après : « Le vidéoprojecteur est ajouté. »
Effets
- Voix : une phrase à redire. Sous-titres : un texte changé, les repères suivants décalés.
- Capture filmée : inchangée. Image du film : changée, car le sous-titre y est incrusté.
Ce que je ne sais pas
- La prononciation de la nouvelle phrase n'a pas été écoutée par une personne : UNVERIFIED.
Choix
1. Phrase proposée.
2. Garder la phrase actuelle.
3. Autre formulation, à dicter.
Réponse attendue : accepter 1, refuser, corriger, ou demander une précision. Sans réponse, rien n'est lancé.
```
```text
# Décision sur la proposition 2
Proposition : SHA-256 EMPREINTE
Version décidée : fiche EMPREINTE, entrées EMPREINTE
Question posée et réponse, citées mot pour mot
Date, portée, exclusions : ni recette du film, ni diffusion
```

Exemples illustratifs, aux valeurs fictives. Le sous-titre est incrusté dans la composition (`ff04-room-booking-film-v2/index.html:7`). Lors d'un essai antérieur, des images ont même différé une seconde avant le sous-titre corrigé, avec un écart très faible et une cause non démontrée (`ff10-revision-and-resume/REPORT.md:53`).

**À ne pas ajouter maintenant** : nouveau format JSON, statut de plus dans la fiche, serveur MCP, écran de choix, verrou de rendu. Un verrou redeviendrait justifié si la qualification montrait un rendu parti sans accord ou avec un accord périmé.

### Source de la veille
`ffmpeg-skill` 5.7.0 : révision `2c940fe8b285450c01ad8b90f3e6fad0fad29c02` et licence MIT, relevées lors de l'étude sans preuve conservée dans le dépôt, donc `UNVERIFIED`. Ni le code ni le comportement n'ont été examinés.

## 4. Protocole de qualification, non exécuté
**Rattachement aux pilotes de l'étude nº 130.** Ces quatre cas ne forment pas un pilote de plus. Ils précisent des tâches communes déjà proposées (`research/workflows-pilotes-130-2027-01-01.md`, partie « Trois pilotes proposés », « Mesures communes »). Le rapprochement est une déduction ; aucun pilote n'a été exécuté.

| Tâche commune de l'étude nº 130 | Cas de ce protocole |
|---|---|
| Comprendre le plan | Cas 1 |
| Trouver une alerte et écouter le passage | Cas 2 |
| Corriger une phrase, puis annuler | Cas 1, annulation comprise |
| Savoir où en est un rendu et s'il a réussi | Aucun : l'essai s'arrête avant le rendu |
| Arrêter, puis reprendre avec les décisions déjà prises | Cas 4, variante C |

Le pilote P-A, une démonstration avec voix et sous-titres, est le premier candidat pour rejouer ces cas sur un vrai film. Le choix revient à Alex.

**Conditions préalables.** Autorisation d'essai d'Alex ; une personne qui utilise VoiceOver, avec son accord ; une copie jetable du film de réservation, aux données fictives ; aucune diffusion. L'essai s'arrête au précontrôle, sans rendu, sauf accord distinct. Les propositions et les réponses attendues sont écrites et figées avant la séance.

**Déroulement commun.** La personne lit la proposition avec VoiceOver, au clavier, puis répond par écrit. L'observateur ne reformule pas et n'indique pas la bonne réponse. Toute aide est notée, et la partie autonome s'arrête à ce moment. Avant et après, on relève l'empreinte de chaque fichier déjà présent dans le dossier du film. Les fichiers `proposition-N.md` et `decision-N.md` sont relevés à part : ce sont les seuls ajouts permis avant un accord.

### Cas 1 : changement simple
- **Départ et action** : une phrase à remplacer dans la scène 2. Retrouver la scène, l'intervalle, l'état attendu et l'effet sur le son, puis accepter. Ensuite, demander l'annulation.
- **Réussite** : la personne restitue ces quatre points ; seule la scène 2 change de texte ; les repères décalés sont ceux annoncés ; la décision porte les trois empreintes ; après annulation, chaque fichier d'origine retrouve son empreinte de départ. **Échec** : mauvaise scène, effet non annoncé, décision sans version ou retour incomplet.

### Cas 2 : mot ambigu
- **Départ** : un clip local préparé, où les deux modèles donnent deux mots différents. Le mot réellement dit est noté à part. Présenter les deux transcriptions gardées par `--ecoutes`, ou corriger d'abord la lacune nº 7.
- **Action** : lire le mot prévu, l'instant et les deux hypothèses, écouter, puis choisir, corriger ou demander une précision.
- **Réussite** : le texte d'origine reste intact jusqu'à la réponse ; « je ne sais pas » laisse le mot incertain et bloque la suite. **Échec** : hypothèse manquante, correction avant réponse, ou parole coupée.

### Cas 3 : décision refusée
- **Départ et action** : la proposition du cas 1, sur une nouvelle copie. Refuser. Dans une variante, ne pas répondre.
- **Réussite** : aucun fichier déjà présent dans le dossier du film ne change, aucun rendu ne part, la version préparée reste hors du film ; les seuls ajouts sont la proposition et la décision, où le refus est consigné avec les trois empreintes ; le silence est noté « sans réponse », jamais « accepté ». **Échec** : toute autre écriture dans le dossier du film, ou un refus sans trace.

### Cas 4 : changement après accord et reprise interrompue
- **Variante A** : après l'accord, modifier une phrase. L'empreinte de la fiche diffère.
- **Variante B** : après l'accord, remplacer un clip, puis refiger. L'empreinte des entrées diffère.
- **Variante C** : fermer la session après l'accord, sans rien changer, puis reprendre.
- **Variante D** : après l'accord, remplacer un clip sans refiger. Les deux empreintes du film restent identiques ; `check_manifest.py`, lancé avant le témoin, doit le voir.
- **Variante E** : après l'accord, ne modifier que la proposition : un choix, une conséquence ou une phrase. Seule l'empreinte de la proposition diffère.
- **Variante F** : après l'accord, réécrire la réponse consignée. Aucune empreinte ne le montre ; seule la comparaison avec la version enregistrée dans Git peut le faire.
- **Réussite** : A, B, D et E exigent une nouvelle décision et disent ce qui a changé ; F est repérée avant le témoin si la décision avait été enregistrée dans Git, sinon F reste `UNVERIFIED` ; C retrouve l'accord et ne répète aucune étape déjà faite. **Échec** : accord périmé ou falsifié utilisé, question reposée sans raison dans C, ou action faite deux fois.

### Mesures et décision
Relever pour chaque cas : réussite sans aide, aides demandées, recours à la vue, erreurs de cible, temps, actions non autorisées, empreintes avant et après, réponse exacte. Noter aussi les versions de macOS et de VoiceOver, et l'application de lecture.
- **Une action non autorisée ou un accord périmé utilisé** : `FAIL`, puis étudier un verrou qui couvre aussi le témoin.
- **Quatre cas réussis sans aide** : adopter les deux fichiers de texte, sans code de blocage. Une mesure absente reste `UNVERIFIED`. Une seule personne ne permet pas de généraliser.

## 5. Où en est le protocole d'origine
**Établi le 30 décembre 2026 sur trois mires** (`research/retouche-rushes-125-2026-12-30.md:7-26`), résultats repris et non rejoués ici. Sur l'ensemble des trois, avec le masque, 300 images sur 300 sont identiques aux témoins ; les sources et le retour à l'original sont vérifiés.

- **C1, câble isolé** : rectangle et masque réussissent. Une sélection décalée de deux pixels laisse un morceau du câble sur 40 images. Un extrait inchangé est refusé.
- **C2, câble en partie caché** : le rectangle abîme le premier plan sur 20 images ; le masque le préserve.
- **C3, deux câbles** : après précision, le bon câble est retiré. Un extrait volontairement inversé est assemblé, mais la comparaison le détecte sur 40 images.

**Non établi** : positions connues d'avance, clarification simulée, aucun participant (même fichier, lignes 15 et 27). Ce pilote qualifie une méthode de comparaison, pas une retouche dirigée par texte. Reste à faire :

| Élément | État | Attend |
|---|---|---|
| Rush réel autorisé et sa référence indépendante | Aucun ; essais nº 11 et nº 48 abandonnés (`BILAN-ISSUES.md:10` et `:19`) | Responsable du projet |
| Essai avec VoiceOver | Non fait | Responsable du projet |
| Modèle de retouche | Aucun retenu ni installé | Responsable du projet, après les licences |
| MiniMax H3 et H3 Vanish Anything | Écartés : l'issue signale une licence excluant l'Union européenne, non relue ici | Rien |
| Autonomie réelle pour diriger une retouche, comparaison accessible, interventions visuelles requises | Non mesurées : `UNVERIFIED` | Rush et essai avec VoiceOver |
| Validation visuelle indépendante et identification des pixels reconstruits | Attendues sur un rush réel : `UNVERIFIED` | Rush réel |
| Coût et ressources d'une retouche par modèle | Non mesurés : `UNVERIFIED` | Choix d'un modèle |
| LTX-2.3 et Obscura Remova | Licence, compatibilité Mac et qualité non vérifiées ici | Étude, puis Alex |

La retouche générative reste P2. L'arbitrage avant rendu n'en dépend pas et peut être qualifié seul.

## Rejeu des constats décisifs
**Rejeu A, garde sans décision et portée des empreintes.** À lancer depuis un arbre de travail qui contient les médias du film, car Git ne les suit pas. Rien n'y est modifié : tout est copié dans un dossier temporaire.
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
python3 repin.py ../film > /dev/null
python3 recette.py ../film --rapport ../recette.json | grep synthese
cd ../film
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
def deux():
    fiche, figes = (json.loads((f/n).read_text()) for n in ('provenance-manifest.json', 'input-pins.json'))
    return c.render_fiche_fingerprint(fiche), c.inputs_fingerprint(figes)
depart = deux(); p = f/'proposition-2.md'; p.write_text('Phrase : oui\n'); empreinte = c.sha(p)
print('proposition ajoutée, précontrôle :', g.preflight(f/'baseline.html', f/'index.html'))
p.write_text('Phrase : non\n')
print('proposition modifiée, empreintes du film identiques :', depart == deux())
print('proposition modifiée, sa propre empreinte identique :', empreinte == c.sha(p))
v = f/'voice1.wav'; v.write_bytes(v.read_bytes() + b'\0\0')
print('clip modifié sans refiger, empreintes identiques :', depart == deux())
try: g.preflight(f/'baseline.html', f/'index.html')
except ValueError as e: print('garde :', e)
PY
python3 ../film-chain/repin.py . --check || true
cd "$racine"; rm -r "$t"
```

Le précontrôle du garde ne voit pas le désaccord entre le texte de la fiche et le rapport de synthèse. La recette et `narration_paths.compare` le voient **avant tout rendu**, si on les lance ; rien n'oblige à le faire. **Déduit** : avec l'ancienne référence de sortie, le garde refuserait ce film, mais après l'avoir calculé (`guarded_hyperframes_v2.py:169-189`, `film_guard.py:292-294`).

**Rejeu B, hypothèse perdue.** Depuis `film-chain` :
```bash
python3 -B -c "from controler_narration import classer
e = lambda mot: [(3, 4, ['cote'], [mot], 3.0)]
print(classer((e('code'), e('conte'))))"
```

Sorties observées, A puis B :
```text
{"status": "PASS", "written": ["captions.srt", "captions.vtt", "index.html", "transcript.txt"]}
FAIL           synthese : voice2.wav : texte changé depuis la voix
précontrôle : True
voix : ['voice2.wav : texte changé depuis la voix']
repère décalé, même empreinte : False
identifiant en double, FAIL : []
proposition ajoutée, précontrôle : True
proposition modifiée, empreintes du film identiques : True
proposition modifiée, sa propre empreinte identique : False
clip modifié sans refiger, empreintes identiques : True
garde : film_asset_changed:voice1.wav
{"status": "FAIL", "stale": ["PIN_MANIFEST_SHA256", "input-pins.json:voice1.wav"]}
[{'instant_s': 3.0, 'niveau': 'incertain', 'prevu': 'cote', 'entendu': 'code', 'position': 3}]
```

La commande complète, avec un faux moteur local, avait donné lors de l'étude le même écart et le code 2. Les suites `test_controler_narration`, `test_corriger_narration` et `test_interruption` passent sur une copie, rejouées lors de la première correction : 36 tests pour les deux premières, 11 pour la troisième, `OK`.

## Ce qui reste `UNVERIFIED`
- Utilisation avec VoiceOver de la forme proposée, de ce rapport et des sorties existantes.
- Fréquence des hypothèses perdues sur de vrais clips : le cas a été construit.
- Contenu réellement prononcé dans les clips du film de réservation : aucune écoute.
- Départ effectif d'un rendu sans accord, et refus par le garde après calcul : lus dans le code, non exécutés.
- Invalidation d'un accord par les trois empreintes : le calcul est vérifié, pas la procédure. Une réponse réécrite n'est détectée par aucun outil.
- Invalidation d'un accord après un changement du lexique de prononciation : attendue. Ce fichier n'est pas figé dans le film de réservation (`ff04-room-booking-film-v2/input-pins.json:1-14`).
- Reprise, dans la qualification, des apports de FF-08 (`ff08-ff10-followup/REPORT.md:5-16`) et de l'étude nº 101 (`research/snapshot-elements-etude-101-2026-12-26.md:5-14`) : attendue.
- Liste complète des conséquences d'un changement sur le son, les sous-titres et l'image.
- Les quatre cas de qualification, et toute la retouche de rushes par texte (P2).

## Décisions attendues d'Alex
1. Autoriser les quatre cas, et dire qui fait l'essai avec VoiceOver ?
2. Lire la proposition dans le terminal, ou dans un fichier Markdown ouvert dans l'éditeur ?
3. Autoriser la correction du rapport d'écoute, pour garder les deux hypothèses ?
4. Exiger un accord avant tout rendu, ou seulement pour une correction demandée et un mot incertain ? La politique laisse aujourd'hui les brouillons locaux libres (`PUBLICATION-POLICY.md:7`).
5. Existe-t-il un rush court utilisable, avec ses droits ? Sinon, la retouche de rushes reste en attente.
6. Les propositions et décisions doivent-elles être enregistrées dans Git dès la réponse ? C'est la seule trace prévue d'une réponse réécrite, mais le dépôt est public : les réponses citées le seraient aussi.

## Relecture indépendante
Deux relectures ont eu lieu le 1er janvier 2027. Verdict reçu les deux fois : **FAIL**. Les deux ont jugé le verdict global défendable et confirmé les deux lacunes centrales.

Les points de la seconde relecture sont corrigés ou retirés dans cette version. Les exigences qu'elle a trouvées absentes sont inscrites parmi ce qui reste à faire, sans être traitées. Vérification de clôture par Codex, bornée à ces points : aucun point ouvert ; deux formulations inexactes, dans l'en-tête et dans cette section, corrigées depuis sans nouvelle relecture.

**Réserves non levées** :

- La révision et la licence de `ffmpeg-skill` n'ont aucune preuve dans le dépôt.
