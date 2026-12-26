# AREC et claude-watch-video pour relire des rushes : étude (ticket 107)

26 décembre 2026, Mac Studio, FrameForge à `90dce06f56fb51c5b100847c224c3dfd8112a21b`.

## Verdict : EXTRACT_ONLY

FrameForge ne doit adopter ni le format AREC, ni l'outil Clipy. Ils ajouteraient une seconde transcription et un second format, sans imposer ni contrôler que le relevé décrit bien le fichier vidéo examiné.

Une discipline est à reprendre dans le rapport de recette des rushes : **chaque relevé nomme le fichier par son empreinte, dit d'où vient chaque constat, et liste ce qui n'a pas été observé**. FrameForge en possède les morceaux, mais pas réunis dans un même relevé.

Tout essai comparatif reste soumis à l'arbitrage d'Alex.

## Portée

- Lecture de la spécification, du validateur, de l'outil et de son kit d'installation. Rien n'a été installé ni exécuté.
- Aucune vidéo n'a été envoyée ni analysée.
- Les chemins de FrameForge sont donnés depuis `experiments/2026-11-23-macbook-pro/`, sauf mention contraire.

## Références figées

- **claude-watch-video**, `clipy-recorder/claude-watch-video`
  - Commit lu : `663dd3e3cfed619a1a53698ca1e6ee26a7144a39`, 25 décembre 2026. Aucune étiquette. Licence Apache-2.0.
  - Ce dépôt est surtout un kit d'installation. Le module qui regarde les vidéos est dans le dépôt suivant.
- **Clipy**, `clipy-recorder/clipy`
  - Commit lu : `81eeb7fd72671d783eabb919c14d0cd96c662980`, 25 décembre 2026.
  - Dernière étiquette relevée, `v1.1.121` : `c64c79ca5898a5c0dab8e509d2431079c420a5c5`. Licence Apache-2.0.
- **Outil en ligne de commande**, `clipy-recorder/clipy-cli`
  - Paquet npm `@clipy/cli` 0.26.0, commit déclaré `04174dede132db2195965add5c4dd8118c7c83bf`. C'est aussi le dernier commit du dépôt, intitulé « Release 0.26.0 ».
  - Licence : MIT selon GitHub ; « MIT AND Apache-2.0 » selon npm. Code non examiné.
- **AREC**, `arecformat/arec`
  - Commit lu : `f0683449d986d696cab67a60b5487cd637261e9d`, 23 décembre 2026. Format 1.4.
  - Licence : [CC0 1.0 pour la spécification, le schéma et les exemples ; MIT pour le validateur et les outils](https://github.com/arecformat/arec/blob/f0683449d986d696cab67a60b5487cd637261e9d/LICENSE.md#L6-L16). GitHub affiche « NOASSERTION » : c'est le fichier du dépôt qui fait foi.

`clipy-cli` date du 5 juillet 2026 ; les trois autres dépôts, du 30 octobre au 6 décembre 2026. Leur maintien dans la durée est inconnu.

## Ce que fait l'amont

- **AREC** est un document Markdown avec des blocs JSON. Il réunit identité de la vidéo, transcription, moments clés, images déjà extraites et trous de capture.
- **Clipy** produit ce document depuis un fichier local ou une adresse web. Il choisit des moments, extrait des images et peut transcrire la voix.
- **claude-watch-video** installe l'outil pour un agent. Par défaut, il prend [la dernière version publiée](https://github.com/clipy-recorder/claude-watch-video/blob/663dd3e3cfed619a1a53698ca1e6ee26a7144a39/install.sh#L19), non figée.

### Schéma utile

- Les moments portent un instant, une image, une [source et un niveau de confiance](https://github.com/arecformat/arec/blob/f0683449d986d696cab67a60b5487cd637261e9d/SPEC.md#L103).
- Une absence qui pourrait passer pour une preuve [doit être écrite](https://github.com/arecformat/arec/blob/f0683449d986d696cab67a60b5487cd637261e9d/SPEC.md#L88). Le [validateur le contrôle](https://github.com/arecformat/arec/blob/f0683449d986d696cab67a60b5487cd637261e9d/validator/validate.mjs#L692-L695).
- Dans l'exemple de Clipy, l'[instant du moment et celui de l'image](https://github.com/clipy-recorder/clipy/blob/81eeb7fd72671d783eabb919c14d0cd96c662980/docs/examples/sample/recording.arec#L56-L57) sont deux champs distincts.

### Ce que le format ne garantit pas

- **Le lien avec la vidéo exacte.** Les empreintes figurent dans [`manifest.json`, pour les vidéos importées](https://github.com/arecformat/arec/blob/f0683449d986d696cab67a60b5487cd637261e9d/SPEC.md#L118). Je n'ai trouvé aucun contrôle d'empreinte dans le schéma ni dans le validateur. Une extension facultative, Signature, peut signer le document et les empreintes des fichiers référencés. Elle n'est ni obligatoire, ni contrôlée par le validateur.
- **La vérité du contenu.** Le validateur juge la forme. Une phrase fausse peut y être conforme.
- **La vue du film entier.** Quelques images choisies ne disent rien des images situées entre elles.

## Local, distant et sécurité

- Pour un fichier local importé avec `--local`, la vidéo, le son et les images [restent sur la machine](https://github.com/clipy-recorder/clipy/blob/81eeb7fd72671d783eabb919c14d0cd96c662980/plugins/watch/skills/watch/SKILL.md#L141-L144). C'est **annoncé**, non mesuré. La même consigne précise que, si un fournisseur est réglé, la transcription ou le son lui est envoyé.
- L'option `--sync` [enregistre dans la bibliothèque Clipy](https://github.com/clipy-recorder/clipy/blob/81eeb7fd72671d783eabb919c14d0cd96c662980/plugins/watch/skills/watch/SKILL.md#L57-L58) et demande un compte.
- Le français exige un [modèle multilingue d'environ 161 Mo](https://github.com/clipy-recorder/clipy/blob/81eeb7fd72671d783eabb919c14d0cd96c662980/plugins/watch/skills/watch/SKILL.md#L130-L131). L'installation par défaut télécharge un modèle anglais.
- Dépendances : Node.js, un moteur de parole, FFmpeg pour les fichiers et `yt-dlp` pour YouTube. FrameForge devrait les figer et les surveiller.
- Un relevé peut contenir du texte hostile lu dans la vidéo. Il doit être traité comme une donnée, jamais comme une consigne.
- Un relevé partagé peut aussi exposer noms, paroles et images. Les règles de confidentialité du ticket 9 s'y appliquent.

## Recouvrements avec FrameForge

- **Identité des médias** : la fiche fige les médias par empreinte (`film-chain/check_manifest.py:342-398`). Le corpus de rushes garde source, durée, flux et SHA-256 (`ff11-real-rush-corpus/provenance.json`). **Contrôlé par la chaîne**, alors que le validateur AREC ne contrôle aucune empreinte.
- **Transcription locale en français** : deux modèles écoutent la voix et comparent le résultat au texte prévu (`film-chain/controler_narration.py:238-276`). **Déjà couvert ; un second moteur serait inutile.**
- **Trous de parole** : une phrase prévue dont le créneau est silencieux est refusée (`film-chain/content_check.py:118-126`). Les mots manquants sont signalés avec leur instant. **Couvert quand le texte prévu existe.**
- **Gestes et résultats** : le journal date les événements, et la fiche compare attendu et observé (`film-chain/check_manifest.py:540-603`). **Plus fort qu'une image choisie après coup.**
- **Images de revue** : la planche prend douze images à intervalles égaux et écrit leurs instants (`film-chain/contact_sheet.py:46-48`). **Couvert en partie** : une planche ne vise pas les événements.
- **État inconnu** : la fiche conserve les contrôles ouverts et rend `UNVERIFIED` (`film-chain/check_manifest.py:746-747`). **Couvert pour un film produit par la chaîne.**
- **Nature des textes** : le corpus distingue descriptions visuelles, transcription automatique et sous-titres relus (`ff11-real-rush-corpus/REPORT.md`). **Couvert en prose, dans un seul rapport.**

## Lacunes réelles

- **Rapport de narration sans empreinte du son.** `film-chain/controler_narration.py:247` écrit le nom du clip, pas son SHA-256. L'empreinte existe dans `narration-synthesis.json`, que le contrôle lit sans la comparer, et dans le cache (`film-chain/controler_narration.py:169-175`). Si un clip est remplacé sous le même nom, le rapport seul ne dit pas lequel a été écouté.
- **Pas de relevé commun pour un rush venu d'ailleurs.** Sans journal ni texte prévu, provenance, transcription, images et remarques restent dans des fichiers séparés.
- **Trous non listés dans ce cas.** Rien n'oblige à écrire : « images entre 8 et 12 secondes non examinées » ou « son non écouté par une personne ».

Ces lacunes concernent surtout les rushes fournis. Or le ticket 48, qui attend deux vidéos autorisées, reste ouvert.

## À extraire

Une forme de relevé dans le rapport de recette existant, sans nouveau format :

1. **En tête** : nom, SHA-256, durée et droits du média examiné. Si l'empreinte ne correspond plus, le relevé est périmé.
2. **Pour chaque constat** : l'instant ou la plage, et sa nature parmi quatre.
   - Transcription automatique.
   - Description générée.
   - Observation d'une image, avec l'instant réel de cette image.
   - Constat d'une personne.
3. **Section obligatoire « Non observé »** : plages, sons ou droits non vérifiés. Une observation attendue mais absente vaut `UNVERIFIED`, jamais « rien à signaler ».

Une transcription restitue les paroles. Elle ne remplace pas une audiodescription, qui restitue l'information visuelle utile.

Un premier geste suffit, si Alex l'accepte : calculer l'empreinte de chaque clip écouté, la comparer à celle de `narration-synthesis.json` quand elle existe, puis l'écrire au rapport. Le reste peut attendre un vrai rush.

## Cas discriminant proposé

À lancer seulement après arbitrage.

**Média** : vidéo synthétique de 30 secondes, voix française locale, données fictives.

- À 5 secondes, un carré rouge marqué « A » apparaît pendant 2 secondes.
- À 14 secondes, un disque bleu marqué « B » apparaît pendant 0,4 seconde.
- De 18 à 22 secondes, silence.
- À 24 secondes, transition vers un autre plan.
- Une phrase du texte prévu manque dans le son.

**Deux méthodes, même fichier et même empreinte**

- A : chaîne actuelle, soit provenance, contrôle de narration et planche.
- B : les mêmes données, présentées selon le relevé ci-dessus. Aucun nouvel outil de transcription.

**Pièges**

- Une image étiquetée « 14 secondes » mais prise à 15 secondes.
- Un fichier remplacé sous le même nom.
- Une planche qui manque l'apparition de « B ».

**Oracle indépendant**

- La liste des événements est écrite avant le rendu et gardée hors des deux méthodes.
- Une personne contrôle cette liste sur le MP4, image par image, sans voir les relevés.
- Une seconde personne reçoit seulement un relevé. Elle répond : que se passe-t-il à 14 secondes, quelle phrase manque, qu'est-ce qui n'a pas été vérifié ?

**Critères**

- Le fichier remplacé et l'image mal datée sont détectés.
- « B », s'il n'a pas été vu, figure dans « Non observé ». Il n'est pas déclaré absent du film.
- La phrase manquante est signalée sans être inventée.
- Si B ne fait pas mieux que A, conclure `NO_CHANGE`.

Tester Clipy ne deviendrait utile que si la méthode B échoue à trouver les bons instants.

## Tutoriels musicaux

Le besoin est voisin : relier un geste, un son et un instant. Mais une transcription de paroles ne relève ni les notes, ni les doigtés. Rien ne prouve ici qu'AREC aide. Cette remarque est à transmettre au projet concerné ; elle ne justifie aucun ajout dans FrameForge.

## Limites et points UNVERIFIED

- **UNVERIFIED : absence d'envoi en mode local.** Lue dans la documentation. Aucun trafic réseau n'a été mesuré.
- **UNVERIFIED : qualité du modèle multilingue en français.** Aucun essai.
- **UNVERIFIED : code de `@clipy/cli` 0.26.0.** Le commit déclaré existe et sa licence est relevée. Son contenu et sa correspondance avec le paquet npm n'ont pas été contrôlés.
- **UNVERIFIED : gains publiés par AREC.** Le dépôt annonce de meilleures réponses et 58 % de jetons en moins. Ces chiffres sont **annoncés**, non reproduits.
- **UNVERIFIED : intérêt du relevé pour Alex.** Aucun rush réel n'a été comparé.
- Contre-revue indépendante faite le 26 décembre 2026 par un second agent, en lecture seule : verdict confirmé, corrections demandées reportées dans ce document.

## Sources

- Dépôts et fichiers liés ci-dessus, lus le 26 décembre 2026 aux commits indiqués. Registre npm consulté le même jour.
- Côté FrameForge : fichiers cités, à `90dce06`, et tickets 7 à 11, 48, 61 et 101.
