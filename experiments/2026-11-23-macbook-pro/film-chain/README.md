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
- `witness_reference.py` : rend le brouillon témoin (HyperFrames 0.8.33, mêmes options que le garde, télémétrie coupée) et écrit `output-reference.json` ; `--from` part d'un témoin déjà rendu. Refuse la fiche d'un film déjà rendu et un témoin dont les images n'arrivent pas à intervalles réguliers, même si leur moyenne est de 30 par seconde. N'écrase pas un témoin. Si l'écriture échoue, la référence précédente reste intacte.
- `composition_check.py` : contrôle la composition sans la rendre, par `hyperframes check` 0.8.33 dans le bac à sable sans réseau, sur une copie des seules entrées du garde. Refuse une erreur de lint ou d'exécution, un texte qui déborde, un texte illisible, et toute mesure absente. `witness_reference.py` le lance avant de rendre le témoin ; il se lance aussi seul sur le dossier d'un film (code 0, 1 ou 2). Le verdict vient des compteurs du rapport : HyperFrames répond « ok » et sort en code 0 avec des sous-titres illisibles (mesure du 27 novembre 2026, issue 70). Environ 80 secondes par film.
- `test_composition_check.py` : chaque motif de refus sur des rapports construits ; le témoin n'est pas rendu si la composition est refusée ; le vrai HyperFrames sur des copies du film 47 (saine, sous-titres illisibles, seconde composition à la racine).
  Le contrôle par mutation rejoue toute cette suite pour `composition_check.py`. Pour le garde et la fiche, il n'en rejoue que les tests du témoin : les trois tests avec le vrai HyperFrames durent près de quatre minutes.
- `content_check.py` : contrôle le contenu du brouillon témoin avant qu'il devienne la référence, par trois filtres de FFmpeg et sa mesure de niveau, sans rien modifier. Refuse un son muet, une phrase de la fiche dont le créneau est silencieux, un écran noir sur la moitié du film, une seule image tenue sur 90 % du film (ticket 78), ou un fichier qui porte autre chose qu'une vidéo et un son : les mesures ne lisent qu'une piste de chaque nature, et un lecteur peut en jouer une autre (issue 131). `test_content_check.py` : chaque refus sur des mesures construites, puis sur des témoins fabriqués par FFmpeg ; un témoin refusé n'écrit pas de référence ; les témoins de la chaîne sont acceptés. Comme pour le contrôle de composition, ses refus ne sont pas mutés par `mutation_check.py`.
- `test_outils_fiche.py` : les deux outils redonnent les valeurs posées à la main pour le film 47, et leurs refus ; un fichier d'empreintes absent donne un FAIL du contrôle de fiche.
- `capture_lib.cjs` : navigateur, pointeur visible, horloge, journal et conversion des captures. `FF_CAPTURE_STATE` y charge un état de navigateur préparé (newsletters d'un chapitre précédent), dont le nom et l'empreinte sont notés au journal de capture.
- `test_repin.py` : tests de `repin.py`.
- `test_capture_lib.py` : le dépôt d'une capture n'écrase rien et n'écrit rien à travers un lien, avec un faux navigateur et le vrai ffmpeg. Avec un vrai navigateur : un clic douteux arrête la prise, et un serveur local vérifie que rien n'a été envoyé. Ces tests sont sautés sans Playwright ; donner son dossier par `FF_PLAYWRIGHT` (sur le Mac Studio, celui du projet `oui-dire`).
- `test_guard_main.py` : verdict, code de sortie et reçu de rendu du garde, sans média.
- `test_rendu_garde.py` : l'enveloppe de rendu ne dépose ni un film refusé par son contrôle, ni un film dont une source a changé pendant le rendu ; HyperFrames y est remplacé par une copie de fichier.
- `test_corriger_narration.py` : pour les trois voix, une panne ne laisse rien derrière elle et une phrase changée se refait seule.
- `prises.py` : autres prises d'une phrase inchangée d'un brouillon, à écouter, garder ou abandonner ; l'original reste en place jusqu'au choix (voir « Essayer d'autres prises d'une phrase inchangée »). `test_prises.py` : la demande, le choix, le retour à l'original et l'arrêt avant chaque écriture, avec de faux moteurs et sans lecture sonore.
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
- `comparer_rendus.py` : compare deux rendus scène par scène, avec des tolérances mesurées (voir « Comparer deux rendus »). `test_comparer_rendus.py` : réencodage accepté, défaut local signalé dans sa scène, ancien rendu refusé ; piste d'audiodescription perdue, échangée, muette ou retardée refusée, piste illisible jamais acceptée, sur des films à une ou plusieurs pistes son fabriqués par FFmpeg.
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
- Les anciens sons remplacés et leur rapport vont dans `local/voix-remplacees/`, que Git ignore. Une phrase inchangée se reprend autrement : voir la section suivante.
- La durée de la phrase change : relancer ensuite `place_cues.py` et `build_from_fiche.py`, puis réécouter.
- Refusé sans rien écrire : film déjà rendu ou approuvé, autre voix ou autre réglage que ceux du rapport, rien à corriger. Une panne remet les anciens sons.

## Essayer d'autres prises d'une phrase inchangée

Pour un brouillon dont la phrase est juste, mais mal dite. Relancer la commande de la voix avec `--prises` et l'identifiant de la scène, ou le nom du clip :

```bash
.venv-qwen/bin/python experiments/2026-11-23-macbook-pro/film-chain/synthesize_qwen.py CHEMIN_DU_FILM --voice alex --prises scene-2
```

Trois prises au plus ; `--nombre 1` ou `--nombre 2` en demande moins. Ensuite, depuis `film-chain` :

```bash
python3 prises.py CHEMIN_DU_FILM
python3 prises.py CHEMIN_DU_FILM ecouter scene-2 1
python3 prises.py CHEMIN_DU_FILM ecouter scene-2 1 --voisines
python3 prises.py CHEMIN_DU_FILM garder scene-2 1
python3 prises.py CHEMIN_DU_FILM garder scene-2 original
python3 prises.py CHEMIN_DU_FILM clore scene-2
```

- **Sans commande** : chaque essai en cours, une ligne par son, avec sa durée, sa graine et le début de son empreinte ; puis le son qui est dans le film. Si ce son ne correspond à aucun fichier intact de l'essai, la liste dit qu'aucun choix n'est possible. Un essai dont la phrase a quitté la fiche est annoncé comme orphelin, avec son dossier.
- **`ecouter`** : joue une prise ou l'original, seul, ou entre la phrase d'avant et celle d'après avec `--voisines`. Les sons s'enchaînent sans la pause du film. Ne change rien.
- **`garder`** : la seule commande qui change le film. Elle pose le son choisi et sa description dans le rapport de voix. Les fichiers remplacés vont dans `local/voix-remplacees/`. On peut passer d'une prise à l'autre et revenir à l'original tant que l'essai n'est pas clos.
- **`clore`** : range l'essai dans `local/prises-closes/`, sans changer le film ni rien effacer. C'est aussi la façon d'abandonner. Refusé si le clip et le rapport de voix ne s'accordent pas, sauf quand le clip est un son étranger à un essai lisible, comme une prise humaine. Un seul essai à la fois par phrase : le clore avant d'en demander un autre. Pour le rouvrir, remettre son dossier dans `local/prises/`.
- **Sortie** : 0 commande faite, 1 refus, fichier illisible ou interruption, 2 commande mal écrite.

Une prise a le même texte, la même prononciation, la même voix et les mêmes réglages que l'original. Seule change la graine, le nombre qui fixe le tirage au sort du moteur ; elle est tirée au hasard, et jamais deux fois dans un même essai. Une prise qui a exactement les échantillons de l'original ou d'une autre prise est signalée, même si les deux fichiers diffèrent, par un commentaire par exemple. La liste le dit quand elles le sont toutes.

« Original » désigne le son en place au moment de la demande : après une prise gardée et un essai clos, c'est cette prise.

Après `garder` :

1. Relancer `place_cues.py` et `build_from_fiche.py` : ils refont les repères, les sous-titres, la transcription écrite et la composition avec la nouvelle durée.
2. Lancer `check_manifest.py`. La capture filmée ne bouge pas : un geste ou un résultat sorti de son sous-titre donne `FAIL` au contrôle `gestures`. À l'auteur de choisir une autre prise ou de refaire la capture ; aucun outil ne tranche.
3. Lancer `controler_narration.py`, pour les mots entendus.
4. Si la fiche porte `voice_settings`, y écrire la graine de la prise gardée. Tant que ce n'est pas fait, la recette rend `FAIL` si la fiche porte une autre graine, `seed attendu 0, lu 251804` par exemple, et `UNVERIFIED` si elle n'en porte aucune. Aucun outil n'écrit ce champ : c'est l'accord de l'auteur.
5. Un MP4 déjà monté garde l'ancien son : le refaire, puis relancer la recette. D'ici là, `reecouter.py` reprend les décisions prises sur l'ancien son.

Refusé, sans rien changer au film :

- **Le film** : rendu, relu, approuvé ou retiré d'après la fiche ; fiche qui cite un document d'accord sans donner de statut.
- **La phrase** : texte ou prononciation changés ; cible inconnue, qui désigne deux clips, ou donnée deux fois.
- **La voix** : autre voix ou autre réglage que ceux du rapport ou de la fiche, prise humaine annoncée par la fiche comprise. Le refus vaut aussi quand le clip manque.
- **Le clip en place** : ce n'est pas le son que décrit le rapport, ou aucun son intact de l'essai. Une prise humaine posée à la main est dans ce cas. Pour reprendre l'essai, sortir ce fichier du film, puis relancer `garder`.
- **Les liens** : un clip du film, même d'une autre phrase, qui est un lien, ou deux phrases qui ont le même fichier.
- **Le son choisi** : numéro absent de l'essai, fichier modifié depuis la demande, sans piste audio lisible ou dont la piste ne donne aucun échantillon, ou dont la durée s'écarte de plus de 20 ms de celle qui est annoncée.
- **Les descriptions** : fiche, rapport ou essai illisible, avec une clé écrite deux fois ou qui se contredit ; essai dont les sons désignent un autre clip ; texte ou prononciation nuls ; graine hors de 1 à 999 999 ou répétée dans l'essai ; mesure impossible, comme une durée négative.

Ces contrôles d'un son et de sa description sont faits avant de déposer l'essai, puis à chaque ouverture. Une prise abîmée n'empêche pas de garder les autres sons ni de revenir à l'original, sauf si c'est elle qui est dans le film : la sortir d'abord.

Une panne du moteur ou un Ctrl-C pendant que la voix parle ne dépose aucune prise. Pendant `garder`, une erreur ou un Ctrl-C remet l'ancien état, ou laisse le nouveau s'il est déjà entier.

Trois cas peuvent laisser le nouveau clip avec l'ancien rapport : un arrêt brutal (`kill -9`), un second Ctrl-C pendant la remise en place, et une panne de disque qui dure, car elle empêche aussi de remettre l'ancien clip. La liste dit alors « Aucun son sûr dans le film » et `clore` refuse, même si l'essai est devenu illisible.

- Relancer `garder`, avec la prise ou avec `original`, remet d'accord le clip et le rapport.
- Si `garder` refuse, parce que l'essai est illisible ou la fiche changée : recopier sur le clip le son que décrit le rapport, pris dans `local/voix-remplacees/` ou dans le dossier de l'essai, puis `clore`.

Un arrêt brutal peut aussi laisser un dossier `local/.prises-…`, sans effet, à supprimer à la main.

Ce que cet outil ne sait pas, ou laisse passer :

- **Une vraie différence à l'oreille.** Deux empreintes différentes ne disent pas deux interprétations différentes. Aucun vrai moteur n'a été essayé : la diversité des prises reste `UNVERIFIED`. Protocole d'écoute : `research/prises-multiples-135-2027-01-01.md`.
- **Ce qui a été entendu.** Code 0 d'`ecouter` veut dire que le lecteur de macOS a fini, pas que le son est sorti.
- **Un essai récrit à la main avec des valeurs plausibles.** `"seed": 42` sur une prise d'`essai.json` est cru : rien, dans un son, ne dit sa graine. De même, une prononciation plausible récrite sur tous les sons s'écoute ; le choix, lui, la refuse.
- **Une prise humaine décrite comme une synthèse.** Si son empreinte a été recopiée dans le rapport, sans `voice_settings` qui l'annonce dans la fiche, des prises sont acceptées. Elle reste l'original de l'essai et revient avec `garder CIBLE original`.
- **Un film rendu que la fiche ne dit pas rendu.** `film.mp4` présent, mais `output_sha256` absent : c'est un brouillon, comme pour `--corriger`.
- **`--corriger` après une prise gardée.** La phrase gardée ne bouge pas si une autre est corrigée. Corrigée à son tour, elle est redite avec la graine du film, et l'essai ouvert ne sert plus : le clore.
- **Une graine déjà employée dans un essai clos.** Le tirage ne relit pas `local/prises-closes/` : une graine de 1 à 999 999 peut ressortir, et redonner la même prise. Si cette graine est celle de la prise devenue l'original, la nouvelle demande est refusée en entier, après le calcul des voix : `essai.json de voice2.wav se contredit`. Rien n'est déposé ni changé ; il suffit de redemander.
- **Un mot écrit deux fois dans `prononciation.json`.** `{"SIRET": "a", "SIRET": "b"}` est accepté et la dernière prononciation l'emporte, comme pour `--corriger`.
- **Un fichier qui entre dans le film pendant une commande.** Pendant que la voix parle, l'essai est déposé quand même ; aucun choix ne touche ensuite au nouveau fichier. Pendant que `garder` écrit : non protégé, il peut être écrasé sans copie.
- **Un fichier plus long que son audio.** Une vidéo d'une seconde qui ne contient qu'un dixième de seconde de son passe pour une prise d'une seconde, et même avec un seul échantillon : la durée lue est celle du fichier.
- **Un accord cité avec un statut de brouillon.** `"approval": {"ref": "accord.md", "status": "DRAFT"}` est un brouillon : les prises sont acceptées.
- **Deux `--nombre` dans une commande.** `--nombre 1 --nombre 3` demande trois prises : le dernier l'emporte.
- **La dernière phrase retirée de la fiche.** Sans aucune phrase, la liste répond `Refus : aucune_phrase` et n'annonce pas l'essai orphelin, qui reste dans `local/prises/`.
- **Deux commandes en même temps** sur le même film : non protégé.
- **Une coupure de courant** : non essayée. Seul l'arrêt du processus l'a été.

Ce qu'il refuse alors que le film est peut-être sain :

- **Cible écrite autrement** : `VOICE2.WAV` ou `scene-2` suivi d'une espace ne sont pas reconnus.
- **Clip avec ses propres réglages** dans le rapport, dans un film à plusieurs voix : une entrée avec `"voice": "am_adam"`.
- **Une entrée illisible ailleurs dans le rapport** : `{"audio_ref": 3}` pour `voice1.wav` arrête aussi les prises de `voice2.wav`.
- **Original mal décrit** : `"duration_s": 9` pour un son d'une seconde, ou `"lufs": null`. Refusé avant que la voix parle ; refaire la voix ou corriger le rapport.
- **Réglage écrit autrement dans la fiche** : `"voice": "FF_Siwis"` pour `ff_siwis`, que la recette laisse `UNVERIFIED`, ou un réglage que le rapport de voix ne donne pas.
- **Clip rangé hors du film et cité par un lien** : même si rien d'autre ne l'utilise.
- **Phrase retirée de la fiche pendant un essai** : sa cible devient inconnue, donc `clore` refuse. Remettre la phrase, ou ranger à la main le dossier que la liste annonce.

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

Il n'y a pas de cache de voix. Une synthèse relancée refuse d'écraser un clip, quel que soit le réglage changé ; `--corriger` refait les seules phrases changées d'un brouillon. La recette compare ensuite le rapport de synthèse à la fiche, au lexique et aux clips : un texte, une prononciation ou un clip changés après la voix donnent `FAIL` au contrôle `synthese`, tant que le clip est dans le dossier. Dans une entrée du rapport sans `text` ou sans `sha256`, les champs présents sont comparés, jusqu'au premier écart, et les champs absents sont nommés. L'empreinte d'un clip se compare sans égard à la casse ; une valeur qui n'est pas faite de 64 chiffres hexadécimaux est nommée comme illisible et ne prouve pas que le clip a changé. Une voix ou un réglage changé ne se voit que si la fiche porte la voix validée, comme suit.

### Faire vérifier la voix validée

Écrire dans la fiche, pour chaque phrase, les réglages que l'auteur a validés. C'est le champ facultatif `voice_settings` de `narration`. Le poser avant le rendu, et avant de copier le dossier pour `comparer_rendus.py`, qui signale toute narration modifiée dans la fiche.

```json
"voice_settings": {"voice": "ff_siwis", "lang": "f", "speed": 1.2, "seed": 20261123}
```

Les clés et les valeurs sont celles que la synthèse écrit dans `narration-synthesis.json` :

- **Kokoro** : `voice`, `lang`, `speed`, `seed`. Son rapport ne nomme ni le moteur ni le modèle.
- **Libra-TTS** : `engine`, `code_commit`, `model`, `model_revision`, `voice`, `lang`, `seed`, `target_lufs`.
- **Qwen3-TTS** : `engine`, `model`, `model_revision`, `voice`, `voice_sha256` (empreinte de l'enregistrement), `lang`, `seed`, `target_lufs`, `final_silence_s`.

Aucun outil n'écrit ce champ. Recopier le rapport sans le relire reviendrait à le comparer à lui-même. La recette rend alors `reglages_voix` :

- **`FAIL`** : le clip est bien celui du rapport et, pour un même réglage, la fiche et le rapport donnent deux mots ou deux nombres différents. Le détail donne la scène, le réglage, la valeur attendue et la valeur lue ; si deux scènes portent le même identifiant, il donne aussi le clip. Une entrée mal formée ou en trop ailleurs dans le rapport ne cache pas cet écart. Elle ne cache pas non plus un texte, une prononciation ou un clip changés, que signale le contrôle `synthese`.
- **`UNVERIFIED`**, avec la scène ou l'entrée du rapport concernée :
  - phrase sans `voice_settings` (tous les films d'avant janvier 2027) ;
  - rapport absent ou illisible, liste des clips illisible, entrée mal formée (nommée par son rang) ;
  - entrée en trop, nommée par son rang : son nom n'est pas, caractère pour caractère, un `audio_ref` de la fiche. C'est le cas d'une copie, d'un lien, d'un nom vide ou invalide, d'une phrase retirée de la fiche, ou du même clip écrit autrement (`./voice2.wav`, autre casse, autre apostrophe, accents décomposés). Aucun nom n'est rapproché d'un autre ;
  - clip absent du rapport sous ce nom exact, ou décrit plusieurs fois ;
  - clip absent du dossier, illisible, ou dont l'empreinte n'est pas celle de son entrée ; empreinte absente de l'entrée, ou qui n'est pas faite de 64 chiffres hexadécimaux ; clip dont le nom finit par `/` ou `/.`, qui ne désigne pas un fichier. Ses réglages ne sont alors pas comparés ;
  - deux phrases dont les clips ont la même empreinte, avec deux jeux de réglages ;
  - réglage présent d'un seul côté, ou réglage de la liste ci-dessus absent des deux ;
  - réglage hors de la liste ci-dessus, même écrit à l'identique des deux côtés : un débit pour Libra-TTS ou Qwen3-TTS, par exemple. Un moteur absent de la liste ne valide rien ;
  - valeur écrite autrement : majuscules (y compris dans `voice_sha256`), espaces en bord, accents décomposés, autre apostrophe ;
  - valeur qui ne prouve rien, même répétée dans la fiche : texte vide, sans lettre ni chiffre ou contenant, ailleurs qu'en bord, un caractère non imprimable au sens de Python (espace sans chasse, substitut isolé), nombre infini, liste, objet, vrai ou faux, texte à la place d'un nombre ou l'inverse.
- **`PASS`** : le rapport a exactement une entrée par clip cité et aucune autre ; pour chaque phrase, le clip a l'empreinte de son entrée, et tous les réglages de la liste ci-dessus pour son moteur, et aucun autre, sont égaux des deux côtés. 1 et 1.0 sont le même nombre ; il n'y a pas de tolérance.
- **`debit_voix`, `NOT_APPLICABLE`** : chaque phrase a des `voice_settings`, même réduits à la graine, et un clip conforme à son entrée ; d'après le rapport, elles viennent toutes de Libra-TTS ou de Qwen3-TTS, à qui nos synthèses ne transmettent aucun débit ; aucun débit n'est écrit pour elles, ni dans la fiche ni dans le rapport. Cette ligne ne dit rien de la voix : si elle n'est pas validée, `reglages_voix` reste `UNVERIFIED`. Un débit demandé à l'un des deux reste `UNVERIFIED`, que le rapport l'annonce ou non ; deux débits différents donnent `FAIL`.
- **Fiche refusée** : `voice_settings` vide, ou contenant autre chose que des mots et des nombres.

Le détail ne recopie que les valeurs des réglages de la liste ci-dessus : un nombre, ou un mot simple (lettres, chiffres, soulignés, puis aussi points, tirets et apostrophes après le premier caractère), de 64 caractères au plus ; `model` admet en plus une barre oblique, et « enregistrement humain » est cité. Toute autre valeur est annoncée par sa nature, et par sa longueur si c'est un texte. Un nom de réglage n'est recopié que s'il tient en 40 lettres sans accent, chiffres ou soulignés.

**Plusieurs voix** : donner à chaque phrase les réglages de son personnage. Nos synthèses ne connaissent qu'une voix par film ; un rapport à plusieurs voix écrit sur chaque clip les réglages qui lui sont propres, et ils priment sur ceux du film. **Prise humaine** : écrire `{"voice": "enregistrement humain"}`. Une synthèse annoncée à sa place par le rapport donne `FAIL` ; la prise elle-même reste `UNVERIFIED`, car aucun rapport ne la prouve, même si des réglages de synthèse l'accompagnent des deux côtés. **Changement voulu** : refaire la voix et changer `voice_settings` dans la fiche.

Ce que ce contrôle laisse passer :

- **Fiche et rapport d'un brouillon changés ensemble.** Rien ne l'empêche : seule la relecture des deux fichiers le montre. Dans une fiche `REVIEWED`, changer `voice_settings` fait échouer le contrôle de la fiche (`approval`), sauf si l'empreinte du document de validation est récrite aussi.
- **Clip remplacé dont l'empreinte est recopiée dans le rapport.** Rien dans un clip ne dit quelle voix l'a produit : la recette croit le rapport.
- **Son du MP4.** Le contrôle porte sur les clips du dossier. Un brouillon rendu avec d'anciens clips n'est pas signalé ici.
- **Ce que le rapport n'écrit jamais.** Un autre modèle Kokoro, ou un `reference.txt` corrigé pour Qwen3-TTS, ne se voit pas.
- **Valeur invraisemblable écrite des deux côtés.** Un débit 0, une voix qui n'existe pas ou une empreinte d'enregistrement tronquée, `"voice_sha256": "abc"`, donnent `PASS` : seule l'égalité est jugée.
- **Décimaux de plus de 15 chiffres significatifs.** Deux valeurs voisines peuvent se lire pareil : `1.20000000000000001` vaut `1.2`, alors que `1.20000000000001` s'en distingue.
- **Nombre trop petit pour être lu.** `"seed": 1e-500` se lit 0 et donne `PASS` si la fiche demande 0. `1e-300` donne `FAIL`.
- **Marqueur de prise humaine écrit autrement.** Il est reconnu s'il contient « humain ». « prise au micro », accompagné de réglages de synthèse des deux côtés, donne `PASS`. À l'inverse, une voix de synthèse nommée « surhumain » reste `UNVERIFIED`.
- **Mot simple mais privé.** Un prénom donné comme voix, ou le nom en un mot d'un réglage inconnu, est recopié dans le détail. Un chemin en deux parties donné comme modèle aussi : `"model": "dossier/prise.wav"`.
- **Clé écrite deux fois** dans le même objet JSON, rapport ou entrée d'un clip : la dernière valeur compte. `{"audio_ref": "voice2.wav", "voice": "am_adam", "voice": "ff_siwis"}` se lit `ff_siwis`.
- **Erreur avant la recette.** La synthèse ne lit pas `voice_settings` : elle ne refuse pas une autre voix. Seule une demande de prises le lit.
- **Timbre, débit entendu, intonation** : à écouter. Un nom de voix n'est pas un son.

Ce que ce contrôle laisse `UNVERIFIED` alors que le film est sain, ou que l'écart se voit à l'œil :

- **Phrase retirée de la fiche après la synthèse.** Son entrée reste dans le rapport et devient une entrée en trop. La retirer du rapport à la main, ou lancer `--corriger` si une autre phrase a changé : il récrit le rapport sans elle. Sans autre changement, `--corriger` répond `rien_a_corriger`.
- **Clip décrit deux fois.** Ses réglages ne sont pas comparés, même si les deux descriptions s'écartent de la fiche. Le contrôle `synthese`, lui, compare la dernière des deux et ne dit rien de l'autre.
- **Entrée sans empreinte lisible, avec une autre voix.** `"sha256"` absent, `null`, vide ou tronqué. Rien ne relie alors le clip à cette entrée : l'autre voix n'est pas nommée.

Deux messages à lire avec prudence :

- **Texte `null` dans une entrée.** `"text": null` donne `FAIL`, « texte changé depuis la voix », au contrôle `synthese` : c'est peut-être le rapport qui est abîmé.
- **Deux scènes au même identifiant et au même clip.** Elles sont nommées pareil, `scene-1 (voice1.wav)` : seule la valeur attendue les distingue ; si elle est la même, les deux messages sont identiques.

`test_reglages_voix.py` tient ces verdicts avec de faux moteurs, ces trois cas `UNVERIFIED`, et les limites sur le brouillon, l'empreinte recopiée, la clé écrite deux fois, les valeurs invraisemblables, les décimaux, le nombre trop petit, le marqueur de prise humaine, le mot privé et le chemin donné comme modèle. `test_fiche_checks.py` tient la fiche refusée et l'approbation.

## Passer la recette du film livré

```bash
python3 recette.py DOSSIER_DU_FILM --rapport RAPPORT.json --ecouter --images DOSSIER
```

La recette relit le MP4 lui-même, pas ses sources. Elle réutilise `check_manifest.py`, `content_check.py` et `controler_narration.py`, puis ajoute ce qu'ils ne voyaient pas. Le rapport porte l'empreinte du film et de la fiche ; il n'est jamais écrasé.

- **Sorties** : MP4, SRT, VTT et transcription présents et non vides, sinon `FAIL`.
- **Décodage et durée** : film lu en entier, durée et nombre d'images attendus.
- **Pistes** : une vidéo et un son, rien d'autre. Avec une piste de plus, les contrôles de la voix et de l'image donnent `FAIL` sans rien mesurer.
- **Voix** : phrase absente, phrase coupée en fin de créneau, son en dehors des créneaux. Un silence de plus de 1,5 s dans une phrase ou à sa fin est à écouter. Un mot perdu plus court ne se voit qu'avec `--ecouter`.
- **Gestes** : le film est comparé à sa propre capture, juste avant et juste après chaque résultat daté du journal, puis à la fin de son sous-titre. À ces trois instants, un gel, un décalage, un cadre qui masque le résultat ou une attente coupée au montage donnent `FAIL`. Un défaut placé entre ces instants n'est pas vu. Un plan fixe voulu est accepté, car la capture est immobile elle aussi. Un changement trop petit pour être mesuré est à regarder.
- **Métadonnées** : chemins du poste et jetons dans le MP4 et les textes donnent `FAIL` ; une adresse électronique est à confirmer, car elle peut être fictive.
- **Parole** (`--ecouter`) : les phrases sont extraites du MP4, puis entendues par le moteur local. Un écart est à écouter, jamais un `FAIL` automatique.
- **Revue humaine** : `UNVERIFIED` tant que ce fichier précis n'est pas approuvé.

Code de sortie : 0 tout passe, 1 au moins un `FAIL`, 2 des points à regarder ou à écouter. `--images` garde l'image d'avant et l'image d'après de chaque geste, pour la personne qui relit ; le dossier doit être vide. Un `PASS` n'autorise aucune diffusion.

Seuils relevés le 26 décembre 2026 sur 46 films du dépôt, tous acceptés sans `FAIL`. Limites : la recette ne lit pas le texte affiché, ne juge ni l'intonation ni la clarté du récit, et ne cherche pas de données personnelles dans les images.

## Réécouter les alertes de parole

Ajouté le 2 janvier 2027 ([#133](https://github.com/Alexmacapple/frameforge/issues/133)). À lancer après une recette passée avec `--ecouter` sur le même fichier de film :

```bash
python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json
python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json ecouter 3 --contexte 5
python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json decider 3 accepter
python3 reecouter.py DOSSIER_DU_FILM RAPPORT.json ecouter
```

Dans l'ordre : lister les alertes, jouer l'alerte 3, noter une décision (`accepter`, `corriger` ou `revoir`), reprendre la revue à la première alerte sans décision à partir de la dernière place. La sortie est une suite de lignes de texte, une par alerte. `reecouter.py` est un outil du dossier, tenu par `test_reecouter.py` avec un faux lecteur : aucun son n'est joué pendant les tests. L'essai avec VoiceOver reste à faire ; son protocole est dans `research/reecoute-alertes-133-2027-01-01.md`.

- **Dans le rapport de recette** : `alertes_parole` garde, pour chaque écart à écouter, un identifiant, la scène, les textes prévu et entendu, le niveau, l'instant dans l'extrait, l'instant dans le film et l'empreinte du film. Une liste vide veut dire que l'écoute a eu lieu sans écart à écouter ; `null`, que la parole n'a pas été mesurée. Les autres champs du rapport n'ont pas changé. Les instants affichés pendant la recette restent ceux de l'extrait.
- **Identifiant** : `phrase-3-mot-1` désigne la troisième phrase de la fiche et le premier mot de l'écart, nombres comptés en lettres. Le numéro donné aux commandes est le rang dans la liste du rapport : il peut changer d'un rapport à l'autre.
- **Repère `mesuré`** : l'instant que le moteur d'écoute donne au premier mot entendu de l'écart.
- **Repère `estimé`** : aucun mot n'est entendu à cette place. L'instant est celui du mot entendu ensuite, du dernier mot entendu si la fin manque, ou du début de la phrase si rien n'est entendu.
- **Repère `impossible`**, suivi de sa raison : l'alerte est listée, ne se joue pas et ne peut pas être acceptée.
- **Passage joué** : du repère moins le contexte au repère plus le contexte, borné au début du film et à la fin de sa piste son. Cinq secondes par défaut, une au moins ; « 2,5 » est compris. Le son vient du MP4 et garde tous ses canaux. Il est joué par `afplay`, le lecteur livré avec macOS, et le texte ne s'affiche qu'ensuite.
- **Mot répété** : chaque occurrence a son numéro, son passage et sa décision ; la liste dit « Occurrence 2 sur 6 ».
- **Décisions** : « accepter cet écart » est refusé tant que le passage n'a pas été joué jusqu'au bout. Aucune décision n'approuve le film ni ne modifie le rapport de recette ou la fiche.
- **Carnet** : décisions et place sont dans `reecoute-EMPREINTE.json`, dans le dossier du film, avec les seize premiers caractères de l'empreinte du MP4. Si un seul octet du MP4 change, le rapport est refusé ; après une nouvelle recette, la revue repart d'un autre carnet, et la liste dit combien de carnets d'un autre fichier ne sont pas repris. Sur le même film, une décision ne vaut que si l'alerte est la même en tout point, instant compris. Un carnet tronqué, qui répète une clé, dont une seule entrée est illisible ou en double, ou dont la place est abîmée, est refusé en entier et laissé tel quel : le renommer pour repartir d'un carnet neuf. Si la dernière place était sur une alerte que le nouveau rapport n'a plus, la revue repart du début et chaque commande le dit, jusqu'à ce qu'une autre place soit notée. Git n'ignore pas ce fichier.
- **Rapport qui se contredit** : le contrôle `parole` doit être unique et dire exactement ce que dit la liste d'alertes, chaque alerte doit être lisible et avoir son propre identifiant, et les alertes d'une même phrase doivent avoir la même scène et le même début dans le film, à un millième près. Sinon tout le rapport est `UNVERIFIED` et rien n'est joué ni noté : repasser la recette. Un rapport tronqué ou qui répète une clé est refusé, code 1.
- **Codes de sortie** : 0, commande faite, ce qui ne dit rien du film ; 1, refus ; 2, `UNVERIFIED` : parole non mesurée, rapport d'avant cette version ou qui se contredit, alerte sans repère ou non jouée en entier, commande interrompue. Une commande mal écrite rend aussi 2.

Ce qui reste `UNVERIFIED` alors que le film peut être bon :

- Un film à plusieurs pistes son, qui ne commence pas à zéro à une image près, ou qui n'est ni un MP4 ni un MOV : ses alertes n'ont pas de repère. De même pour une phrase que la fiche place à un million de secondes ou plus.
- Un seul extrait illisible, un seul écart dont le moteur ne donne pas l'instant en nombre, une réponse du moteur mal formée, un résultat d'écoute qui ne suit pas les phrases de la fiche, ou un nom de scène que UTF-8 ne sait pas écrire : la parole de tout le film n'est pas mesurée, et le rapport ne garde aucune alerte.

Ce que l'outil laisse passer :

- L'instant vient du moteur d'écoute : sa justesse n'est pas contrôlée. Les trous de la piste son sont comblés à leur place ; il peut rester un décalage d'un millième de seconde.
- Une phrase que la fiche place après la fin du son, ou du film, garde un repère `estimé` au début prévu ; l'écoute est alors refusée, `UNVERIFIED`.
- Un écart plus long que le contexte n'est pas joué en entier : augmenter `--contexte`. Si le son du film s'arrête juste après le repère, le passage joué s'arrête là aussi ; ses bornes sont affichées.
- Quand les écarts des deux modèles se touchent, `controler_narration.py` ne garde que celui du premier, même sur un autre mot et même sur un nombre. Prévu « Marie prend trois pommes », entendu « Sylvie prend trois pommes » par l'un et « Marie vend sept pommes » par l'autre : une seule alerte, sur « Marie ». Le nombre changé n'est pas listé.
- Si un des deux modèles n'entend rien et que l'autre redit la phrase prévue, la parole passe : un écart vu par un seul modèle n'est pas listé, sauf sur un nombre.
- La recette vérifie que le résultat du contrôleur suit les phrases de la fiche, pas le reste. Falsifié dans le programme (écarts vidés, même sans aucun modèle nommé, ou niveau inconnu), il donne `PASS`.
- Les alertes sont celles du rapport. Une fiche corrigée depuis, sur le même MP4, ne les change pas et l'outil ne le dit pas : repasser la recette.
- « Joué jusqu'au bout » veut dire que `afplay` a fini sans erreur : un son coupé ou un casque débranché ne se voit pas.
- Un rapport ou un carnet récrit à la main, sans contradiction et avec la bonne empreinte, est cru : dans une phrase qui n'a qu'une alerte, l'instant du film changé de 6 s à 1,5 s fait jouer le passage à 1,5 s. La réécoute ne lit que le contrôle `parole` : un rapport récrit avec `decodage` à `FAIL`, `parole` à `PASS` et une liste vide donne « Aucune alerte ». Un carnet effacé emporte ses décisions. Un carnet recopié sous un autre nom, comme `reecoute-copie.json`, n'est ni lu ni annoncé.
- Dans un rapport récrit avec plus de trois décimales, deux débuts d'une même phrase écartés de moins de 2 ms, comme 11,99951 s et 12,00149 s, sont acceptés. `controler_narration.py` lancé seul avec `--ecoutes` relit son cache sans vérifier le type de `words` : `{}` pour un modèle donne `PASS` si l'autre est conforme. La recette n'emploie pas ce cache. Une clé répétée n'importe où dans `provenance-manifest.json`, même dans une partie inutilisée, fait refuser la réécoute.
- Un film remplacé pendant une commande, puis remis à l'identique avant sa fin, ne se voit pas. Deux commandes lancées au même instant sur un film : la dernière écriture l'emporte.
- Une sortie réglée pour ne pas écrire les accents (`PYTHONIOENCODING=ascii`) fait dire « Refus » à une commande déjà faite : la liste, lue autrement, montre ce qui est noté.

## Comparer deux rendus

```bash
python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport RAPPORT.json
python3 comparer_rendus.py DOSSIER_AVANT DOSSIER_APRES --rapport RAPPORT.json --changee SCENE
```

Copier le dossier du film avant de le modifier : c'est la version « avant ». Deux MP4 n'ont pas à être identiques. Durée, nombre d'images, image, son et repères sont comparés pour chaque scène. L'image ou le son d'une scène annoncée par `--changee` doit différer ; une fiche modifiée ne suffit pas. Toutes les autres scènes et leurs textes doivent rester les mêmes. Un détail plus petit qu'un centième de la largeur peut passer. Code de sortie : 0 (`PASS`) si les rendus se valent, 1 (`FAIL`) s'il y a un défaut établi, 2 (`UNVERIFIED`) si rien n'est établi mais qu'une preuve manque.

**Pistes du MP4** (issue 131). Les deux films doivent porter les mêmes pistes : même nombre, même nature, même langue, même rôle tel que ffprobe le lit, et un début à 0,08 s près. Ce début est compté depuis l'origine commune du fichier, que FFmpeg retire à l'ouverture. Une audiodescription perdue, ajoutée ou privée de son rôle donne `FAIL`, avec le nom de la piste. Chaque piste son est ensuite comparée à part, au seuil de -34 dBFS et à ses vrais instants, même quand le film n'en a qu'une. Seul son du film, avec ou sans sous-titres, elle peut être décalée de 0,08 s au plus ; à plusieurs, aucun décalage n'est admis. Pour un son stéréo, l'outil compare la somme des deux canaux, puis leur différence : deux canaux opposés s'annulent dans la somme seule.

Sans défaut établi, le résultat est `UNVERIFIED`, avec sa raison dans `reserves`, dans les cas suivants :

- une piste ne se lit pas sans faute, dans un film ou dans les deux, même si ses paquets sont identiques ;
- une piste son a plus de deux canaux, ou son nombre de canaux a changé ;
- une piste son ne dépasse pas -27,9 dBFS : l'outil pourrait ne pas voir qu'elle a baissé de moitié ;
- des sous-titres, des données ou une seconde vidéo ont changé : rien ne les mesure ici ;
- le film « avant » n'est pas à 30 images par seconde, ou ses images sont irrégulières : l'image n'est alors pas jugée, même si les deux films sont identiques. Seul le film « avant » est contrôlé ainsi : s'il est à 30 et que le film « après » est à 30000/1001 ou irrégulier, une image différente donne `FAIL` ;
- le titre d'un chapitre a changé ;
- un autre réglage d'une piste a changé, comme son titre, sa rotation, ses proportions ou ses couleurs : un titre peut être seul à dire qu'elle est une audiodescription ;
- dans une scène annoncée par `--changee`, une des pistes son d'un film qui en a plusieurs a changé, le son unique est devenu muet pendant toute la scène, ou une piste n'a pas pu être mesurée.

Le résultat est aussi `UNVERIFIED` si FFmpeg ou ffprobe manque ou ne répond pas à temps ; aucun rapport n'est alors écrit. Une fiche sans aucune scène est refusée.

Plus de deux canaux, une piste trop faible, des sous-titres, des données ou une seconde vidéo sont acceptés si leurs paquets et leurs réglages sont identiques dans les deux films et se lisent sans faute. Une copie par FFmpeg peut perdre un titre ou réécrire l'en-tête des sous-titres : le résultat est alors `UNVERIFIED` même si le film est sain. Un réencodage qui change un réglage absent de la liste `REENCODAGE`, comme le format des pixels ou les réglages propres à l'AC-3, le donne aussi. Des sous-titres en images, que FFmpeg ne convertit pas en texte, le donnent toujours.

Un film sain peut même donner `FAIL` : un film au son AAC, ou avec des sous-titres inclus, copié par FFmpeg avec toutes ses pistes décalées ensemble (`-avoid_negative_ts make_zero`, `-itsoffset`). L'image est alors dite différente dès la première scène, et le son AAC aussi. Un son AAC retardé seul par une copie donne aussi `FAIL`, même de 50 ms : la tolérance de 0,08 s ne lui sert pas, car la copie garde son amorce. Refaire la copie avec `-map 0 -c copy`, sans décalage.

Limites, ces défauts gardent un `PASS` :

- dans une piste son, ce qui reste sous le seuil : une petite baisse de volume, une coupure d'une milliseconde, un passage plus faible que -34 dBFS ; et un trou de 9 ms dans les instants ;
- un écart présent dans un seul des deux canaux, jusqu'à -28 dBFS : il compte pour moitié ;
- ce qui dépasse 24 kHz : les sons sont comparés à 48 000 échantillons par seconde ;
- dans un film à un seul son, un début décalé de 0,08 s au plus ;
- dans un film à un seul son, une scène annoncée par `--changee` dont la voix est remplacée par une autre, ou supprimée s'il reste un son au-dessus du seuil, comme la fin de la phrase d'avant quand elle y déborde dans les deux films ou seulement dans le nouveau ;
- la langue de la piste vidéo, l'ordre entre des pistes de natures différentes, un changement de codec, les étiquettes du fichier entier, et des proportions changées dans le seul flux H.264 ;
- les réglages du MP4 que ffprobe ne montre pas : volume, groupe alternatif et certains indicateurs d'une piste, dans sa boîte `tkhd` ;
- une audiodescription absente ou fausse dans les deux films : l'outil compare deux versions, il ne dit pas si une audiodescription est nécessaire, juste ou bien lue.

La lecture des paquets, faite par `film_guard.py`, n'a pas de délai : si FFmpeg se bloque à cette étape, la commande ne rend pas la main.

**Présentation des sous-titres** (issue 132). Sont comparés les fichiers de sous-titres cités par la fiche. Sans `--changee`, chacun doit garder le même texte, caractère pour caractère, fins de ligne à part. Avec `--changee`, les sous-titres de la scène annoncée sont mis à part et le reste est comparé tel qu'il est écrit. L'outil n'interprète ni les styles ni les régions et ne cherche pas quels sous-titres ils touchent : d'où deux gravités.

L'outil ne lit que deux formats : WebVTT, si le fichier commence par `WEBVTT` seul ou suivi d'une espace, d'une tabulation ou d'une fin de ligne, et SRT, si son nom finit par `.srt`. Si l'un des deux films porte un autre fichier, comme un ASS, un TTML ou un `.vtt` sans cet en-tête, ou si le format n'est pas le même dans les deux, rien n'est mis à part : le fichier est comparé en entier, et tout changement donne `UNVERIFIED`, même dans la scène annoncée.

Avec `--changee`, donnent `FAIL` :

- un sous-titre d'une autre scène écrit autrement, perdu, ajouté ou changé de rang : texte, balises, temps, réglages comme `line`, identifiant, espaces compris, numéro ajouté ou retiré dans un SRT ;
- un bloc `STYLE` de moins qu'avant, ou un bloc `REGION` de moins.

Sans défaut établi, donnent `UNVERIFIED`, avec leur raison dans `reserves` :

- un bloc `STYLE` ou `REGION` changé, ajouté ou déplacé, même si les deux écritures se valent ou si seule la scène annoncée est touchée ;
- tout autre contenu changé : en-tête `WEBVTT`, bloc inconnu, sous-titre au minutage illisible, sous-titre de SRT au minutage sans les heures, sous-titres collés sans ligne vide ;
- un créneau de sous-titre qui, dans l'une des deux fiches, sort de sa scène. Une scène va du début de sa phrase au début de la suivante.

Ne comptent pas : les fins de ligne, la marque d'ordre des octets, les lignes vides en plus entre deux blocs ou à la fin et, dans un fichier WebVTT, les notes, c'est-à-dire les blocs `NOTE` sans flèche `-->`. Dans un SRT, la valeur d'un numéro ne compte pas non plus : c'est la ligne faite seulement de chiffres, juste avant le minutage. Un SRT peut donc être renuméroté.

Un sous-titre appartient à la scène annoncée s'il tient dans le créneau que la fiche donne au sous-titre de cette scène, à 2 ms près, sans être tout entier dans cette marge ni finir avant de commencer. Dans un WebVTT, le minutage sans les heures, celui qu'écrit FFmpeg, est lu.

Chaque message nomme le fichier et l'endroit, puis cite la première ligne qui diffère, ou le bloc entier, sans son numéro de SRT, s'il est perdu ou ajouté. Si seul l'ordre des blocs change, il dit « mêmes blocs, dans un autre ordre », sans l'endroit. Une espace insécable y est écrite `\xa0`. Un texte de plus de 80 caractères, ou qui contient `@`, `\` ou une barre oblique ailleurs que dans une balise fermante, n'est pas recopié : seul son nombre de caractères est donné.

Limites :

- gardent un `PASS` : tout changement des sous-titres de la scène annoncée, même leur disparition ; dans un SRT, le numéro du sous-titre annoncé remplacé par un mot, que FFmpeg affiche avec le sous-titre précédent, ou retiré, alors que FFmpeg perd une ligne faite de chiffres, comme « 2027 », à la fin de la réplique d'avant ; un sous-titre d'une autre scène passé, dans le fichier, de l'autre côté du sous-titre annoncé ; un fichier d'un autre format nommé `.srt`, si une ligne y ressemble au minutage annoncé ; un bloc déplacé entre deux sous-titres annoncés qui commencent au même instant ; un créneau de la fiche qui déborde de moins d'une demi-milliseconde sur la scène voisine, comme 0,5004 s pour une scène qui finit à 0,500 s ; un style écrit dans la page ; un fichier que la fiche ne cite pas ; un défaut présent dans les deux films ;
- donnent `FAIL` sur un fichier peut-être sain : des réglages dans un autre ordre ou écrits autrement, comme `20%` et `20.0%` ; un réglage par défaut ajouté ou retiré, comme `align:center` ; un minutage réécrit ; une espace en début ou en fin de ligne ; une ligne vide en tête d'un SRT ; deux blocs `STYLE` réunis en un seul ; un SRT renuméroté dont les numéros sont suivis d'une espace ; un sous-titre à cheval sur deux scènes, même annoncées toutes les deux ;
- donnent `UNVERIFIED` sur un fichier sain, si le sous-titre annoncé change : des sous-titres séparés par des lignes faites d'espaces ; un sous-titre annoncé dont le texte contient `-->` ou, dans un WebVTT, dont l'identifiant commence par `WEBVTT` ; une ligne vide en tête d'un fichier qui commence par ce sous-titre ; un bloc placé après lui, s'il change d'heure ou disparaît ; un SRT renuméroté, si le texte d'un autre sous-titre contient `-->` ;
- un fichier de sous-titres absent, ou que UTF-8 ne sait pas lire, fait refuser le film sans rapport détaillé : un écart de son n'est alors pas nommé. Corriger le fichier, puis relancer ;
- l'outil compare des fichiers. Il ne dit ni ce qu'un lecteur vidéo affiche, ni si les sous-titres sont lisibles.

`check_manifest.py` refuse toujours un sous-titre positionné (`repères différents de la fiche`) et `build_from_fiche.py` réécrit les sous-titres sans leur style : refaire la présentation après lui.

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
