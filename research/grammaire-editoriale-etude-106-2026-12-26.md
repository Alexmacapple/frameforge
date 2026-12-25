# Règles éditoriales de Cinetic v3 et d'Explainer-video : étude (ticket 106)

26 décembre 2026, Mac Studio, FrameForge à `90dce06f56fb51c5b100847c224c3dfd8112a21b`.

## Verdict : EXTRACT_ONLY

Une seule règle est à reprendre : **un texte affiché doit rester assez longtemps pour être lu**. La chaîne ne le contrôle pas. Le cas le plus net est le titre d'ouverture, affiché 1,2 seconde quelle que soit sa longueur : 59 des 80 titres versionnés demandent plus de 17 caractères par seconde. Ce manque de contrôle est prouvé ; la gêne pour le spectateur ne l'est pas. La règle reste un signalement à essayer.

Les autres règles utiles sont déjà pratiquées, ou conviennent à la publicité et non à la pédagogie. Aucun code, aucun modèle visuel et aucun moteur n'est à reprendre.

## Portée

- Lecture des deux dépôts, sans installation ni exécution.
- Mesures faites sur les fiches et sous-titres versionnés de FrameForge, sans produire de vidéo.
- La scène témoin demandée par le ticket est décrite, mais n'a pas été rendue.
- Les chemins de FrameForge sont donnés depuis `experiments/2026-11-23-macbook-pro/`, sauf mention contraire.

## Références figées

- **Cinetic**, `Leonxlnx/cinetic`
  - Branche `main` lue : `3f7836b6b7b49f09c4b9768d8930b1ca8004164b`, 19 décembre 2026.
  - Étiquette `v3.0.0` : objet annoté `91e1e205b1ef7ee0ce95d64be39bf1e4ab0fdda4`, commit `ba59853731b5c1a8053fcdc979120f62921ce040`. Depuis, seuls `README.md` et deux fichiers de financement ont changé.
  - Licence du code : MIT. Le [README](https://github.com/Leonxlnx/cinetic/blob/3f7836b6b7b49f09c4b9768d8930b1ca8004164b/README.md#L109-L111) en exclut les enregistrements sonores, qui gardent leurs propres conditions, et le film de lancement avec ses médias tiers.
- **Explainer-video**, `doorlessai/explainer-video`
  - Branche principale lue : `54f8e68ff3c52dd3625be3bac966ed9ecfcc5336`, 25 décembre 2026. Aucune étiquette de version.
  - Licence déclarée : MIT, seul fichier de licence trouvé. Le dépôt contient environ 450 images, sans provenance détaillée relevée : leurs droits sont UNVERIFIED.
  - Projet créé le 6 décembre 2026.

## Direction éditoriale et moteur : deux choses à séparer

- **Cinetic** fournit des consignes et deux moteurs : Remotion pour l'ancien skill, Python avec Skia pour Studio.
- **Explainer-video** fournit des consignes et un moteur Canvas et Three.js piloté par Playwright. Sa voix par défaut, `edge-tts`, [vient d'un service en ligne](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/core/audio/tts_align.py#L5-L6), avec un repli vers la voix de macOS.
- FrameForge a déjà HyperFrames, ses voix locales et un rendu sans réseau. Les moteurs amont n'apportent aucune garantie manquante démontrée. **À écarter.**

## La règle à extraire : temps de lecture

**Ce que dit l'amont**

- Cinetic : une ligne reste au moins « [nombre de mots ÷ 3, plus 0,5 seconde](https://github.com/Leonxlnx/cinetic/blob/3f7836b6b7b49f09c4b9768d8930b1ca8004164b/skills/cinetic/references/film-grammar.md#L363) ». Cette formule est une consigne d'auteur ; aucune étude n'est citée à cet endroit.
- Cinetic Studio : [protéger le temps de lecture](https://github.com/Leonxlnx/cinetic/blob/3f7836b6b7b49f09c4b9768d8930b1ca8004164b/skills/cinetic-studio/SKILL.md#L68).

**Préjudice** : une personne qui lit lentement, ou qui dépend des sous-titres, perd l'information.

**Garantie visée** : aucun texte utile ne disparaît sans avoir été signalé comme trop rapide.

**Ce que fait FrameForge**

- Il limite un sous-titre à deux lignes de 42 caractères (`film-chain/build_from_fiche.py:48-51`).
- Il vérifie que le sous-titre encadre la phrase (`film-chain/check_manifest.py:496-511`).
- Il ne calcule pas le débit de lecture : recherche faite dans les scripts Python de `film-chain/`.
- Un relevé à 17 caractères par seconde a été fait une fois, hors de la chaîne (`research/ecoute-tutoriels-capsules-2026-12-05.md`, à la racine).
- Le titre d'ouverture va toujours de 0,2 à 1,4 seconde (`film-chain/build_from_fiche.py:46-47`). Il n'est pas prononcé.

**Mesures du 26 décembre 2026**

- Titres : 80 fiches en ont un. Longueur médiane, 5 mots. 59 titres dépassent 17 caractères par seconde ; 69 ont plus de deux mots, donc dépassent le temps donné par la formule de Cinetic.
- Titre le plus long en nombre de mots : « La vérification : ce qu'elle voit, ce qu'elle ne voit pas », 57 caractères en 1,2 seconde.
- Sous-titres : 152 fichiers SRT, 1 171 repères. Débit médian, 14,4 caractères par seconde. 74 repères dépassent 17 et 11 dépassent 20 ; un seul fichier en porte 31 et 9. Parmi les 85 SRT cités par les fiches, 25 repères sur 680 dépassent 17, aucun ne dépasse 20. Le maximum est 24,4.
- Ces fichiers mélangent films gardés, essais et versions remplacées. Ils décrivent le dépôt, pas les seuls films diffusés.

**Critère observable proposé**

- Pour chaque sous-titre et chaque titre : caractères, espaces compris, divisés par la durée affichée.
- Au-delà de 17, signaler le texte, son instant et sa valeur. Ne pas refuser le film : ce seuil vient d'un relevé interne, pas d'une norme vérifiée ici.
- Ne jamais accélérer ni couper la voix pour corriger. Allonger l'affichage ou raccourcir le texte.

**Point d'attention** : allonger le titre déplace le premier sous-titre et change le rendu des fiches existantes. Il faut le réserver aux nouvelles fiches.

## Règles examinées et non retenues

### Tenir le résultat à l'écran

- Amont : Cinetic demande de tenir un résultat [de 0,7 à 1,5 seconde](https://github.com/Leonxlnx/cinetic/blob/3f7836b6b7b49f09c4b9768d8930b1ca8004164b/skills/cinetic/references/film-grammar.md#L423), et plus longtemps s'il faut le lire.
- FrameForge vérifie que le résultat tombe dans le sous-titre qui l'annonce (`film-chain/check_manifest.py:564-568`), pas sa durée.
- Mesure sur 85 films avec journal : 339 résultats sont suivis d'un autre événement du journal. L'écart minimal est de 0,75 seconde, la médiane de 6,0 secondes.
- Conclusion : non contrôlé, mais aucun manque observé. **NO_CHANGE.** Cette mesure ne voit que les événements notés au journal.

### Montrer chaque élément quand la voix le nomme

- Amont : Explainer-video demande de [faire apparaître les éléments dans l'ordre de la narration](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/skills/explainer-video/references/director-playbook.md#L27-L32).
- FrameForge le fait déjà : dans l'insert récapitulatif, chaque étape démarre avec sa phrase (`ff59-film-fenetres-modales-recap/build_recap.py:7-8`). Côté gestes, l'ordre et l'instant du résultat sont contrôlés.
- Conclusion : pratique existante. Le contrôle des inserts (`film-chain/check_manifest.py:513-538`) ne la vérifie pas ; un seul insert livré ne justifie pas un contrôle de plus. **NO_CHANGE.**

### Mouvement et raccords

- L'amont recommande une [caméra motivée](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/skills/explainer-video/references/director-playbook.md#L24-L25), mais aussi une activité presque constante et une accroche spectaculaire.
- Ces consignes visent à retenir l'attention. Pour un tutoriel, elles ajoutent du mouvement sans information. **À écarter.**
- Le risque d'éclairs est déjà traité dans un essai : trois éclairs par seconde au plus (`ff59-essai-motion-design/PROMPT.md:33`) et luminance mesurée sur 480 images (`ff59-essai-motion-design/RAPPORT.md:44`).

### Un film compréhensible sans le son

- Cinetic Studio veut un propos [clair en muet](https://github.com/Leonxlnx/cinetic/blob/3f7836b6b7b49f09c4b9768d8930b1ca8004164b/skills/cinetic-studio/SKILL.md#L9). C'est utile, mais insuffisant ici.
- FrameForge exige aussi l'inverse : comprendre **sans l'image**. Cette écoute par une personne qui découvre le film reste à faire (`PLAN.md:59`, à la racine).

### Chevauchement et débordement

- Explainer-video contrôle les textes hors cadre et les [recouvrements de plus de 32 %](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/core/render/readcheck.mjs#L78-L100), à huit instants. Il ne voit que les textes déclarés au moteur.
- FrameForge contrôle le débordement et le contraste, à quelques instants (`film-chain/composition_check.py:41-74`). Il ne compte pas les textes superposés.
- Ce défaut s'est produit une fois, dans un essai hors chaîne : deux libellés superposés, relevés sur la planche (`ff59-essai-motion-design/OBSERVATIONS.md:10`). À rouvrir si un film de la chaîne le reproduit.
- Dans les deux cas, trois constats restent distincts : le texte existe dans la page, il est visible, il est lisible dans le MP4. Seul l'examen du MP4 établit le dernier.

## Primitives graphiques

Aucun code à reprendre. Les dessins de l'amont, comme la [flèche de flux](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/core/runtime/primitives.js#L878), dépendent de son Canvas ou de son moteur. Un schéma HTML ou SVG suffit et reste contrôlable.

Deux formes génériques peuvent servir, seulement quand un film les demande :

- **Relation cause et effet** : deux ou trois blocs nommés, reliés par une flèche, révélés avec la phrase. Exemple : « erreur non reliée au champ », puis « elle n'est pas annoncée ».
- **Comparaison avant et après** : deux états côte à côte, avec les mots « Avant » et « Après ». La couleur ne porte jamais seule l'information.

## Droits et dépendances

- Les styles d'Explainer-video [imitent des chaînes nommées](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/skills/explainer-video/SKILL.md#L4). La licence MIT du code ne donne aucun droit sur leur identité, leurs textes ou leurs marques. **À ne pas reprendre.**
- Ne reprendre ni son, ni police, ni image, ni logo des deux dépôts.
- Pour une scène originale : police embarquée dont la licence est jointe, aucun média tiers, aucun appel réseau.
- FrameForge a déjà constaté qu'HyperFrames peut télécharger une police de remplacement (`ff59-essai-motion-design/RAPPORT.md:37-40`). Le rendu hors ligne reste obligatoire.

## Cas discriminant proposé

**Scène témoin originale**, environ 20 secondes, en 16:9, sur l'erreur d'un champ de formulaire :

- Texte dit : « Ce champ contient une erreur. Le message explique comment la corriger. Il est aussi relié au champ : un lecteur d'écran peut donc l'annoncer. »
- À l'image : un champ, son message, puis le lien entre les deux, chacun montré avec sa phrase.
- Livrables : sous-titres, transcription, aucune information portée par la seule couleur ou le seul mouvement.
- Avant tournage, une personne compétente valide la formulation RGAA et Opquast.

**Deux versions, même voix**

- A : règle actuelle, titre de 8 mots affiché 1,2 seconde.
- B : même titre, affiché assez longtemps pour rester sous 17 caractères par seconde.

**Oracle indépendant**

- Un script distinct lit le SRT livré et mesure sur le MP4 les images où le titre est visible. Il ne lit ni la fiche ni les durées calculées par la chaîne.
- Une personne qui ne connaît pas le film regarde A ou B une seule fois, puis restitue le titre. Une autre commence par l'autre version.
- Une troisième écoute sans l'image et dit quelle est l'erreur, comment la corriger et pourquoi le lien compte.

**Critères**

- Le contrôle signale A et accepte B.
- Un sous-titre volontairement trop rapide est signalé ; une phrase longue mais assez tenue ne l'est pas.
- Deux rendus de B, sans réseau, donnent les mêmes flux.
- Si le titre de A est restitué aussi bien que celui de B, ne pas ajouter la règle.

## Limites et points UNVERIFIED

- **UNVERIFIED : seuil de 17 caractères par seconde.** Il vient d'un relevé interne. Aucune norme n'a été consultée pour cette étude.
- **UNVERIFIED : gêne réelle des titres courts.** Le débit est mesuré ; la compréhension ne l'est pas. Le titre peut aussi être connu par la page de diffusion.
- **UNVERIFIED : droits des images d'Explainer-video.** Recherche essayée : `git ls-files | grep -iE "licen|notice"`, qui ne trouve que `LICENSE`.
- **UNVERIFIED : rendus amont.** Ni leur qualité, ni leur accessibilité, ni leur reproductibilité n'ont été testées. Le contrôle automatique d'Explainer-video est annoncé et lu dans le code, pas exécuté.
- **UNVERIFIED : scène témoin et écoute sans l'image**, non faites.
- Contre-revue indépendante faite le 26 décembre 2026 par un second agent, en lecture seule : verdict confirmé, corrections demandées reportées dans ce document.

## Sources

- Dépôts et fichiers liés ci-dessus, lus le 26 décembre 2026 aux commits indiqués.
- Mesures : lecture directe des fichiers `.srt`, `provenance-manifest.json` et journaux de capture versionnés sous `experiments/`, à `90dce06`.
