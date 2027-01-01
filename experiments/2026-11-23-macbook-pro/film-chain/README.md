# film-chain — outils communs aux films produits depuis une fiche

Créé le 23 novembre 2026 en regroupant ce que deux films partageaient : le formulaire (`ff10-second-web-demo-transfer/form-pilot-kokoro/`) et la réservation de salle (`ff04-room-booking-film/`). Statut expérimental : aucun de ces outils n'est une chaîne de production validée, et aucun n'autorise une diffusion.

## Contenu

- `check_manifest.py` : confronte la fiche d'un film (`provenance-manifest.json`) aux fichiers qu'elle cite. Code de sortie 0, 1 (au moins un FAIL) ou 2 (des UNVERIFIED).
- `build_from_fiche.py` : génère depuis la fiche la composition, les sous-titres SRT et VTT et la transcription. L'habillage est en dur et dépend de `manifest_version` : la version 1 garde le bandeau d'origine, octet pour octet ; la version 2 demande deux champs de plus dans `film`, `title` (titre d'ouverture, affiché sans être dit, repris en tête de la transcription) et `capture_zoom` (de 1 à 1,5, capture agrandie depuis le haut, le reste est rogné), et met les sous-titres en cartouche. La version 3 garde les champs et l'habillage de la version 2 et découpe chaque phrase en sous-titres de 2 lignes de 42 caractères au plus : coupure aux fins de phrase, puis aux virgules, entre deux mots en dernier recours ; la fenêtre de la phrase est partagée au prorata des caractères. Le débit de lecture ne change pas (16 à 18 caractères par seconde pour le film 47) : il dépend de la voix. La version 4 garde la version 3 et accepte une scène `insert` en fin de film : au plus une, après toutes les scènes filmées, sans geste ni résultat, statut `reasoned`, champ `insert_ref` vers une sous-composition HyperFrames rangée dans `compositions/` et qui déclare `data-composition-id="insert"` et sa timeline. La capture s'arrête quand l'insert commence ; le fichier de l'insert est figé et compté parmi les médias du garde.
- `contact_sheet.py` : planche de 12 images d'un film rendu, à regarder avant l'approbation, écrite à côté de la vidéo (`<film>-planche.png`). Sans légende, faute de `drawtext` dans le ffmpeg local : les instants des images sont rendus dans la sortie JSON, rangée par rangée. N'écrase pas une planche existante.
- `test_soustitres_v3.py` : découpage et minutage des sous-titres en version 3, sur la fiche du film 47 ; films déjà rendus inchangés ; planche sur une vidéo de synthèse.
- `test_rendu_hors_ligne.py` : le rendu gardé et le brouillon témoin tournent sous `sandbox-exec`, sans connexion sortante hors de la machine (HyperFrames demande sinon la police Inter à Google Fonts, sans effet sur l'image : ticket 65) ; sans `sandbox-exec`, le rendu est refusé.
- `test_inserts_v4.py` : insert de fin de film en version 4, sur la fiche du film 47 ; chaque motif de refus, et l'insert compté parmi les médias du garde.
- `measure_audio.py` mesure le premier flux audio du MP4 final avec FFmpeg et rend le niveau intégré (LUFS), la dynamique LRA (LU), la crête vraie (dBTP), la version de FFmpeg et l’empreinte SHA-256 du MP4.
- `film_guard.py` : garde de rendu. Précontrôle des entrées figées, contrôle de la fiche, validation du film avant dépôt.
- `retouche_locale.py` prépare un brouillon après le remplacement d’une seule scène, avec un reçu de comparaison des images et de l’audio.
- `repin.py` : refige les empreintes d'un film après un changement voulu. `--check` n'écrit rien.
- `place_cues.py` : pose les repères de la fiche (phrases, sous-titres, durée du film) depuis les durées des clips mesurées par ffprobe. Refuse la fiche d'un film déjà rendu. Si l'écriture échoue, la fiche reste intacte.
- `witness_reference.py` : rend le brouillon témoin (HyperFrames 0.8.33, mêmes options que le garde, télémétrie coupée) et écrit `output-reference.json` ; `--from` part d'un témoin déjà rendu. Refuse la fiche d'un film déjà rendu et un témoin dont les images n'arrivent pas à intervalles réguliers, même si leur moyenne est de 30 par seconde, ou qui n'a pas exactement une piste vidéo et une piste son. N'écrase pas un témoin. Si l'écriture échoue, la référence précédente reste intacte. Refuse aussi un rendu dont le journal contient les mots du moteur pour une couche abandonnée, et un témoin où un élément prévu manque à une image (voir « Vérifier la présence des éléments prévus »). Statut `UNVERIFIED` avec le code 0 : la référence est écrite, mais les éléments listés n'ont pas de preuve. `--journal FICHIER`, avec `--from`, donne les messages du moteur, sortie standard et sortie d'erreur ensemble, sans rien d'autre. Rendu lancé ici ou journal importé, la règle est la même : un seul rendu, des données lisibles, et sa validation à la fin, sinon `UNVERIFIED`. Pendant un rendu, ces messages s'affichent en direct ; un écran lent ou fermé ne change pas ce qui est jugé. Le délai maximal est celui du garde (`FF_RENDER_TIMEOUT_S`, 1800 s par défaut).
- `composition_check.py` : contrôle la composition sans la rendre, par `hyperframes check` 0.8.33 dans le bac à sable sans réseau, sur une copie des seules entrées du garde. Refuse une erreur de lint ou d'exécution, un texte qui déborde, un texte illisible, et toute mesure absente. `witness_reference.py` le lance avant de rendre le témoin ; il se lance aussi seul sur le dossier d'un film (code 0, 1 ou 2). Le verdict vient des compteurs du rapport : HyperFrames répond « ok » et sort en code 0 avec des sous-titres illisibles (mesure du 27 novembre 2026, issue 70). Environ 80 secondes par film.
- `test_composition_check.py` : chaque motif de refus sur des rapports construits ; le témoin n'est pas rendu si la composition est refusée ; le vrai HyperFrames sur des copies du film 47 (saine, sous-titres illisibles, seconde composition à la racine).
  Le contrôle par mutation rejoue toute cette suite pour `composition_check.py`. Pour le garde et la fiche, il n'en rejoue que les tests du témoin : les trois tests avec le vrai HyperFrames durent près de quatre minutes.
- `content_check.py` : contrôle le contenu du brouillon témoin avant qu'il devienne la référence, par trois filtres de FFmpeg et sa mesure de niveau, sans rien modifier. Refuse un son muet, une phrase de la fiche dont le créneau est silencieux, un écran noir sur la moitié du film, une seule image tenue sur 90 % du film (ticket 78). `test_content_check.py` : chaque refus sur des mesures construites, puis sur des témoins fabriqués par FFmpeg ; un témoin refusé n'écrit pas de référence ; les témoins de la chaîne sont acceptés. Comme pour le contrôle de composition, ses refus ne sont pas mutés par `mutation_check.py`.
- `test_presence.py` : présence de chaque élément prévu dans toutes les images de sa fenêtre, refus d'une couche abandonnée par le moteur, lecture de son journal et pistes du film, sur des mires de quatre secondes (#126).
- `test_synchronisation.py` : place du son et de l'image après une coupe, dans le MP4 livré, sur des mires de quatre secondes (#126).
- `test_outils_fiche.py` : les deux outils redonnent les valeurs posées à la main pour le film 47, et leurs refus ; un fichier d'empreintes absent donne un FAIL du contrôle de fiche.
- `capture_lib.cjs` : navigateur, pointeur visible, horloge, journal et conversion des captures. `FF_CAPTURE_STATE` y charge un état de navigateur préparé (newsletters d'un chapitre précédent), dont le nom et l'empreinte sont notés au journal de capture.
- `test_repin.py` : tests de `repin.py`.
- `test_capture_lib.py` : le dépôt d'une capture n'écrase rien et n'écrit rien à travers un lien, avec un faux navigateur et le vrai ffmpeg. Avec un vrai navigateur : un clic douteux arrête la prise, et un serveur local vérifie que rien n'a été envoyé. Ces tests sont sautés sans Playwright ; donner son dossier par `FF_PLAYWRIGHT` (sur le Mac Studio, celui du projet `oui-dire`).
- `test_guard_main.py` : verdict, code de sortie et reçu de rendu du garde, sans média.
- `test_rendu_garde.py` : l'enveloppe de rendu ne dépose ni un film refusé par son contrôle, ni un film dont une source a changé pendant le rendu ; HyperFrames y est remplacé par une copie de fichier.
- `test_corriger_narration.py` : pour les trois voix, une panne ne laisse rien derrière elle et une phrase changée se refait seule.
- `test_interruption.py` : l'arrêt d'un rendu ne laisse aucun processus en vie.
- `test_review_findings.py` : un test par constat corrigé de la revue du 23 novembre, sur une copie du film de réservation.
- `test_codex_findings.py` : un test par constat des deux revues indépendantes de Codex du 24 novembre (générateur qui écrasait une entrée ou la fiche, composition mal adressée, journal de capture absent ou vide, mutants illisibles).
- `test_film_guard.py` : films trafiqués, précontrôle et forme du film, joués sur chaque film.
- `test_fiche_checks.py` : chaque motif de refus du contrôle de fiche, joué sur chaque film.
- `test_habillage_v2.py` : la version 1 génère les fichiers d'avant ; ce que la version 2 ajoute, motif par motif.
- `mutation_check.py` : supprime chaque contrôle l'un après l'autre et signale ceux dont aucun test ne s'aperçoit. Il couvre tous les outils de `film-chain` et l'enveloppe de rendu, soit 344 contrôles : toutes les suites pour le garde et la fiche, ses propres tests pour chaque autre outil (liste dans `mutants_outils.py`). Dernier passage le 26 décembre 2026 sur le Mac Studio, avec `--copies 8` : une demi-heure environ, 343 repérés ; le dernier, sans danger, est accepté avec sa raison dans `ACCEPTED`. `--fichier NOM.py` n'essaie qu'un outil. Demande Playwright (`FF_PLAYWRIGHT`) et les moteurs de voix : sans eux, des tests sont sautés et des contrôles paraissent non repérés. À lancer en arrière-plan, une fois après une série de changements du garde plutôt qu'à chaque PR ; il ne modifie rien dans le dépôt. Ne rien modifier dans `film-chain` pendant sa première minute, le temps qu'il copie les fichiers.
- `synthesize_libra.py`, `libra-requirements.txt` : seconde voix de synthèse, Libra-TTS, pour un film neuf (voir « Installer la seconde voix »). `test_synthesize_libra.py` : ses refus, testés sans le modèle, et une vraie synthèse sans réseau, sautée si Libra-TTS n'est pas installé sur le Mac.
- `synthesize_qwen.py`, `qwen-requirements.txt` : troisième voix, celle d'une personne qui s'est enregistrée, par Qwen3-TTS (voir « Utiliser une voix enregistrée »). `test_synthesize_qwen.py` : ses refus, testés sans le modèle, et une vraie synthèse sans réseau, sautée si le modèle ou la voix manque sur le Mac.
- `controler_narration.py` : fait réécouter la narration par deux modèles locaux et liste les passages qui s'écartent du texte prévu, avec leur instant (voir « Contrôler la narration »). `test_controler_narration.py` : ses verdicts et ses refus, avec un faux moteur d'écoute.
- `recette.py` : contrôle le MP4 livré, ses textes et ce que l'image montre après chaque geste, et rend un seul rapport (voir « Passer la recette du film livré »). `test_recette.py` : un film sain accepté et chaque défaut volontaire refusé, sur des films de quatre secondes fabriqués par FFmpeg.
- `comparer_rendus.py` : compare deux rendus scène par scène, avec des tolérances mesurées (voir « Comparer deux rendus »). `test_comparer_rendus.py` : réencodage accepté, défaut local signalé dans sa scène, ancien rendu refusé.
- `copier_approuves.py` : copie les films approuvés et leurs entrées sur un autre support et relit chaque empreinte (voir « Mettre les films approuvés à l'abri »). `test_copier_approuves.py` : brouillon ignoré, fichier différent de la fiche refusé, copie existante jamais écrasée.

Les tests propres à un film (gestes, fichiers générés) restent dans son dossier.

## Retoucher une scène déjà rendue

Fournir le MP4 source à cadence constante, avec une piste vidéo YUV 4:2:0 et une piste audio, puis l’extrait retouché avec la seule piste vidéo. L’extrait commence à zéro et reprend les dimensions, le format d’image et la cadence de la source. Il couvre exactement les indices de la scène, comptés à partir de zéro, fin exclue.

```sh
python3 retouche_locale.py source.mp4 scene-retouchee.mp4 brouillon.mp4 \
  --debut-image 1272 --fin-image-exclue 1446
```

FFmpeg doit disposer de `libx264`. Le script compare le résultat décodé image par image à la source hors scène et à l’extrait dans la scène. Il vérifie l’horodatage des images, les paquets audio et le PCM décodé. Un échec rend le code 2 et ne laisse aucun nouveau brouillon. Une réussite écrit le MP4 et son reçu `brouillon.mp4.retouche.json`, au statut `DRAFT`, avec la version de FFmpeg utilisée. Les fichiers de sous-titres et de transcription liés à la source restent utilisables grâce à la conservation des horodatages et de l’audio. Le brouillon doit passer la revue habituelle avant diffusion.

## Ce qui reste propre à chaque film

Sa fiche, sa page filmée, ses gestes (`capture.cjs`), ses clips de voix, son fichier d'empreintes, son `render_guarded.py` réduit à ses paramètres, et ses tests.

## Deux gardes antérieurs, hors de cette chaîne

Deux dossiers gardent leur propre garde, écrit avant `film-chain` : ils ne sont pas migrés, et les contrôles de ce dossier ne s'y appliquent pas.

- `ff10-second-web-demo-transfer/form-pilot/` : premier pilote du formulaire, avec l'ancienne voix. Il n'a pas de fiche. Il est remplacé par `form-pilot-kokoro/`, qui reprend sa page et sa capture comme sources : ne pas modifier ni supprimer `form.html` et ses médias. Ses neuf tests passent (relevé du 24 novembre 2026). Décision du même jour : le laisser tel quel, comme trace d'essai ; lui écrire une fiche reviendrait à documenter un film que personne ne rendra de nouveau.
- `ff10-web-workflow-entrypoint/local/` : film V5 conservé comme archive d’essai, retiré des films approuvés le 2 décembre 2026 ([#46](https://github.com/Alexmacapple/frameforge/issues/46)). La fiche porte le statut `REVOKED` et garde le lien vers la validation éditoriale d’origine. Le journal de capture reste illisible par la chaîne commune.

## Fabriquer un film neuf, dans l'ordre

1. Écrire la fiche avec les phrases, statut `DRAFT`, sans empreinte de film, en version 3 (version 4 si le film finit par un insert animé).
2. Produire les clips de narration et mesurer leurs durées.
3. `python3 place_cues.py CHEMIN_DE_LA_FICHE` (écarts réglables : `--first`, `--gap`, `--pad`, `--tail` ; `--pad` ne dépasse jamais `--gap`, sinon deux sous-titres s'afficheraient ensemble), puis `python3 build_from_fiche.py CHEMIN_DE_LA_FICHE`. Le titre d'ouverture reste affiché selon sa longueur : 2 secondes au moins, 17 caractères par seconde au plus. La première phrase commence 0,4 seconde après. Donner `--first` remplace ce calcul : le titre peut alors passer trop vite. Les films existants ne changent pas.
4. Écrire `capture.cjs` et capturer. Avant chaque clic, prendre la cible avec `aim(rôle, nom exact)`, puis cliquer avec `clickHere(ms, cible)` : la prise s'arrête, sans rien déposer, si le nom manque ou existe en double, ou si un autre élément se trouve sous le pointeur, y compris un bandeau de la page posé sur un cadre (`iframe`) qui contient la cible. Ne pas ajouter `.first()`, qui ferait taire ce refus. Un nom partiel ou un choix par position reste possible avec Playwright seul ; écrire pourquoi dans le script du film. Les scripts des films déjà faits ne changent pas.
5. Écrire le fichier d'empreintes, y inclure `provenance-manifest.json`, puis écrire le `render_guarded.py` du film, et copier `index.html` en `baseline.html` : le garde exige cette copie et refuse de rendre sans elle. `python3 repin.py DOSSIER` vient après le témoin, qui écrit la référence de sortie dont il a besoin.
6. `python3 witness_reference.py DOSSIER` contrôle la composition (refus sans rendu si un texte est illisible ou déborde), rend le brouillon témoin, contrôle son contenu (refus sans référence s'il est muet, noir, figé, à cadence irrégulière ou s'il manque une voix) et écrit la référence de sortie ; regarder le témoin (`python3 contact_sheet.py VIDEO`), puis refiger.
7. `python3 render_guarded.py`, puis `python3 repin.py DOSSIER --record-output`, puis rendre de nouveau. Le garde écrit un reçu à côté du film (`…mp4.receipt.json`, non versionné) : `--record-output` refuse un film sans reçu, ou si le contenu de la fiche ou une autre entrée a changé depuis le rendu. La commande peut être relancée avec le même reçu après avoir inscrit les deux empreintes qu’il atteste. Un ancien reçu sans empreinte de fiche exige un nouveau rendu. Dès que la fiche porte l'empreinte d'un film, le garde refuse tout rendu qui ne redonne pas ce film, fichier entier. Pour rendre de nouveau, déplacer d'abord le film existant ailleurs : le garde ne l'écrase pas.
8. Mesurer l’audio du fichier effectivement livré, y compris si c’est un assemblage. Depuis `film-chain`, exécuter `python3 measure_audio.py CHEMIN_DU_MP4` et conserver sa sortie JSON avec le rapport de recette. Exemple pour créer un nouveau rapport dans un dossier de preuves existant.

   ```sh
   (set -C; python3 measure_audio.py CHEMIN_DU_MP4 > CHEMIN_DES_PREUVES/mesure-audio.json)
   ```

   `PASS` (code 0) signifie que la mesure a abouti. En cas de silence numérique, les trois valeurs sont `null` et `digital_silence` vaut `true`. Un fichier illisible, sans audio ou modifié pendant la lecture donne `UNVERIFIED` (code 2). L’interprétation du relevé se fait à l’écoute.
   Passer ensuite la recette sur le même fichier (voir « Passer la recette du film livré ») et corriger tout `FAIL` avant de faire regarder le film.
9. Faire regarder et écouter le film, relire sa fiche, puis consigner l’approbation éditoriale avec l’empreinte du MP4. Passer la fiche à `REVIEWED` et renseigner `film.approval.ref`. Dans `film-chain`, calculer l’empreinte du contenu relu, la reporter dans le document de validation sous cette forme, puis refiger avec `python3 repin.py DOSSIER` et vérifier la fiche.

   ```text
   Empreinte SHA-256 de la fiche : `EMPREINTE`
   ```

   ```sh
   python3 -c 'import json, sys; from pathlib import Path; from check_manifest import fiche_fingerprint; print(fiche_fingerprint(json.loads(Path(sys.argv[1]).read_bytes())))' CHEMIN_DE_LA_FICHE
   python3 check_manifest.py CHEMIN_DE_LA_FICHE
   ```

   Toute modification du contenu de la fiche invalide la liaison avec l’approbation. Refiger les entrées ne refait pas cette liaison. Le document de validation constitue la trace de la décision et relève de la relecture humaine.

## Limites connues

Ces outils rattrapent des erreurs de manipulation. Ils ne résistent pas à quelqu'un qui prépare délibérément le terrain sur la machine. Décision d'Alex du 24 novembre 2026, après la seconde revue indépendante (issue 15) : les cas suivants sont connus et ne sont pas corrigés.

- **Fichier modifié entre deux lectures.** Si le fichier d'empreintes change entre le relevé du garde et son précontrôle, le reçu peut décrire d'autres entrées que celles contrôlées.
- **Processus qui s'échappe.** Un descendant du rendu qui change de session et efface le jeton de son environnement survit à l'arrêt du rendu.
- **Dossier remplacé pendant l'écriture.** Un sous-dossier ordinaire au moment du contrôle, remplacé par un lien avant l'écriture, redirige la génération ou la capture.
- **Cible de génération qui est une entrée figée.** Les fichiers générés sont eux-mêmes figés par empreinte : une fiche qui nomme comme transcription un autre fichier figé le fait réécrire, sauf s'il s'agit de la fiche, du fichier d'empreintes, d'un média, de la source ou du document d'approbation.

Deux refus sont volontaires : le générateur n'accepte qu'un nom écrit sous sa forme simple (`sortie.txt`, pas `./sortie.txt`), et `repin.py` n'accepte que des noms écrits en clair dans l'appel qui construit `GUARD`.

## Installer la voix de synthèse

Les clips de narration sont produits par Kokoro 0.9.4, voix `ff_siwis`, sur ce Mac et sans service distant. L'environnement Python n'est pas versionné ; il se reconstruit depuis `voice-requirements.txt`, qui fige 94 paquets avec leurs empreintes. Depuis la racine du dépôt :

```bash
uv venv .venv-voice --python 3.12
uv pip install --python .venv-voice/bin/python --require-hashes -r experiments/2026-11-23-macbook-pro/film-chain/voice-requirements.txt
```

Pour un film neuf, renseigner ses phrases et les noms des WAV dans `provenance-manifest.json`,
puis lancer la synthèse depuis la racine du dépôt :

```bash
HF_HUB_OFFLINE=1 .venv-voice/bin/python experiments/2026-11-23-macbook-pro/film-chain/synthesize_kokoro.py CHEMIN_DU_FILM
```

La commande prépare les WAV à côté de la fiche et les dépose après la synthèse de toutes les
phrases. Elle écrit `narration-synthesis.json` en dernier. Si une phrase échoue, corriger la
cause et relancer sur le même dossier. Les deux autres voix font de même. Pour changer une phrase
d’un brouillon, voir « Refaire une seule phrase ». Pour une nouvelle version d’un film rendu,
repartir d’une copie de travail avec les destinations WAV et le rapport libres. Les scripts propres aux films
historiques restent à leur emplacement pour documenter leur fabrication.

- `.venv-voice/` pèse environ 900 Mo et n'est pas suivi par Git. Jusqu'au 24 novembre 2026, l'environnement était dans `/tmp`, que macOS vide.
- Le modèle (`hexgrad/Kokoro-82M`) est lu dans le cache local de Hugging Face. Sur une machine neuve, lancer une première fois sans `HF_HUB_OFFLINE=1` pour le télécharger.
- `voice-requirements.txt` est figé pour Python 3.12 sur macOS Apple Silicon (macOS 14 ou plus récent, exigence de `torch`).
- Vérifié le 24 novembre 2026 en resynthétisant hors film les trois phrases de la réservation : deux clips sur trois ressortent identiques à l'octet aux clips approuvés, le premier diffère, comme avant la réinstallation. Un clip approuvé ne se resynthétise donc pas : il se conserve.

## Installer la seconde voix, Libra-TTS

Seconde voix possible pour un film neuf, décidée par Alex le 28 novembre 2026 après écoute (ticket 75, essai dans `research/libra-tts-essai-2026-11-28.md`). Les films approuvés restent en Kokoro : leurs clips sont figés et ne se resynthétisent pas. Le garde et la fiche ne distinguent pas les deux voix ; la fiche ne cite que des clips.

Tout est figé : le code de `ekambrar100/Libra-TTS` au commit `2642632…7a09`, ses 23 paquets par empreintes dans `libra-requirements.txt`, et le modèle `Ekam/Libra-TTS` à la révision `a29b9e64…8c92`, dont `synthesize_libra.py` contrôle les sept fichiers par empreinte avant de le charger. Depuis la racine du dépôt :

```bash
uv venv .venv-libra --python 3.12
uv pip install --python .venv-libra/bin/python --require-hashes -r experiments/2026-11-23-macbook-pro/film-chain/libra-requirements.txt
.venv-libra/bin/hf download Ekam/Libra-TTS config.json tokenizer.json model.safetensors codec.safetensors \
  frontend/en_acronyms.txt frontend/en_lexicon.tsv frontend/zh_rare_tokens.json \
  --revision a29b9e64155bffd08966f180502ca412cb358c92 \
  --local-dir ~/.cache/frameforge/libra-tts/a29b9e64155bffd08966f180502ca412cb358c92
```

Puis, pour synthétiser les phrases de la fiche d'un film neuf :

```bash
.venv-libra/bin/python experiments/2026-11-23-macbook-pro/film-chain/synthesize_libra.py CHEMIN_DU_FILM --voice nina
```

- Huit voix : `nina` (par défaut), `sofia`, `aliya`, `maya`, `omar`, `jon`, `bob`, `sam`. Écoute d'Alex du 28 novembre 2026 sur une phrase : `nina` et `sam` « très bien », `aliya` et `bob` à écarter (détail dans `research/libra-tts-essai-2026-11-28.md`). Langue `fr`, graine 0, moteur MLX ; les styles de lecture du modèle ne sont pas exposés.
- `.venv-libra/` pèse environ 300 Mo et le modèle 950 Mo ; ni l'un ni l'autre n'est suivi par Git. Le téléchargement est la seule étape qui demande le réseau.
- Le script refuse d'écraser un clip ou un `narration-synthesis.json` déjà présent : pour recommencer, déplacer d'abord les clips. Il ne peut donc pas remplacer la voix d'un film approuvé.
- **Le niveau de chaque clip est ramené à −23 LUFS**, celui des clips Kokoro des films approuvés, par un réglage de volume seul : même gain sur tout le clip, ni compression ni filtre. Mesuré le 28 novembre 2026, Libra-TTS sortait environ 6 LU plus fort que Kokoro, avec 3,8 LU d'écart d'une phrase à l'autre et des crêtes à 0 dBTP. Le gain ne monte jamais au point de porter la crête au-dessus de −1 dBTP ; un clip muet est refusé. Le rapport note pour chaque clip le niveau d'origine, le gain et le niveau obtenu. Le niveau est mesuré par FFmpeg (`loudnorm`), sur des clips courts : précis à quelques dixièmes de LU.
- Libra-TTS n'a pas de réglage de vitesse : les durées des clips diffèrent de celles de Kokoro (réglé à 1,2), et les instants de la fiche sont à reposer.
- Vérifié le 28 novembre 2026 sur le Mac Studio (macOS 27.0), réseau coupé par `sandbox-exec` : les trois phrases de la réservation ressortent identiques à l'octet d'un passage à l'autre, et identiques aux clips de l'essai, produits par un autre environnement installé séparément. Le 7 décembre 2026, réseau coupé de la même façon, ces trois phrases et les cinq du film « En-têtes » ressortent identiques à l'octet sur le Mac Studio (macOS 27.2.1, FFmpeg 9.0.2) et sur le MacBook Pro (macOS 26.5.2, FFmpeg 9.0.1) ; les cinq clips des « En-têtes » sont ceux du film approuvé.
- Projet publié le 19 novembre 2026, un seul auteur, aucune version publiée : rien ne garantit son suivi. Tant que les empreintes ci-dessus tiennent, la synthèse ne dépend pas de lui.

## Utiliser une voix enregistrée, avec Qwen3-TTS

Troisième voix possible pour un film neuf, décidée par Alex le 26 décembre 2026 après écoute. En commandant un film, dire « avec ma voix » : c'est la voix `alex`. Kokoro reste la voix par défaut, et un film approuvé garde ses clips.

```bash
.venv-qwen/bin/python experiments/2026-11-23-macbook-pro/film-chain/synthesize_qwen.py CHEMIN_DU_FILM --voice alex
```

**L'enregistrement ne va jamais dans ce dépôt, qui est public.** Une voix est un dossier du Mac, `~/.local/share/frameforge/voix/NOM/`, avec `reference.wav` (l'enregistrement) et `reference.txt` (exactement les mots dits). N'imiter une voix qu'avec l'accord de la personne. Le rapport de synthèse, versionné, ne contient que le nom de la voix et l'empreinte de l'enregistrement.

Installation, depuis la racine du dépôt :

```bash
uv venv .venv-qwen --python 3.12
uv pip install --python .venv-qwen/bin/python --require-hashes -r experiments/2026-11-23-macbook-pro/film-chain/qwen-requirements.txt
.venv-qwen/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-Base \
  --revision fd4b254389122332181a7c3db7f27e918eec64e3 \
  --local-dir ~/.cache/frameforge/qwen3-tts/fd4b254389122332181a7c3db7f27e918eec64e3
```

- Modèle Qwen3-TTS (Apache 2.0, 4,2 Go), moteur `mlx-audio` 0.6.13 (MIT). Les onze fichiers du modèle sont contrôlés par empreinte avant chaque synthèse. Sur le Mac Studio, le dossier du modèle est un lien vers celui de VoxQwen, pour ne pas le garder deux fois.
- Mêmes règles que Libra-TTS : rien n'est écrasé, chaque clip est ramené à −23 LUFS, le lexique `prononciation.json` est suivi, aucun réseau. Langue française, graine 0. Chaque clip finit par 0,2 seconde de silence : le moteur s'arrête souvent sur la dernière syllabe, et la recette croirait la phrase coupée.
- Durée de l'enregistrement : 30 secondes pour la voix `alex`. Comparée à 8, 9 et 16 secondes sur quatre phrases, cette durée ressemble un peu plus à la vraie voix (0,969 contre 0,957 à 0,964, mesure du timbre par le modèle lui-même) ; à l'oreille, Alex n'a pas entendu de différence nette.
- Compter environ 9 secondes de calcul par phrase, et reposer les instants de la fiche : les durées diffèrent de celles des autres voix.

## Refaire une seule phrase

Pour un brouillon dont une phrase, ou sa prononciation, a changé après la voix. Corriger la fiche ou `prononciation.json`, puis relancer la même commande, avec la même voix, en ajoutant `--corriger` :

```bash
.venv-qwen/bin/python experiments/2026-11-23-macbook-pro/film-chain/synthesize_qwen.py CHEMIN_DU_FILM --voice alex --corriger
```

- Seules les phrases changées, ajoutées ou dont le son manque sont redites. Les autres sons ne bougent pas, y compris une prise remplacée à la main.
- Les anciens sons remplacés et leur rapport vont dans `local/voix-remplacees/`, que Git ignore. Pour refaire une phrase inchangée, déplacer d'abord son WAV ailleurs.
- La durée de la phrase change : relancer ensuite `place_cues.py` et `build_from_fiche.py`, puis réécouter.
- Refusé sans rien écrire : film déjà rendu ou approuvé, autre voix ou autre réglage que ceux du rapport, rien à corriger. Une panne remet les anciens sons.

## Contrôler la narration

À lancer après la synthèse, avec l'interface `cohere-transcribe-ui` ouverte sur le Mac par `server.py --full` :

```bash
python3 controler_narration.py DOSSIER_DU_FILM --rapport RAPPORT.json
python3 controler_narration.py --paires PAIRES.json --rapport RAPPORT.json --ecoutes DOSSIER
```

La seconde forme sert à un autre audio, un podcast par exemple : `PAIRES.json` est une liste de `{"nom", "audio", "texte"}`, avec des chemins relatifs à ce fichier.

- **Codes de sortie** : 0 (`PASS`, rien à écouter), 1 (`FAIL`, refus ou moteur absent), 2 (`UNVERIFIED`, passages à écouter).
- **Niveaux** : `confirme`, les deux modèles entendent la même chose ; `incertain`, ils entendent deux choses différentes ; `nombre`, un nombre est en cause, même pour un seul modèle ; `isole`, un seul modèle doute, noté dans le rapport sans être demandé à l'écoute.
- **Mot récurrent** : signalé cinq fois ou plus, un même mot n'est annoncé qu'une fois, avec son compte.
- **Ce que le contrôle ne dit pas** : le ton, les pauses, la qualité de la voix, et les fautes qui ne changent presque pas le son, comme un accord muet : « fichiers » et « fichier » s'entendent pareil. « Les » et « le », « six » et « si » sont distingués depuis le 26 décembre 2026. Une alerte peut venir du modèle plutôt que de la voix. `PASS` ne remplace pas l'écoute humaine.
- **Avant une série** : produire et écouter en entier un seul audio, choisi avec des numéros, des sigles et des mots anglais. Vingt-six podcasts ont été produits sans leur annonce d'ouverture, faute de cet essai (décembre 2026).
- **Avant de corriger une alerte** : refaire transcrire un extrait d'une quinzaine de secondes autour de l'instant signalé. Sur un fichier long, les modèles répètent ou déforment parfois un mot bien dit : quatre alertes sur huit ont disparu ainsi le 24 décembre 2026.

## Corriger une prononciation sans changer le texte écrit

Écrire `prononciation.json` dans le dossier du film : `{"vidéoprojecteur": "projecteur vidéo"}`. Les trois synthèses donnent la valeur de droite à la voix. La fiche, les sous-titres et la transcription gardent le mot écrit. Seuls les mots entiers sont remplacés, sans tenir compte des majuscules ni de la forme de l'apostrophe (droite ou courbe), et le rapport de synthèse garde les deux textes. `controler_narration.py` signale alors l'écart entre le mot écrit et le mot entendu : c'est voulu, une personne doit l'accepter.

Il n'y a pas de cache de voix. Une synthèse relancée refuse d'écraser un clip, quel que soit le réglage changé ; `--corriger` refait les seules phrases changées d'un brouillon. La recette compare ensuite le rapport de synthèse à la fiche, au lexique et aux clips : un texte ou une prononciation changés après la voix donnent `FAIL`. Une voix ou une vitesse changée dans le code ne se voit pas ici : le rapport dit seulement laquelle a servi.

## Passer la recette du film livré

```bash
python3 recette.py DOSSIER_DU_FILM --rapport RAPPORT.json --ecouter --images DOSSIER
```

La recette relit le MP4 lui-même, pas ses sources. Elle réutilise `check_manifest.py`, `content_check.py` et `controler_narration.py`, puis ajoute ce qu'ils ne voyaient pas. Le rapport porte l'empreinte du film et de la fiche ; il n'est jamais écrasé.

- **Sorties** : MP4, SRT, VTT et transcription présents et non vides, sinon `FAIL`.
- **Décodage et durée** : film lu en entier, durée et nombre d'images attendus.
- **Voix** : phrase absente, phrase coupée en fin de créneau, son en dehors des créneaux. Un silence de plus de 1,5 s dans une phrase ou à sa fin est à écouter. Un mot perdu plus court ne se voit qu'avec `--ecouter`.
- **Gestes** : le film est comparé à sa propre capture, juste avant et juste après chaque résultat daté du journal, puis à la fin de son sous-titre. À ces trois instants, un gel, un décalage, un cadre qui masque le résultat ou une attente coupée au montage donnent `FAIL`. Un défaut placé entre ces instants n'est pas vu. Un plan fixe voulu est accepté, car la capture est immobile elle aussi. Un changement trop petit pour être mesuré est à regarder.
- **Présence** : chaque élément prévu est cherché dans toutes les images de sa fenêtre (voir « Vérifier la présence des éléments prévus »). Un film sans repère est `UNVERIFIED` sur ce point.
- **Synchronisation** : les voix de la fiche et les changements d'image déclarés sont cherchés dans le MP4 (voir « Vérifier la synchronisation après une coupe »). Un film sans déclaration est `UNVERIFIED` sur ce point.
- **Métadonnées** : chemins du poste et jetons dans le MP4 et les textes donnent `FAIL` ; une adresse électronique est à confirmer, car elle peut être fictive.
- **Parole** (`--ecouter`) : les phrases sont extraites du MP4, puis entendues par le moteur local. Un écart est à écouter, jamais un `FAIL` automatique.
- **Revue humaine** : `UNVERIFIED` tant que ce fichier précis n'est pas approuvé.

Code de sortie : 0 tout passe, 1 au moins un `FAIL`, 2 des points à regarder ou à écouter. `--images` garde l'image d'avant et l'image d'après de chaque geste, pour la personne qui relit ; le dossier doit être vide. Un `PASS` n'autorise aucune diffusion.

Seuils relevés le 26 décembre 2026 sur 46 films du dépôt, tous acceptés sans `FAIL`. Limites : la recette ne lit pas le texte affiché, ne juge ni l'intonation ni la clarté du récit, et ne cherche pas de données personnelles dans les images.

## Vérifier la présence des éléments prévus

Un MP4 peut se décoder en entier et avoir perdu un sous-titre ou une couche, même sur une seule image. `witness_reference.py`, `content_check.py` et `recette.py` le cherchent si le dossier du film contient `presence-reference.json`.

```json
{"version": 1, "elements": [
  {"element": "caption1",
   "image_ref": "reperes/caption1.png", "image_sha256": "EMPREINTE",
   "without_ref": "reperes/fond.png", "without_sha256": "EMPREINTE",
   "fixed_background": true, "origin": "D'où vient l'image"}
]}
```

- **Deux images PNG par repère**, opaques (l'outil le vérifie), à la taille du film : l'image attendue, puis la même sans l'élément. Elles ne doivent différer que par lui : une image « sans » prise à un autre instant de la capture étend la mesure à tout ce qui a bougé. Les produire sans lire le film jugé : un repère tiré d'un film abîmé validerait son défaut.
- **Zone mesurée** : le rectangle qui entoure les différences de ces deux images, en rouge, vert et bleu. Tout le rectangle compte, car une partie de l'élément peut avoir la couleur du fond. Le rapport donne sa part de l'image : 100 % pour un sous-titre signale une paire mal faite.
- **Champs exigés** : `element`, `origin`, et `scene_id` pour une couche ajoutée, sont des textes avec au moins une lettre ou un chiffre. `null` n'en est pas un. Un champ absent, vide ou d'un autre type donne `UNVERIFIED`.
- **Éléments attendus** : ceux de la composition, sous leur identifiant (`form-capture`, `title`, `caption1`, `insert1`), avec la fenêtre que donne la fiche. Toute autre couche se déclare avec un nom libre, `scene_id`, `start_s` et `end_s`. Une couche que personne ne déclare n'est pas cherchée.
- **Fenêtre** : images dont l'instant est compris entre le début, inclus, et la fin, exclue, arrondis comme la composition les écrit. Le film doit être à 30 images par seconde exactement, sinon `UNVERIFIED`. Aucune image de grâce. `start_s` et `end_s` restreignent un repère ; les images qu'aucun repère ne couvre restent `UNVERIFIED`.
- **Seuil** : celui de la comparaison de deux rendus, 16 sur 255 dans une case de 96 × 54.
- **Fondu prévu** : un repère par image du fondu, ou `UNVERIFIED` pour ces images. Ce n'est jamais une disparition.
- **Fond mobile ou sous-titre animé** : mettre `fixed_background` à `false` dès que quelque chose bouge dans le rectangle, même entre deux parties de l'élément (un cadre autour de la capture, par exemple). L'élément reste `UNVERIFIED` et se regarde à l'œil. Le déclarer fixe à tort donne un faux `FAIL`.

Une image perdue donne `FAIL`, avec la scène, l'élément, les images et les instants. La cause n'est pas départagée : élément absent, recouvert ou altéré donnent les mêmes pixels.

**Ce qu'un `PASS` affirme** : sur chaque image de la fenêtre, le rectangle de chaque élément déclaré ressemble à l'image attendue, à 16 sur 255 près par case et par couleur, dans un film à une seule piste vidéo. **Ce qu'il n'affirme pas** : que le repère est juste, ni que le reste de l'image est intact, ni que le texte est lisible, synchronisé avec la voix ou approuvé par une personne. Les fichiers SRT et VTT, séparés de l'image, restent contrôlés par la fiche.

La liste qui suit est aussi dans le [rapport de l'issue nº 126](../../../research/premiere-reference-126-2027-01-01.md).

Limites où un film abîmé garde son `PASS` :

- **Détail trop petit ou trop pâle** : la perte change une case de 16 sur 255 ou moins. C'est le cas d'un détail de quelques pixels, d'un texte presque de la couleur de sa bande, ou d'une opacité de 95 %. Baisser le seuil refuserait des films réencodés sains. Pour un texte sur une bande, ajouter un second repère dont l'image « sans » garde la bande vide : si le texte ne s'en distingue pas, le résultat devient `UNVERIFIED`.
- **Bord de l'élément de la couleur du fond** : une partie qui dépasse du rectangle sans se distinguer du fond n'est pas mesurée. Rien, dans les deux images, ne dit qu'elle existe.
- **Repère faux** : paire inversée, tirée d'un film abîmé ou d'un autre film qui lui ressemble. L'origine est exigée, pas vérifiée. Quelques caractères vides qu'Unicode classe parmi les lettres, comme U+3164, passent pour un texte visible.
- **Hors du rectangle ou de la fenêtre** : un élément resté à l'écran trop longtemps, affiché trop tôt ou en double, et une couche que personne ne déclare, ne sont pas cherchés.
- **Zone réduite** : si les deux images du repère de la capture ne diffèrent que dans un coin, seul ce coin est mesuré. Lire la part de l'image dans le rapport.
- **Autre message du moteur** : seuls `skipping overlay` et `layer decode/blit failed` sont cherchés. Le moteur a d'autres messages d'omission (sous-composition ignorée, son retiré, fichier externe écarté) ; ils n'annoncent pas une couche abandonnée et ne sont pas contrôlés ici.
- **Message entrelacé** : si un autre message s'écrit au milieu de chacune de ces deux expressions, elles ne se reconnaissent plus.
- **Message écrit après la fin du moteur** : un processus que le moteur laisse derrière lui peut encore écrire. Le journal est jugé dès que le moteur se termine, sans attendre ce processus.
- **Journal importé incomplet au début, ou d'un autre rendu** : `--journal` ne prouve ni que le fichier commence au début du rendu, ni qu'il est celui du témoin. Seul le rendu lancé par `witness_reference.py` donne ces deux certitudes.

Limites où un film sain n'obtient pas `PASS` :

- **Fichier ou dossier nommé comme le message** : un journal qui cite `skipping overlay.mp4` est refusé, car ce nom ne se distingue pas à coup sûr du message. Renommer le fichier, puis rendre de nouveau.
- **Journal qui contient autre chose qu'un rendu** : `UNVERIFIED` si des données y sont illisibles, si deux rendus s'y suivent, ou si une ligne inconnue suit la validation. C'est le cas quand la réponse de `witness_reference.py` ou du garde est enregistrée dans le même fichier. Garder un journal par rendu, avec les seuls messages du moteur.
- **Film à plusieurs pistes** : sans exactement une piste vidéo et une piste son, le témoin est refusé et la présence est `UNVERIFIED`. La mesure lit la première piste, un lecteur peut en jouer une autre. L'inventaire des pistes relève de l'[issue nº 131](https://github.com/Alexmacapple/frameforge/issues/131).
- **Fond mobile ou sous-titre animé** : déclarer `fixed_background` à `false`. L'élément reste `UNVERIFIED` et se regarde à l'œil. Un fond déclaré fixe à tort donne un faux `FAIL`, même si seul l'intérieur d'un cadre bouge.
- **Film très compressé** : à CRF 45 et au-delà sur la mire d'essai, il est refusé comme altéré, même si rien n'y manque.
- **Cadence autre que 30 images par seconde** : `UNVERIFIED`, même si tout est présent.
- **Écran bloqué** : un terminal en pause ne change ni le jugement ni l'écriture de la référence, mais il peut retenir la fin de la commande.

## Vérifier la synchronisation après une coupe

Un MP4 peut avoir la bonne durée, des voix dans leurs créneaux, et un son en avance de 0,3 s après une coupe. `recette.py` et `comparer_rendus.py` le mesurent si le dossier du film contient `synchronisation-reference.json`.

```json
{"version": 1,
 "tolerance_s": 0.034, "tolerance_origin": "Une image à 30 images par seconde",
 "cuts_s": [2.0],
 "images_s": [1.0, 3.0], "images_origin": "Montage écrit du film",
 "removed_refs": ["ancienne-voix.wav"]}
```

- **Voix** : rien à déclarer. La place prévue vient de la fiche, le son attendu vient de ses clips. Chaque voix est cherchée dans le MP4 décodé, selon ses horodatages, puis retranchée du son par passages de 50 ms. Un passage compte à l'instant où il s'entend. Ce qui reste n'est expliqué par aucune voix : syllabe déplacée, trou, voix retirée, musique.
- **Images** (`images_s`) : instants où l'image doit changer, pris dans le montage ou la fiche, jamais dans le film jugé. Il faut un seul changement à moins de 0,5 s de chacun. La fin d'un sous-titre ne suffit pas toujours : avec ce seul choix, 31 des 46 films sains du dépôt restent `UNVERIFIED`, car l'image change encore autour. Choisir un changement net et isolé, scène par scène, puis vérifier que le film sain passe.
- **Coupes** (`cuts_s`) : toutes les coupes du montage. Il faut au moins une voix et une image de chaque côté, là où elles sont mesurées, et non là où elles étaient prévues. Une voix compte si un passage de 50 ms s'entend en entier à 20 ms au moins de la coupe : plus près, ou à cheval, elle ne prouve aucun côté. Chaque scène de la fiche en demande autant, même sans coupe déclarée.
- **Tolérance** : propre au film, 0,1 s au plus. Point de départ raisonnable : une image, soit 0,034 s. Au-delà d'une image, la déclaration doit être figée avec un film rendu : présente dans les empreintes des entrées, elles-mêmes reprises par la fiche avec l'empreinte du MP4. Sinon, `UNVERIFIED`. Dans une comparaison, c'est la référence qui doit la déclarer et la figer : le film jugé ne peut pas se l'accorder. Pour la figer, ajouter le fichier à `input-pins.json` et à la liste `CONFIG` du `render_guarded.py` du film avant le rendu.
- **Origines** : deux textes d'au moins une lettre ou un chiffre. `null` n'en est pas un.
- **Voix retirées** (`removed_refs`, facultatif) : clips des segments coupés. En retrouver un morceau qu'aucune voix de la fiche n'explique donne `FAIL`.
- **Pistes** : une piste vidéo et une piste son, pas davantage ; un son en mono, ou en stéréo avec le même son à gauche et à droite. Sinon, `UNVERIFIED` : un lecteur peut jouer une autre piste que la première, et la mesure n'écoute pas les autres canaux d'un 5.1. L'inventaire des pistes relève de l'issue nº 131.

Un écart au-delà de la tolérance donne `FAIL`, avec prévu, mesuré, écart et tolérance. Un repère absent, ambigu ou illisible, ou un son que rien n'explique, donne `UNVERIFIED` avec l'instant et la raison. Retirer un sous-titre n'est pas une coupe : la fiche impose un sous-titre par phrase, et son contrôle refuse un fichier SRT ou VTT amputé.

**Ce qu'un `PASS` affirme** : le MP4 a une seule piste vidéo et une seule piste son, en mono ou en stéréo. Sous 1 kHz environ, les voix de la fiche, chacune à sa place à la tolérance près, expliquent tout le son, sauf ce qui reste sous -50 dBFS ou plus de 13 dB sous la voix qui l'entoure. À chaque instant déclaré, l'image change, à la tolérance près, et une seule fois à moins de 0,5 s. Dans chaque scène, et de chaque côté d'une coupe déclarée, au moins une voix et une image sont mesurées à cet endroit du film. **Ce qu'il n'affirme pas** : que les instants déclarés sont les bons, que l'image qui apparaît est celle attendue, que le volume convient, ni qu'une personne perçoit le film comme synchrone.

Limites connues, où un film abîmé garde son `PASS` :

- **Repère d'image trompeur** : il prouve que l'image change à cet instant, et nulle part ailleurs à moins de 0,5 s. Il ne dit pas ce qui apparaît. Un autre changement à sa place passe, si le résultat attendu arrive plus d'une demi-seconde après. Pour un geste de la fiche, le contrôle « gestes » voit ce retard.
- **Image entre deux repères** : elle n'est pas mesurée. Une coupe oubliée au milieu d'une scène n'est pas signalée pour l'image. L'image d'un segment retiré relève du contrôle de présence.
- **Déclaration faite après coup** : un repère relevé sur un film abîmé valide son défaut. Une déclaration récrite dans le film et dans sa référence aussi.
- **Tolérance relevée après coup** : les empreintes montrent une modification accidentelle, pas une réécriture voulue qui les recalcule toutes. La recette, seule devant un dossier entièrement récrit, accepte alors un écart allant jusqu'au plafond de 100 ms ; le comparateur aussi, si la référence est récrite de même. Ce qui le montre : comparer à une référence intacte, lire l'historique Git, ou relire la déclaration. Pour un film `REVIEWED`, le document d'approbation nomme l'empreinte de la fiche : une déclaration figée avec les entrées, puis récrite, fait échouer le contrôle `fiche` tant que ce document n'est pas récrit lui aussi.
- **Son discret** : un son en trop, ou une syllabe absente ou déplacée, passe sous -50 dBFS, à plus de 13 dB sous la voix qui l'entoure, ou au-dessus de 1 kHz environ.
- **Volume** : une voix affaiblie passe tant qu'elle dépasse -50 dBFS dans le film.
- **Fiche ou clip de voix faux** : ils servent de référence. Leurs empreintes sont contrôlées ailleurs.

À l'inverse, un film sain peut rester `UNVERIFIED` : musique ou bruit de fond, voix compressée ou égalisée au montage, son différent à gauche et à droite ou ni mono ni stéréo, voix trop courte ou trop proche d'une coupe, coupe déclarée à 0 s ou à la fin du film, image qui change encore à moins de 0,5 s d'un repère.

## Comparer deux rendus

```bash
python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport RAPPORT.json
python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport RAPPORT.json --changee SCENE
```

Copier le dossier du film avant de le modifier : c'est la version « avant ». Deux MP4 n'ont pas à être identiques. Durée, nombre d'images, image, son et repères sont comparés pour chaque scène. L'image ou le son d'une scène annoncée par `--changee` doit différer ; une fiche modifiée ne suffit pas. Toutes les autres scènes et leurs textes doivent rester les mêmes. Un détail plus petit qu'un centième de la largeur peut passer. Code de sortie : 0 si les rendus se valent, 1 sinon, 2 si la synchronisation reste sans preuve.

Une scène annoncée changée doit rester synchrone : le rendu « après » passe le contrôle de synchronisation, et un décalage prouvé donne `FAIL`. Sans `synchronisation-reference.json`, la comparaison d'un changement annoncé rend `UNVERIFIED` (code 2), plus `PASS`. Sans changement annoncé ni déclaration d'un côté ou de l'autre, rien ne change.

La déclaration du film « avant » borne celle du film « après » : la plus petite des deux tolérances s'applique, plus d'une image demande que le film « avant » la déclare et l'ait figée, et un repère, une coupe ou une voix retirée que le film « après » ne déclare plus donne `UNVERIFIED`. C'est aussi le cas d'un repère déplacé exprès dans une scène changée : à une personne de dire si c'était voulu.

Relevé du 26 décembre 2026 sur le film de réservation, HyperFrames 0.8.33 : six rendus sur le Mac Studio, avec 1, 2 et 4 processus, donnent le même fichier à l'octet près. Face au film approuvé, rendu sur le MacBook Pro, le son est identique et l'écart d'image ne dépasse pas 4 sur 255. Ce relevé ne vaut que pour ce film court.

### Reprendre sans refaire ni recommencer à l'aveugle

- **Une seule scène change** : refaire son clip (« Refaire une seule phrase » pour un brouillon, une copie de travail pour un film rendu), ses repères et le film ; garder les autres clips. L'ancienne approbation ne vaut plus, la recette est à repasser sur le film entier.
- **Pages filmées** : la chaîne filme des pages locales, qui repartent de zéro à chaque ouverture. Pour une application qui enregistre sur un serveur, une nouvelle session de navigateur n'efface rien : restaurer une copie connue des données de démonstration avant chaque prise, et le noter au journal. Sans ce moyen, ne pas filmer.
- **Réponses réseau rejouées** : Playwright sait déjà les enregistrer et les rejouer (`routeFromHAR`). La chaîne n'en a pas eu besoin jusqu'ici. Si un film l'utilise un jour, le dire dans le film et dans la fiche : c'est une simulation, pas une observation.
- **Appel extérieur au résultat incertain, payant ou non** : regarder d'abord si l'opération a eu lieu, puis décider. Aucune relance automatique.

## Mettre les films approuvés à l'abri

À refaire après chaque approbation, sur le support choisi par Alex :

```bash
python3 copier_approuves.py .. /Volumes/SUPPORT/frameforge-approuves
python3 copier_approuves.py .. /Volumes/SUPPORT/frameforge-approuves --verifier
```

La première commande copie ce qui manque, la seconde relit le support sans rien écrire. Créer d'abord le dossier de destination : un support débranché est refusé. Un fichier qui ne correspond plus à sa fiche n'est pas copié, et une copie différente n'est jamais remplacée. Un film dit approuvé dont la fiche échoue à `check_manifest.py` est copié, mais signalé (`fiche_en_echec`). Code de sortie : 0 si tout est à l'abri, 1 sinon.

Support choisi par Alex le 26 décembre 2026 : le MacBook Pro, dossier `~/Claude/projets-ne-pas-versionner/frameforge-films-approuves/`. Depuis le Mac Studio, faire la première commande vers un dossier temporaire vide, l'envoyer avec `rsync -a --ignore-existing`, puis lancer `--verifier` **sur le MacBook Pro**, dépôt à jour, avec `.venv-voice/bin/python` (le Python du système est trop ancien). Copie du 26 décembre 2026 : 34 films, 575 fichiers, 727 Mo, relecture sur place en code 0.

## Pièges constatés

- **`ENOTCACHED` au lancement d'un rendu : la fiche de HyperFrames manque dans le cache npm.** Le rendu n'a pas de réseau et ne peut pas la redemander. Lancer une fois, avec le réseau, `HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.8.33 --version`, puis rendre de nouveau. Constaté le 26 décembre 2026 sur le Mac Studio.

- **Écrire les nombres en lettres pour Libra-TTS.** Le 23 décembre 2026, voix nina, même phrase et vingt numéros de trois chiffres : 15 bien entendus par les deux modèles en chiffres, 20 en lettres. « 199 » s'entend « 180 » ou « 1980 ».

- **Les médias figés ne sont pas dans Git.** Une capture, un clip ou un film n'est pas versionné : l'écraser, c'est perdre le film approuvé. `capture_lib.cjs` refuse d'écraser une capture existante ; pour un essai, définir `FF_CAPTURE_OUT`. Les films approuvés ont une copie vérifiée sur le MacBook Pro, à compléter après chaque nouvelle approbation (voir « Mettre les films approuvés à l'abri »).
- **Refiger n'est pas approuver.** `repin.py` rend cohérentes des empreintes ; il ne dit pas que le changement est voulu. Relire ce qu'il affiche avant de commiter.
- **Une nouvelle synthèse de voix peut donner un autre son**, même avec une graine fixe. Elle demande une nouvelle écoute.
- **Un résultat qui se fait attendre se date avec `appear`, pas avec `locator.waitFor`.** L'attente de Playwright espace ses essais jusqu'à une demi-seconde : le journal datait le résultat de 0,3 à 0,5 s trop tard. `appear(sélecteur)`, fourni à `play`, relit la page à chaque image. Un résultat qui suit aussitôt un clic n'est pas concerné.
- **Un film approuvé sans journal de capture lisible est en échec.** Pour un brouillon, c'est un manque (UNVERIFIED) ; dès que la fiche dit `REVIEWED` ou `APPROVED_FOR_RELEASE`, c'est un FAIL du contrôle `statuses` : rien ne prouve ce que le film dit avoir observé. Décision du 24 novembre 2026 (issue 15).
- **Le garde d'un film nomme ses fichiers en clair.** `repin.py` lit `pins_ref`, `reference_ref` et `output` dans l'appel qui construit `GUARD`, sans exécuter le fichier : un nom passé par une variable est refusé.
- **Rien n'est écrit à travers un lien symbolique.** Le générateur et la capture refusent un fichier ou un sous-dossier qui est un lien, et un nom qui sort du dossier du film.
- **Un film présent sans son reçu de rendu bloque le rendu suivant.** Cela arrive si le rendu est arrêté entre le dépôt du film et l'écriture du reçu. Le garde répond `…_output_without_receipt` : déplacer le film ailleurs, puis rendre de nouveau.
- **Le contrôle de composition ne mesure que le texte de la composition.** Titre et sous-titres, relevés à quelques instants du film, au seuil de HyperFrames (3 pour 1) ; l'interface filmée dans la capture n'est pas mesurée. Il se lance sur la copie isolée, jamais sur le dossier du film : `baseline.html` à côté d'`index.html` y fait deux compositions à la racine, et HyperFrames ne mesure alors plus rien.
- **Le contrôle de contenu voit un film vide ou amputé, pas un film faux.** Une voix qui dit autre chose, une image qui montre la mauvaise page ou un son trop fort passent. Nos films sont immobiles 88 à 96 % du temps (mesuré le 28 novembre 2026 sur six témoins) : seule une image unique sur presque tout le film est refusée, pas un plan fixe de plusieurs secondes.
- **FFmpeg fait partie de l'environnement de rendu et n'est pas figé.** Relire un film existant ne dépend plus de sa version : l'empreinte des paquets écarte la ligne `#software` (ticket 73). Mais HyperFrames écrit le film avec le FFmpeg de la machine, et le film porte sa version (`encoder` dans `expected_format_tags`) : un rendu fait après une mise à jour de FFmpeg ne redonnera pas le film approuvé. Les films approuvés au 27 novembre 2026 sortent de FFmpeg 9.0.1.
- **Les contrôles natifs du navigateur de capture sont en anglais** (« Choose File », « No file chosen »). `FF_CAPTURE_LANG=fr-FR` les met en français ; elle demande le Chromium complet à la place du navigateur allégé, seul à les traduire (mesuré le 28 novembre 2026, Playwright 1.64.1), et la langue est notée au journal de capture. Sans elle, rien ne change. Une liste déroulante native ne se déroule dans aucun des deux : le script du film y pose la valeur.
- **Le presse-papiers est refusé par défaut.** Pour filmer une copie, le script du film l'autorise lui-même : `page.context().grantPermissions(['clipboard-read', 'clipboard-write'])`.
- **Aucun contrôle automatique ne voit un pointeur qui masque un résultat.** Regarder une planche d'images de la capture.
- **Un seul pointeur, même au-dessus d'un cadre.** Un cadre (`iframe`) transmet la position de la souris à la page, qui dessine seule le pointeur. Avant le 29 novembre 2026, le cadre dessinait le sien et le gardait : les captures plus anciennes peuvent montrer deux pastilles. Un cadre qui interdit les scripts ne transmet rien : le pointeur attend alors à son bord.
