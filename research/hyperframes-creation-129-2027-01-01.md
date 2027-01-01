# HyperFrames : création et montage par commandes sur un film neuf

[Étude nº 129](https://github.com/Alexmacapple/frameforge/issues/129) · 1er janvier 2027 · Mac Studio · révision `0cf112d`

**Verdict d'étape proposé : WATCH.** Rester sur HyperFrames 0.8.33. Aucune contrainte créative que cette version ne saurait satisfaire n'est démontrée. Le montage par commandes manque bien à 0.8.33, mais son gain pour Alex reste à mesurer.

Les essais T1, T2 et T3 sont **BLOCKED** : film non choisi, installation non autorisée, #126 prioritaire et espace disque insuffisant. Le protocole ci-dessous est prêt.

La version 0.10.84 n'a été ni installée ni exécutée. Ce que ce rapport en dit vient de sa documentation.

## Sources et chemins abrégés

- **Atelier** : `experiments/2026-11-23-macbook-pro/`.
- **Chaîne** : `film-chain/` dans l'Atelier.
- **Moteur 0.8.33** : paquet lu dans le cache npm du poste, `dist/cli.js`.
- **Journal** : `docs/changelog.mdx` au tag `v0.10.84`, commit `4dd2af4ff563dc07decdb00600a71f67bc340331`, SHA-256 `4f0a2974c13a7a4a1e101da01a6de63fdaf87de0c97352ecedecb3e4ddcca490`.
- **Doc CLI** : `docs/packages/cli.mdx` au même tag, SHA-256 `99e96a53894fc5a56fac2cb9b3874e461c7a1a7641e9724fa2b8a65765d18931`.

Les deux documents amont ont été lus par `gh api`, sans installation.

## Ce que 0.8.33 sait déjà faire

### Montage

- **Inventaire partiel.** `compositions --json` sur le film `ff59-film-fenetres-modales-recap` donne deux compositions : `main`, 66 s et 29 éléments, puis `insert`, 13,125 s, avec son fichier source. `info --json` donne des comptes par type. Aucune des deux commandes ne liste chaque clip avec ses temps.
- **Pas de commande de montage.** `timeline <dossier> --json` répond `Unknown command timeline`, code 1.
- **Montage par fichier.** Les attributs de la composition règlent le début, la durée et le point d'entrée d'un média. Le moteur n'impose donc pas une capture continue (`dist/docs/data-attributes.md` du paquet).

### Aperçu

- `snapshot --at`, `check --at` et `render --composition` couvrent des instants choisis ou une sous-composition.
- `render --start=1 --end=2` répond `Unknown flag: --start`, code 1. Le détail est dans le [rapport #128](apercu-progression-128-2027-01-01.md).

### Animation

- Le moteur pilote une timeline GSAP, ou tout objet de `window.__timelines` capable de se positionner. Le schéma animé du ticket 59 utilise cette seconde voie, sans GSAP (`ff59-insert-anime/REPORT.md:15` dans l'Atelier).
- Ce schéma est intégré au film récapitulatif (`ff59-film-fenetres-modales-recap/REPORT.md:13-15`).
- La vitesse constante existe (`data-playback-rate` est présent dans le Moteur).
- Le flou de mouvement natif n'apparaît pas : aucune occurrence de `motion-blur` ni de `motionBlur` dans le Moteur. Aucune rampe de vitesse n'a été trouvée.

## Limites de FrameForge, pas du moteur

Ces points comptent pour T1. Changer de moteur ne les corrigerait pas à lui seul.

- **Aucune coupe.** La capture est une seule vidéo lue en continu (`build_from_fiche.py:188-192`). Le dépôt le dit aussi : « n'a aucune fonction de coupe » (`research/synchronisation-et-lecteur-2026-12-26.md:17`).
- **Insert à une seule place.** Un film accepte un seul insert, après toutes les scènes filmées (`check_manifest.py:523-531`).
- **Durée du titre calculée.** Elle dépend du premier sous-titre, sans champ direct (`build_from_fiche.py:131-134`).
- **Annulation.** Elle repose sur Git ou sur une copie du dossier.

Une modification faite directement par la commande amont ferait diverger la composition de la fiche. Le contrôle existant devrait alors la refuser. Il faudrait reporter chaque changement dans la fiche, sinon la prochaine génération l'effacerait. C'est une déduction à vérifier dans T1.

## Ce que l'amont annonce en 0.10.84

Ces lignes décrivent des annonces, pas des résultats locaux.

| Apport | Appartenance | Version et source |
|---|---|---|
| Liste des pistes et clips | CLI | 0.8.51, Journal ligne 11909 |
| Déplacer, couper, scinder, dupliquer, annuler | CLI | à partir de 0.8.59, Journal ligne 11714 ; Doc CLI lignes 2230 à 2303 |
| Historique et restauration | CLI | Doc CLI, à partir de la ligne 2305 |
| Rendu d'une fenêtre de temps | CLI | 0.8.222, Journal ligne 7213 ; Doc CLI ligne 2542 |
| Rampes de vitesse | moteur | 0.8.51, Journal lignes 11904 et 11905 |
| Flou de mouvement optionnel | moteur | 0.8.185 et 0.8.186, Journal lignes 8520 et 8486 |
| Fonds WebGPU | catalogue | 0.8.144, Journal ligne 9577 |
| Exemple 3D par lancer de rayons | catalogue | 0.9.16, Journal ligne 6530 |
| Encodage x264 plus rapide | moteur | 0.10.40, Journal ligne 1940 |
| Flou de mouvement dans l'aperçu graphique | Studio | 0.8.186, Journal ligne 8486 |

**Ce qui intéresse le montage non visuel.** La Doc CLI décrit un plan sans écriture (`--plan`), une sortie JSON, des lots appliqués en entier ou pas du tout, une annulation par reçu et un refus sans écriture quand la commande est incorrecte.

**Points de vigilance.**

- L'historique amont est rangé hors du projet. Pour un essai, fixer `HYPERFRAMES_HISTORY_ROOT` dans le dossier jetable.
- Le catalogue se télécharge. Il est exclu sans accord et examen des licences.
- L'accessibilité du Studio n'est pas établie. Aucun essai ne doit en dépendre.

## Risque principal : le bac à sable

Trois faits à garder ensemble :

1. **0.10.10 échoue** sous le bac à sable réseau, avec `SIGTRAP`. Elle démarre si l'on désactive le bac à sable de Chrome (`research/hyperframes-qualification-2026-12-04.md:10-15`).
2. **0.10.79 échoue aussi** sous le profil du garde (`research/sous-titres-123-2026-12-30.md:41`).
3. **Le Journal annonce pourtant** le rendu dans un bac à sable macOS dès 0.8.169 (lignes 8948 et 8952). La version 0.9.41 annonce ensuite le maintien du bac à sable de Chrome pour les rendus locaux (ligne 5794).

L'annonce amont ne suffit donc pas. Pour 0.10.84, la compatibilité est **UNVERIFIED**. Un éventuel démarrage ne sera valable que sous le profil exact du garde, sans désactiver le bac à sable de Chrome.

La décision #87 reste en vigueur : pas de migration, à rouvrir si un film neuf a besoin d'une fonction ou d'une correction absente de 0.8.33.

## Protocole prêt à exécuter

### Préparation commune

1. Attendre la fin de #126, le choix du film et l'accord d'installation.
2. Figer le script, la fiche, les médias, les voix et leurs empreintes.
3. Installer 0.10.84 dans un dossier jetable, avec son propre verrou npm. Ne modifier ni `~/.npmrc` ni la version du garde.
4. Relever système, Node, Chrome, FFmpeg, mémoire et espace libre.
5. **Porte d'entrée** : lancer `check`, puis un rendu de 5 secondes, sous le profil exact du garde. En cas de `SIGTRAP`, conclure BLOCKED et arrêter la candidate. Aucun contournement.
6. Vérifier que les deux versions rendent le même film neuf de façon stable, par deux rendus chacune. Ne pas exiger des images identiques entre versions.

### T1 : montage non visuel

Trois demandes, écrites avant l'essai avec les identifiants et les temps exacts :

- couper une attente nommée, sans voix ni action probante ;
- déplacer l'insert pédagogique entre deux scènes ;
- porter la durée du titre à une valeur donnée, puis annuler ce changement.

La référence 0.8.33 utilise la fiche et ses outils. Une opération impossible par cette voie est notée telle quelle, avec le coût de la modification manuelle. L'ordre des deux méthodes est tiré au sort.

| Critère | Seuil |
|---|---|
| Bonne cible | 3 demandes sur 3, aucune erreur de clip |
| Position et durée | écart d'une image au plus, soit 33,4 ms |
| Éléments hors demande | textes, sources et durées inchangés ; décalage attendu après la coupe seulement |
| Voix | aucun mot coupé, écart de synchronisation de 40 ms au plus |
| Annulation | fichiers identiques à l'octet à l'état précédent |
| Aide visuelle | aucune pour réussir de façon autonome |
| Gain utile | au moins 30 % de temps en moins sur la médiane de trois passages, sans erreur ajoutée |

**Cas négatifs.** Cible ambiguë, identifiant absent, coupe dans une phrase, temps négatif, lot dont la dernière opération est incorrecte, annulation après une modification extérieure. Attendu : refus clair et aucun fichier modifié.

**Oracle indépendant.** Un script séparé lit les temps attendus dans une table préparée à la main. Il compare les images décodées, le son décodé et les sous-titres, sans lire le reçu ni le JSON de la commande testée.

### T2 : aperçu partiel

Suivre le [rapport #128](apercu-progression-128-2027-01-01.md) pour les protections, les refus et les mesures. Ajouter seulement la comparaison entre versions :

- fenêtre de 5 à 10 secondes contenant la correction et ses raccords ;
- comparaison à la même plage du rendu complet de la même version ;
- même nombre d'images, écart temporel d'une image au plus et sous-titres identiques ;
- écart d'image de 16 sur 255 au plus, seuil déjà utilisé par `comparer_rendus.py` ;
- décalage du son de 40 ms au plus ;
- gain utile si le temps total baisse d'au moins 50 %, préparation comprise.

**Cas négatifs.** Fin avant le début, fenêtre vide, temps hors du film, interruption, sortie existante et aperçu présenté comme référence.

### T3 : animation pédagogique

Produire un témoin avec 0.8.33. Ajouter ensuite deux nouveautés au plus, seulement si le script les justifie. Ne pas accélérer un geste qui sert de preuve.

| Critère | Seuil |
|---|---|
| Sens sans l'image | les trois idées prévues sont restituées par la personne qui écoute |
| Sens avec l'image | compréhension au moins égale au témoin |
| Lisibilité | aucun débordement, contraste accepté par `composition_check.py` |
| Information | rien n'est porté seulement par la couleur ou le mouvement |
| Fabrication | 25 % de temps supplémentaire au plus |
| Dépendances | aucun réseau, licence connue pour chaque élément |

**Oracle indépendant.** Une personne qui ignore quelle version est nouvelle compare les deux scènes avec une grille écrite avant l'essai. Une seule personne ne permet pas de conclure pour un public.

**Cas négatifs.** Animation retirée, couleur retirée, son seul, effet appliqué sur un texte à lire. L'idée principale doit rester compréhensible, sinon la variante est refusée.

### Mesures communes

- Temps de conception, de retouche et de rendu, relevés séparément.
- Nombre de commandes et d'interventions humaines ou visuelles.
- Mémoire et espace temporaire maximaux.
- Deux rendus par version, puis recette complète du film.
- VoiceOver, NVDA et écoute : essais humains, UNVERIFIED jusqu'à leur réalisation.

## Sujets à proposer à Alex

Les pages de démonstration du formulaire et de la réservation sont écrites pour le projet, sous licence MIT, avec des données fictives (`LOT-CONFIDENTIALITY-AND-RIGHTS-2026-11-23.md` dans l'Atelier, section « Droits »). Chaque film reste un brouillon local : sa diffusion demande un accord distinct (`PUBLICATION-POLICY.md`).

### Sujet A, recommandé : une erreur de champ qui s'entend

- **Durée visée** : 45 à 60 secondes.
- **Message** : une erreur doit être décrite et reliée à son champ.
- **Matériaux** : `form.html` dans `ff10-second-web-demo-transfer/form-pilot/`, et la scène originale proposée par `research/grammaire-editoriale-etude-106-2026-12-26.md:120-122`.
- **À préparer** : une variante de la page avec l'erreur non reliée, puis reliée. La page actuelle n'a pas d'attribut `aria-describedby`.
- **Intérêt pour les essais** : une attente à couper, un schéma cause-effet à déplacer et un titre à ajuster.
- **Contrainte non satisfaite par 0.8.33** : aucune démontrée pour l'animation. Le placement de l'insert au milieu est bloqué par la Chaîne, pas par le moteur.

### Sujet B : réserver une salle sans voir l'écran

- **Durée visée** : 60 à 75 secondes.
- **Message** : une bonne consigne donne le nom, le rôle, l'état et le résultat.
- **Matériaux** : `booking.html` dans `ff04-room-booking-film-v2/`, et les formulations de `research/consignes-sans-image-2026-12-30.md`, essai 1.
- **Intérêt pour les essais** : comparer une consigne visuelle et une consigne utilisable à l'écoute.
- **Contrainte non satisfaite par 0.8.33** : aucune démontrée.

### Sujet C : fermer une fenêtre et retrouver sa place

- **Durée visée** : 45 à 60 secondes.
- **Message** : après Échap, le focus revient au bouton de départ.
- **Matériaux** : `modales.html` dans `ff47-film-fenetres-modales/`, et l'essai 2 de la même étude sur les consignes.
- **Réserve** : deux films du dépôt traitent déjà des fenêtres modales. Ce sujet est le moins neuf.
- **Contrainte non satisfaite par 0.8.33** : aucune démontrée.

## Ce qui bloque l'exécution

1. **Choix du film** par Alex.
2. **Accord d'installation** de 0.10.84 en copie isolée.
3. **Priorité de #126**, encore ouvert. Il touche la première référence et la synchronisation après coupe, donc T1.
4. **Espace disque.** La consigne annonçait 12 Gio libres. Les relevés du 1er janvier vont de 9,5 à 3,7 Gio, avec 4,0 Gio juste avant la rédaction.
5. **Bac à sable.** Le démarrage de 0.10.84 sous les protections n'est pas établi.

Pour la capture sur disque, 0.8.33 exige environ 11,6 Gio libres pour 45 secondes, 17 Gio pour 66 secondes et 23,2 Gio pour 90 secondes. Le calcul est dans le rapport #128. Prévoir davantage, car plusieurs versions et rendus doivent coexister.

## Décision par essai

| Essai | État | Décision d'étape |
|---|---|---|
| T1, montage | BLOCKED | WATCH : fonction absente de 0.8.33, gain non mesuré |
| T2, aperçu | BLOCKED | WATCH : voir #128, gain non mesuré |
| T3, animation | BLOCKED | REUSE_EXISTING : 0.8.33 a déjà produit un schéma animé |

## Ce qui changerait le verdict

- **Vers une qualification dans #87** : 0.10.84 démarre sous le profil exact du garde, T1 atteint ses seuils sur le film choisi et les protections restent intactes.
- **Vers EXTRACT_ONLY** : T1 montre qu'un plan sans écriture, des identifiants stables ou une annulation suffisent, et qu'ils peuvent être ajoutés à la fiche sans migrer.
- **Vers REUSE_EXISTING** : la fiche actuelle permet les retouches utiles avec un effort comparable.
- **Vers NO_CHANGE** : Alex n'a pas besoin de couper, déplacer ou annuler dans ses prochains films.

## Ce qui reste non vérifié

- Tout comportement réel de 0.10.84.
- L'utilité du montage par commandes pour Alex avec VoiceOver.
- La compréhension des trois sujets par une personne qui les découvre.
- Les gains de temps, de mémoire et de qualité annoncés par l'amont.
- L'attribution de la voix `ff_siwis` en cas de diffusion, notée « non établie » dans le relevé de droits.
