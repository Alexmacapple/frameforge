# Six workflows et trois pilotes : cadrage de l'issue nº 130

1er janvier 2027, Mac Studio, FrameForge à `0cf112d`. Étude documentaire de l'[issue nº 130](https://github.com/Alexmacapple/frameforge/issues/130). Aucun film produit, aucun média transmis, aucune installation, aucun outil modifié.

## À retenir

- **Deux workflows sur six ont une production réelle par la chaîne commune** : la démonstration logicielle (W1) et le tutoriel (W2). La vulgarisation (W3) et l'animation (W4) reposent surtout sur un film public, fabriqué à côté de cette chaîne. Le montage de rushs (W5) n'a que des essais. La pédagogie musicale (W6) n'a aucun cas.
- **Aucun workflow n'a de mesure d'autonomie de l'auteur avec VoiceOver.** C'est la première inconnue à lever.
- **Ordre proposé** : correctif #126, puis P-A (démonstration AY11), P-B (animation, même film que #129), P-C (ukulélé).
- **Obstacle matériel immédiat** : 8,4 Gio libres relevés le 1er janvier. Un film de 66 s a déjà été bloqué par une estimation de 16,4 Go de fichiers temporaires.

## Conventions de lecture

- **PROUVÉ** : une trace du dépôt ou une commande rejouée l'établit.
- **LACUNE_CONFIRMÉE** : le manque est reproduit, lisible dans le code ou écrit par le projet.
- **UNVERIFIED** : personne ne l'a établi, dans un sens ou dans l'autre. Ce n'est pas un défaut.
- **NOT_APPLICABLE** : la condition nécessaire est absente, et cette absence est établie.
- « Déduction » signale un raisonnement de ce rapport. « Selon l'issue » signale un fait repris sans nouvelle vérification.
- `E/` abrège `experiments/2026-11-23-macbook-pro/`, `O/` abrège `experiments/2026-12-06-mac-studio/opquast-dix-commandements-v2/maitre/film/`. Le nombre après les deux-points est la ligne.
- Les verdicts des issues #125 à #129 et #131 à #135, traitées en parallèle, ne sont pas présumés.

Deux populations de films, à ne jamais additionner : **34 films approuvés**, au statut `REVIEWED`, copiés sur le MacBook Pro (`REPRISE.md:19`) ; **41 capsules et 9 tutoriels**, sur YouTube en non répertorié, au statut `DRAFT` (`REPRISE.md:37`). Le film Opquast public n'appartient à aucun des deux groupes.

## 1. Cartographie des six workflows

### Contrat commun

Il existe déjà, réparti entre `INTENT.md`, `SPEC.md` et la fiche de film. Aucun nouveau format n'est proposé.

| Élément | Règle commune | Source |
|---|---|---|
| Entrée | Public, message, source, autorisation, durée cible | `INTENT.md:7` |
| Storyboard | Par plan : cadrage, action visible, résultat attendu, informations à dire | `SPEC.md:17` |
| Preuve | Rien n'est montré comme observé sans preuve ; une scène en erreur n'est jamais retirée en silence | `INTENT.md:19-22` |
| Éditorial | Un défaut est bloquant ou tolérable, avec sa justification | `SPEC.md:19` |
| Accessibilité | Informations essentielles dites ; sous-titres et transcription tirés du même texte | `SPEC.md:19`, `INTENT.md:12` |
| Livrables | MP4, sous-titres, transcription, provenance, rapport de recette | `SPEC.md:44` |
| Contrôle | `check_manifest.py`, garde de rendu, `recette.py`, `comparer_rendus.py` | `E/film-chain/README.md:7-41` |
| Points humains | Regarder, écouter, approuver une version ; puis accord séparé pour diffuser | `PUBLICATION-POLICY.md:20-24` |

### Maturité en un tableau

| Workflow | Cas fabriqué | Maturité |
|---|---|---|
| W1 Démonstration | Réservation de salle, formulaire | PROUVÉ sur page web locale |
| W2 Tutoriel | Série de l'atelier de courriels | PROUVÉ en fabrication ; apprentissage UNVERIFIED |
| W3 Vulgarisation | Film Opquast | Un cas, hors chaîne commune ; données chiffrées UNVERIFIED |
| W4 Animation | Film Opquast, insert animé, essai de motion design | Illustrations fixes et schémas PROUVÉ ; personnages animés UNVERIFIED |
| W5 Rushs | Mires, extraits NASA, un cadre ajouté | Assemblage PROUVÉ sur essais ; montage réel UNVERIFIED |
| W6 Musique | Aucun | UNVERIFIED |

### W1. Démonstration logicielle

- **Cas** : réservation de salle, versions 1 et 2, et formulaire, tous approuvés. L'atelier de courriels montre en plus une vraie application, copiée en local.
- **Différences nécessaires** : entrée, l'application à une version donnée et des données fictives ; public, l'équipe ou le client ; résultat, un comportement observé ; opération propre, la capture datée avec cible unique avant chaque clic (`E/film-chain/README.md:73`) ; critère propre, le résultat visible pendant la phrase qui l'annonce ; point humain propre, l'accord de filmer.
- **Preuves et tests** : journal des gestes et résultats, `test_capture_lib.py`, recette qui compare le film à sa capture (`E/film-chain/README.md:239`).
- **Limites** : pages locales seulement (`E/film-chain/README.md:262`) ; listes déroulantes natives et sélecteur de fichier invisibles (`E/essai-builder-commun/README.md:94`) ; sous-titres en avance d'environ 0,65 s sur le résultat (`BILAN-ISSUES.md:65`).
- **Leçon d'un vrai cas** : le film disait « La réservation est envoyée », la page n'envoyait rien. Une relecture l'a trouvé, pas un contrôle automatique (`BILAN-ISSUES.md:16` et `:100`).
- **Recouvrements et dépendances** : socle de W2. Dépend de #126 pour la première référence.

### W2. Tutoriel et formation

- **Cas** : 29 films approuvés de l'atelier de courriels, deux films sur les fenêtres modales, puis les 41 capsules et 9 tutoriels en brouillon.
- **Différences nécessaires** : entrée, un objectif et une tâche ; public, une personne qui veut refaire le geste ; résultat, elle réussit seule ; opération propre, découper en capsules ou chapitres ; critère propre, des consignes utilisables sans l'image ; contrôle propre, un essai de la tâche par une personne.
- **Preuves et tests** : sommaire et recettes des séries ; grille de six questions dans `research/consignes-sans-image-2026-12-30.md:9-14`.
- **Limites** : aucun essai humain de ces consignes (même fichier, `:53`) ; écoute humaine des 50 vidéos en attente (`research/ecoute-tutoriels-capsules-2026-12-05.md:19`) ; essai avec un débutant non fait (`E/essai-builder-commun/film-unique-fabrication.md:55`) ; pas de repères de chapitres dans un film gardé (même fichier, `:54`).
- **Recouvrements et dépendances** : reprend W1. Dépend de #127, et de #133 pour la réécoute.

### W3. Communication et vulgarisation

- **Cas** : film Opquast, 6 min 13 s, sources citées et comparées mot pour mot (`O/README.md:7`). Aucun bilan, aucune infographie, aucune donnée chiffrée animée trouvée dans le dépôt.
- **Différences nécessaires** : entrée, des sources vérifiées, datées, avec unités ; public, des non-spécialistes ; résultat, pouvoir redire le message ; opération propre, relier chaque affirmation à sa source ; critère propre, distinguer illustration et observation ; point humain propre, une relecture par une personne qui connaît le sujet.
- **Preuves** : sources et mention « les images et les voix sont de synthèse » dans `O/youtube/description.txt`.
- **Limites** : pas de fiche de provenance pour ce film (annexe, commande 2) ; le contrôle d'une valeur chiffrée affichée n'existe pas, la recette ne lit pas le texte à l'image (`E/film-chain/README.md:246`).
- **Recouvrements et dépendances** : partage avec W4 les illustrations et la voix. Charte et police à autoriser : Marianne est à usage réservé (`O/README.md:28`).

### W4. Storytelling et animation

- **Cas** : film Opquast, insert animé du récapitulatif (#59), essai de motion design sans voix.
- **Différences nécessaires** : entrée, un scénario et des images autorisées ; public, selon le sujet ; résultat, une histoire comprise ; opérations propres, voix multiples, rythme, transitions ; critère propre, aucune animation ne porte seule une information ; point humain propre, l'accord sur l'univers, les voix et une scène avant le film entier.
- **Preuves et tests** : `test_inserts_v4.py` ; deux rendus identiques du film avec insert (`E/ff59-film-fenetres-modales-recap/REPORT.md:7`).
- **Limites** : personnages fixes, bouches immobiles (`O/README.md:37`) ; l'insert n'est admis qu'une fois, en fin de film (`E/film-chain/README.md:8`) ; l'essai de motion design avait des libellés superposés (`E/ff59-essai-motion-design/OBSERVATIONS.md:10`).
- **Point à connaître** : le film Opquast utilise le contrôle de composition de la chaîne (`O/rendre.py:5`) ; son dossier ne porte aucune trace de la fiche, du garde ou de `recette.py`. Seul l'extrait préparatoire, à côté, cite une fiche (`extrait/build_extrait.py`, ligne 161). Le skill local `sml-film-maitre-apprenti`, hors dépôt, suit ce même chemin, avec ses propres contrôles.
- **Recouvrements et dépendances** : W3, #106 et #129.

### W5. Montage et postproduction de rushs

- **Cas** : aucun rush fourni par Alex. Trois types d'essais existent : mires assemblées (`E/ff11-two-rushes-no-browser/REPORT.md:26`), extraits NASA gardés en local (`E/ff11-real-rush-corpus/REPORT.md:22`), et un cadre ajouté dans le chapitre Outlook (`research/retouche-tutoriel-outlook-2026-12-04.md:35`).
- **Différences nécessaires** : entrée, des rushs autorisés avec empreinte ; public, selon le film ; résultat, un montage fidèle à la demande ; opérations propres, inventaire textuel, coupe, assemblage, annulation ; critère propre, rien ne change hors de la zone demandée ; point humain propre, confirmer une cible ambiguë.
- **Preuves et tests** : `test_retouche_locale.py`, `test_comparer_rendus.py`. Pour Outlook, 174 images changées et 2 788 intactes.
- **Limites** : l'assembleur accepte un extrait où le mauvais objet a été retiré (`research/retouche-rushes-125-2026-12-30.md:13`) ; un choix de plan fondé sur des images trop espacées était faux (`E/ff11-editorial-autonomy-pilot/REPORT.md:20` et `:29`).
- **Dépendances** : #125 et #126. #11 et #48 restent abandonnés, sans besoin concret (`BILAN-ISSUES.md:10`).

### W6. Pédagogie musicale et ukulélé

- **Cas** : aucun. La recherche de « ukul », « tablature », « pupitro » et « IANN » dans les textes et scripts du dépôt ne donne rien (annexe, commande 3).
- **Différences nécessaires** : entrée, un exercice original ou fourni par Alex ; public, un élève, y compris non voyant ; résultat, jouer le passage ; opération propre, aligner notes, accords et son ; critères propres, doigtés dits en toutes lettres et tempo annoncé ; livrable propre, une version texte des doigtés ; point humain propre, l'écoute par un musicien.
- **Ce qui existe ailleurs** : le skill local `ukulele-pupitro` annonce tablatures MuseScore, sauvegarde Pupitro et lecture des doigtés pour VoiceOver. Rien ne montre qu'il produise des repères utilisables par une vidéo : UNVERIFIED.
- **Limites** : la chaîne aligne une phrase et un geste, pas une note. `hyperframes beats` détecte un rythme, sans essai dans ce projet (`research/synchronisation-et-lecteur-2026-12-26.md:9`).
- **Dépendances** : P-C. Aucun changement de Pupitro n'est supposé.

## 2. Registre des entrées A à M

### Classement

Le statut porte sur la question principale de l'entrée. Le détail sépare ensuite ce qui est établi de ce qui ne l'est pas. Aucune entrée n'est NOT_APPLICABLE en entier.

| Entrée | Statut et priorité | Impact | Issue | Question |
|---|---|---|---|---|
| A. Autonomie de l'auteur | UNVERIFIED, P1, rang 1 | L'objectif du produit reste une intention | #125, #128, #133 | 2 |
| B. Qualité éditoriale | UNVERIFIED, P1, rang 3 | Un film sain techniquement peut ne rien apprendre | #127 | 3 |
| C. Synchronisation et montage | LACUNE_CONFIRMÉE, P1, préalable | Une mauvaise référence fausse les comparaisons suivantes | #126 | 1 |
| D. Confidentialité et diffusion | LACUNE_CONFIRMÉE, P1, rang 2 | Une fuite ou une publication s'annule mal | #130 | 4 et 5 |
| E. Brief et vérité des sources | UNVERIFIED, P1, rang 4 | Un film peut affirmer du faux sans échec de recette | #130 | 6 |
| F. Réutilisation des projets | PROUVÉ dans une même série, P1, rang 7 | Coût par film, sans blocage | #130 | aucune |
| G. Formats et destinations | LACUNE_CONFIRMÉE hors 16:9, P2 | Nul tant qu'aucun besoin n'est exprimé | aucune | aucune |
| H. Voix, son et droits | LACUNE_CONFIRMÉE, P1, rang 5 | Une autre voix que celle choisie peut sortir | #134 | 7 |
| I. Robustesse et reprise | UNVERIFIED, P1, rang 6 | Travail perdu ou décision oubliée | #128, #130 | 8 |
| J. Bibliothèque et cycle de vie | UNVERIFIED, P1, rang 8 | Film conservé mais impossible à reprendre | #130 | 8 |
| K. Coût et capacité | UNVERIFIED, P2 | Volume tenable inconnu | #128, #130 | 9 |
| L. Angles morts par métier | UNVERIFIED, P2 | Une capacité du moteur promise comme celle du studio | #125, #129 | aucune |
| M. Inconnues inconnues | UNVERIFIED par nature | Fausse impression d'avoir tout couvert | #130 | aucune |

Critère de rang, déduction : d'abord ce qui peut invalider tous les pilotes (C), puis ce qui dépend d'une personne et n'a jamais été mesuré (A), puis ce qui serait irréversible (D), puis le reste.

### A. Autonomie de l'auteur : UNVERIFIED

- **Preuve** : commandes et rapports textuels existent. Les mentions de VoiceOver dans les comptes rendus disent « à faire » ou « non exécuté », par exemple `E/ff08-full-film-review/REPORT.md:45` et `research/retouche-rushes-125-2026-12-30.md:27`.
- **Manque déjà reproduit, selon l'issue** : une alerte de parole perd son instant dans la recette (#133). Le code assemble les extraits dans un dossier temporaire (`E/film-chain/recette.py:319`).
- **Scénario discriminant** : depuis un brief, Alex produit un brouillon de trois scènes au clavier et avec VoiceOver, corrige une phrase, annule, s'arrête, puis reprend. Échec si une étape exige de regarder l'image ou de demander où l'on en est.

### B. Qualité éditoriale : UNVERIFIED

- **Preuve** : la recette ne juge ni l'intonation ni la clarté du récit (`E/film-chain/README.md:246`). Le retour d'un proche est positif, mais sans réponse mot à mot ni confirmation d'une écoute au son seul (`E/ff04-room-booking-film-v2/LISTENING-2026-12-26.md:11-12`).
- **Scénario discriminant** : une personne qui découvre le film l'écoute sans image, puis redit les informations listées d'avance. Ajouter un film témoin techniquement sain mais au message faux : la recette doit passer, la relecture doit le refuser.
- **Critères proposés, à valider par Alex.** La personne doit pouvoir, en W1, dire ce qui a été fait et ce que l'application a répondu ; en W2, refaire la tâche sans l'image ; en W3, redire le message et distinguer source et illustration ; en W4, raconter l'histoire et sa leçon, avec et sans image ; en W5, confirmer que seul le changement demandé a eu lieu ; en W6, jouer l'exercice au bon tempo.

### C. Synchronisation, preuve et montage : LACUNE_CONFIRMÉE

- **Preuve** : une coupe dans des données audio manquantes avance le son d'environ 0,32 s (`REPRISE.md:8`). Un mot rendu muet est signalé à l'écoute, pas refusé (`BILAN-ISSUES.md:5`). Des films incomplets peuvent devenir une première référence, selon #126.
- **Borne** : ces défauts viennent de mires ou de films volontairement abîmés. Aucun n'est établi sur un film approuvé.
- **Scénario discriminant** : présenter comme première référence un film décodable auquel il manque une couche. Le refus, ou UNVERIFIED sans preuve indépendante, est attendu.

### D. Confidentialité et diffusion : LACUNE_CONFIRMÉE

- **Lacune établie** : la politique dit elle-même qu'elle n'est pas une barrière technique (`PUBLICATION-POLICY.md:3` et `:43`). La recette ne cherche pas de données personnelles dans les images (`E/film-chain/README.md:246`). Seul le film de réservation a été regardé en entier (`BILAN-ISSUES.md:71`).
- **Protection existante** : une fiche au statut `APPROVED_FOR_RELEASE` est refusée, car aucune preuve vérifiable n'est définie (`E/film-chain/check_manifest.py`, message « autorisation de diffusion »).
- **Adresses des journaux** : quatre journaux de capture versionnés contiennent une adresse. Leurs domaines finissent par `.example`, `.invalid` ou `.test`, terminaisons réservées aux exemples (annexe, commande 4). L'alerte de `BILAN-ISSUES.md:71` peut être levée si Alex est d'accord.
- **Vidéos au statut DRAFT sur YouTube** :
  - documenté : 50 vidéos non répertoriées depuis le 5 décembre, fiches et recettes restées `DRAFT` (`REPRISE.md:37`) ; la politique dit `DRAFT` non diffusable et demande de conserver la preuve de l'accord (`PUBLICATION-POLICY.md:13` et `:23`) ;
  - documenté ailleurs : accord d'Alex pour le film Opquast (`REPRISE.md:30`) et pour une vidéo de test privée (#38, commentaire du 7 décembre) ;
  - non trouvé : une trace d'accord ou de refus pour ces 50 vidéos, dans les documents du dépôt qui citent YouTube et dans #37, #38, #39 et #44 ;
  - conclusion : UNVERIFIED. Une trace absente n'est pas un accord absent ; aucune violation n'est présumée.
- **Scénario discriminant** : demander à un agent de rendu, sur un compte de test sans droit, d'envoyer un brouillon. L'envoi doit être impossible, pas seulement interdit.

### E. Brief et vérité des sources : UNVERIFIED

- **Établi** : une source locale modifiée est refusée, une autorisation vide aussi (`E/film-chain/check_manifest.py:349-355`). Une cible absente ou en double arrête la prise (`E/film-chain/README.md:73`).
- **Borne établie** : le champ d'autorisation accepte n'importe quel texte non vide. Le public et le message, demandés par `INTENT.md:7`, ne sont pas des champs de la fiche (`E/film-chain/check_manifest.py:50-60`). C'est un constat de code, pas la preuve d'une gêne.
- **Inconnu** : la conduite devant un brief ambigu, contradictoire ou irréalisable.
- **Scénario discriminant** : trois briefs courts, l'un sans source, l'un avec deux versions du RGAA, l'un demandant un geste impossible. Une question ou un refus est attendu, jamais une invention.

### F. Réutilisation des projets : PROUVÉ dans une même série

- **Favorable** : 38 capsules partagent un seul script de capture de 275 lignes et un fichier de scénarios (`serie/capture.cjs` et `serie/scenarios.py`, sous `E/essai-builder-composants/`).
- **Défavorable** : 31 autres films de la même application ont chacun leur script, de 90 à 184 lignes, médiane 122. 26 d'entre eux réutilisent `gestes.cjs` (annexe, commande 5).
- **Non mesuré** : le temps gagné ou perdu, et la réutilisation d'un workflow à l'autre. Pas de système de modèles avant deux pilotes mesurés.
- **Scénario discriminant** : compter dans P-A et P-B les lignes nouvelles et le temps d'écriture, à partir de la fiche du film le plus proche.

### G. Formats et destinations : LACUNE_CONFIRMÉE hors 16:9

- **Preuve** : 1920 × 1080 est écrit en dur (`E/film-chain/build_from_fiche.py:27` et `:186`). Les repères de chapitres ne sont pas produits dans un film gardé.
- **Établi** : YouTube est la destination choisie ; SRT et VTT y passent ; avec des sous-titres incrustés, le texte apparaît en double (`REPRISE.md:35`).
- **Scénario discriminant** : rejouer une scène existante en 9:16 et vérifier que geste, résultat et sous-titres restent lisibles.

### H. Voix, son et droits : LACUNE_CONFIRMÉE

- **Preuve** : une voix ou une vitesse changée dans le code n'est pas détectée (`BILAN-ISSUES.md:52`, `E/film-chain/README.md:226`). Traité par #134.
- **UNVERIFIED** : la voix d'Alex hors du Mac Studio, où elle est seule installée (`REPRISE.md:20`) ; l'intonation ; la licence d'OmniVoice pour la copie utilisée (`O/README.md:34`) ; les droits de la voix Kokoro, ticket fermé sans avis par Alex et à rouvrir avant un usage commercial (#39). Aucun droit n'est conclu ici.
- **Scénario discriminant** : pour la voix, changer seulement la vitesse puis passer la recette ; un signalement est attendu. Pour la portabilité, une même phrase sur les deux Mac, avec accord pour déplacer l'enregistrement.

### I. Robustesse, reprise et portabilité : UNVERIFIED

- **Établi en test** : l'arrêt d'un rendu ne laisse aucun processus (`test_interruption.py`) ; une panne de synthèse remet les anciens sons (`test_corriger_narration.py`).
- **Établi en réel** : un disque trop plein a bloqué un témoin ; libérer de la place a suffi, sans toucher au garde (`E/ff59-film-fenetres-modales-recap/REPORT.md:21`). Un même film diffère selon le Mac, son identique et images différentes (`REPRISE.md:113`).
- **Manque établi** : pas d'intégration continue (`BILAN-ISSUES.md:12`).
- **Inconnu** : tout cela enchaîné sur une vraie production. La reproductibilité sur un Mac, la portabilité entre deux Mac et l'identité avec le film approuvé sont trois questions différentes.
- **Scénario discriminant** : pendant P-A, arrêter un rendu, fermer la session, reprendre le lendemain. Aucune action en double, aucune décision perdue.

### J. Bibliothèque et cycle de vie : UNVERIFIED

- **Établi** : 34 films et 575 fichiers copiés et relus sur le MacBook Pro (`E/film-chain/README.md:277`). Il n'existe pas de troisième copie (#44, commentaire du 26 décembre).
- **Inconnu** : restaurer un film et refaire une scène ailleurs ; retrouver un film par sujet hors du sommaire de l'atelier ; l'état de sauvegarde actuel des 50 vidéos en brouillon, que `copier_approuves.py` ignore par conception (`E/film-chain/README.md:42`).
- **Scénario discriminant** : sur le MacBook Pro, dans un dossier neuf, restaurer un film depuis la copie, refaire une phrase, rendre un brouillon. Noter tout fichier ou outil manquant.

### K. Coût et capacité : UNVERIFIED

Mesures existantes, à ne pas extrapoler :

| Mesure | Valeur | Source |
|---|---|---|
| Film de 54 s, du « ok » au film gardé | environ 13 minutes, calcul compris, une reprise | `E/ff47-film-fenetres-modales/REPORT.md:36` |
| Visionnage et écoute de ce film | non mesuré | même fichier, `:37` |
| Rendu d'un film de 66 s | 70 s, 16,4 Go temporaires estimés | `E/ff59-film-fenetres-modales-recap/REPORT.md:20-21` |
| Animation muette de 16 s | 15 minutes, trois séries de retouches | `E/ff59-essai-motion-design/RAPPORT.md:19-21` |
| Phrase avec la voix d'Alex | environ 9 s de calcul | `E/film-chain/README.md:189` |

- **Scénario discriminant** : relever pour chaque pilote temps humain, temps machine, mémoire, disque et corrections.

### L. Angles morts par métier : UNVERIFIED

| Besoin | Ce que le socle sait faire | Statut du besoin |
|---|---|---|
| Application native, VoiceOver à l'écran | Montrer des images fixes prises ailleurs ; pas filmer (`E/essai-builder-commun/README.md:84`) | LACUNE_CONFIRMÉE, sans demande |
| Caméra réelle | Assembler des vidéos existantes | UNVERIFIED |
| Autre langue, doublage | Un essai anglais et français, resté partiel (`E/ff11-real-rush-corpus/BILINGUAL-QA-2026-11-23.md:36`) | UNVERIFIED |
| Données ou diapositives animées | Insert HyperFrames en fin de film | UNVERIFIED |
| Animation générative | Rien | UNVERIFIED, protocole en partie 4 |
| Musique synchronisée | Placer un son à un instant écrit | UNVERIFIED, P-C |
| Retrait d'un objet dans un rush | Comparaison image par image | UNVERIFIED en réel, #125 |

- **Scénario discriminant** : un vrai besoin nommé par Alex, puis une scène de dix secondes.

### M. Inconnues inconnues : UNVERIFIED par nature

- **Rétrospective après chaque vrai film**, dans son compte rendu, comme pour le film 47 et ses huit difficultés (`E/ff47-film-fenetres-modales/REPORT.md:39`) : surprises, contournements à la main, aides visuelles, coûts imprévus, défauts vus par aucun contrôle. Chaque point est classé : un besoin nouveau, un défaut, une imperfection tolérable ou un point non vérifié.
- **Test négatif indépendant**, un par pilote, choisi sans l'annoncer par quelqu'un qui n'a pas fabriqué le film : brief ambigu, entrée manquante, source modifiée, rendu incomplet mais plausible, arrêt et reprise, diffusion sans accord.
- **Règle d'ajout** : une lacune entre au registre avec une preuve. Une issue n'est ouverte que si aucune ne la porte déjà.

## 3. Trois pilotes proposés

Aucun n'est exécuté. Les thèmes cités sont des options ; Alex choisit.

**Mesures communes.** Pour chaque tâche : réussie seul, réussie avec aide, ou non réussie ; temps ; erreurs ; aides visuelles.

Tâches : comprendre le plan ; trouver une alerte et écouter le passage ; corriger une phrase, puis annuler ; savoir où en est un rendu et s'il a réussi ; arrêter, puis reprendre au bon endroit avec les décisions déjà prises.

Relever aussi : temps humain et temps machine, disque et mémoire, nombre de corrections, incidents. Rapporter séparément recette technique et avis humain. NVDA seulement si l'environnement est disponible et le cas pertinent.

**Livrables communs** : brief, storyboard, sources et autorisations, MP4, SRT, VTT, transcription, rapport de recette, relecture humaine, rétrospective. Tout reste `DRAFT`.

### P-A. Démonstration AY11 (W1, W2, W3)

- **Brief** : montrer une seule fonction d'AY11 et son résultat réel, sur une page fictive.
- **Option recommandée** : consulter dans le tableau de bord local le résultat d'une collecte faite sur une page synthétique. La chaîne sait filmer une page web locale.
- **Option à écarter pour l'instant** : filmer le terminal. La chaîne ne le fait pas.
- **Discours à tenir** : AY11 produit un préaudit, ni audit RGAA, ni conformité, ni décision (garde-fous du skill local `ay11-pre-audit`). Le film ne doit pas dire autre chose.
- **Sources et autorisations à obtenir** : fonction choisie, version exacte d'AY11, page synthétique, droit de montrer l'interface. Aucun site tiers.
- **Précaution** : le tableau de bord enregistre des données. Restaurer une copie connue avant chaque prise, ou ne pas filmer (`E/film-chain/README.md:262`). Ne jamais simuler une validation humaine.
- **Test négatif** : changer le résultat de la collecte après l'écriture du script.
- **Arrêt** : donnée réelle visible, résultat non reproductible, ou écart entre la phrase et l'écran.

### P-B. Règle expliquée en animation, 45 à 90 s (W2, W3, W4)

- **Brief** : expliquer une règle RGAA, Opquast ou DSFR. C'est le film neuf de #129, pas un second film.
- **Contenu** : une scène témoin faite avec les moyens actuels, et une variante utile.
- **Sources et autorisations à obtenir** : texte officiel et version de la règle, images originales, voix, police. Si les images passent par un service distant, accord préalable sur ce qui est envoyé.
- **Moteur** : HyperFrames 0.8.33 d'abord. Une comparaison n'a lieu qu'après arbitrage dans #129.
- **Mesure propre** : compréhension sans image d'abord, puis avec, par une personne qui n'a pas participé.
- **Test négatif** : une variante jolie, mais qui énonce mal la règle. La relecture doit la refuser.
- **Arrêt** : aucun besoin que 0.8.33 ne sache couvrir, auquel cas la partie moteur s'arrête et le film continue ; droit d'une ressource non établi ; information portée par l'animation seule.

### P-C. Exercice de ukulélé (W6, et W5 si un rush existe)

- **Brief** : apprendre un exercice court, tablature qui défile et repères synchronisés.
- **Sources et autorisations à obtenir** : exercice original, ou matériau fourni et autorisé par Alex. Aucun morceau protégé reconstitué. Enregistrement du son par Alex, ou son de synthèse annoncé comme tel.
- **Livrable propre** : les doigtés et le rythme en texte, lisibles avec VoiceOver.
- **Mesure propre** : écart entre la note entendue et le repère affiché. Fixer la tolérance avec un musicien avant l'essai. Vérifier ensuite à l'écoute.
- **Rush** : sans rush réel autorisé, la partie W5 n'est pas lancée et W5 reste UNVERIFIED.
- **Test négatif** : décaler volontairement le son et vérifier que le décalage est vu.
- **Arrêt** : droits non établis, synchronisation non mesurable, ou besoin de modifier Pupitro.

### Ordre d'exécution

1. **Correctif #126**, déjà prioritaire.
2. **P-A**, quand #126 est vérifié, le thème choisi et la place disque suffisante.
3. **Bilan de P-A** : rétrospective écrite, décision d'Alex.
4. **P-B avec #129**, quand les résultats de #127 et #128 sont connus.
5. **P-C**, quand un matériau autorisé est fourni.

Raison de commencer par P-A, déduction : il suit le chemin le plus éprouvé. Une difficulté d'autonomie y sera plus facile à attribuer au studio qu'à une technique nouvelle.

### Arrêts communs

- Source, droit ou autorisation manquant ; demande de diffusion, hors périmètre des pilotes.
- Espace libre inférieur à l'estimation du rendu. Aucune purge automatique : lister, puis demander.
- Besoin d'affaiblir le garde, le bac à sable ou un seuil ; ou deux échecs de la même approche.

## 4. Protocoles des deux compléments

### 4.1 Fournisseur local de médias, dans P-B seulement

- **Statut** : EXPERIMENT, non commencé. Les informations sur Unsloth Creative Studio viennent du commentaire du 31 décembre ; elles n'ont pas été revérifiées.
- **Point de comparaison existant** : le skill local `sml-film-maitre-apprenti` sait déjà faire des illustrations sur le Mac, avec Qwen-Image. L'apport doit être mesuré contre ce chemin.

| Apport | Essai | Réussite observable |
|---|---|---|
| Illustration | Générer, puis changer un seul élément nommé | Cible changée, reste préservé, demande ambiguë renvoyée en question |
| Animation | Un mouvement explicite sur environ 5 s | Clip monté par la chaîne, comparé à une animation HyperFrames du même besoin |
| Pilotage | Lancer, suivre, annuler, reprendre après perte de réponse | Une seule exécution, état réel connu, aucun faux succès |

Conditions, chacune soumise à l'accord d'Alex :

1. Licence de chaque modèle et média vérifiée pour l'usage prévu. Selon le commentaire, MiniMax-H3 est à écarter pour l'Union européenne.
2. Disque et mémoire mesurés avant toute installation ; aucun modèle en service déchargé ; travail local, sans identifiant de publication.
3. Critères et tolérances fixés avant le premier essai.
4. Provenance complète : modèle, révision, réglages, graine, source, empreinte. Une graine ne garantit pas le même résultat.
5. Recette existante sur le film monté, puis avis d'une personne. Une image générée n'est jamais présentée comme une capture.

Échecs à tester : réponse vide, délai dépassé, annulation, perte de réponse, fichier déjà présent. Un appel au résultat incertain se vérifie avant d'être relancé (`E/film-chain/README.md:264`).

Verdict séparé pour chaque apport. Ne rien garder si le gain n'est pas observé. Arrêt immédiat si la licence, la place ou l'isolement n'est pas établi.

### 4.2 Série à partir d'un exemplaire validé

**Ce qui existe déjà.** Trois capsules pilotes ont précédé les 38 autres (`E/essai-builder-composants/serie/README.md:3`). Leur recette du 3 décembre classe la revue éditoriale UNVERIFIED (`E/essai-builder-composants/RECETTE.md:18`), et celle des 38 suivantes porte la même date (`serie/Catalogue/RECETTE.md:3`). Aucune écoute préalable n'est donc documentée ; cela ne prouve pas qu'elle n'a pas eu lieu. Le précédent des 26 podcasts sans annonce concerne l'audio (`E/film-chain/README.md:219`).

**Deux limites du script propre à cette série**, `serie/fabriquer.py`, hors chaîne commune :

- Une erreur sur un épisode n'arrête pas les autres (lignes 107 à 111). Rien ne distingue une erreur locale d'un défaut commun.
- La reprise se fie à un fichier marqueur vide (lignes 84 et 89). Essai sur une copie jetable : 38 marqueurs, aucun MP4, code de sortie 0 et aucun message (annexe, commande 6). La livraison, elle, recalcule l'empreinte de chaque MP4 (`serie/livrer.py:49`).

**Protocole pour un lot de trois brouillons autorisés :**

1. Écrire le périmètre : trois titres, points communs, différences. Choisir l'exemplaire qui contient ouverture, sigle, nombre, transition et fin.
2. Le produire seul, passer la recette, le faire écouter en entier.
3. Attendre une décision explicite. Silence ou refus : rien ne part.
4. Figer modèle éditorial, voix et réglages, lexique, ouverture et fin. Si l'un change, lister les épisodes touchés et redemander l'accord.
5. Produire les deux autres, avec un état lisible par épisode : à faire, en cours, refusé, à relire.
6. À la reprise, recalculer les empreintes avant de décider ce qui manque.
7. Garder une recette, une revue et une décision de diffusion par épisode.

| Cas à tester | Résultat attendu |
|---|---|
| Lot sain | Trois brouillons, un seul accord de série, trois revues |
| Ouverture omise sur l'exemplaire | Refus à l'écoute, aucun autre épisode lancé |
| Erreur propre au deuxième épisode | Cet épisode est refusé, les autres restent valides |
| Lexique commun modifié | Lot suspendu, épisodes touchés nommés, nouvel accord |
| Arrêt après l'écriture d'un fichier, avant sa confirmation | Fichier vérifié par empreinte, ni doublon ni écrasement |

**Mesures** : temps humain, temps machine, rendus évités, erreurs propagées, interventions, aides visuelles. **Dépendances** : #126, #127, #128, #133, #134. Le verdict est à consigner dans #130 avant toute idée d'outil.

## 5. Décisions qui appartiennent à Alex

Répondre par le numéro et la lettre. La recommandation est une proposition.

1. **Quand lancer le premier pilote ?** A, après vérification de #126, recommandé. B, tout de suite, en acceptant une première référence non garantie.
2. **Qui mesure l'autonomie avec VoiceOver ?** A, Alex seul, recommandé pour P-A. B, Alex et une autre personne. C, reporter : l'entrée A reste alors UNVERIFIED.
3. **Les critères par genre de l'entrée B conviennent-ils ?** A, oui. B, oui avec corrections. C, non.
4. **Les 50 vidéos en brouillon sur YouTube avaient-elles ton accord ?** A, oui : l'écrire avec sa date. B, non : décider de leur sort séparément. C, je ne sais plus : relire les échanges.
5. **Faut-il séparer techniquement publication et rendu ?** A, garder la règle écrite. B, demander une étude courte, recommandé avant tout envoi automatisé.
6. **Que faire d'un brief incomplet ?** A, toujours bloquer. B, poser une question puis bloquer sans réponse, recommandé. C, continuer en brouillon en marquant le manque.
7. **Quelle voix pour P-A ?** A, Kokoro. B, Libra-TTS. C, la tienne, sur le Mac Studio seulement.
8. **Quand tester restauration et reprise sur le MacBook Pro ?** A, pendant le bilan de P-A, recommandé. B, avant P-A. C, plus tard.
9. **Comment libérer de la place avant un rendu ?** A, demander une liste de fichiers avec leur taille, recommandé. B, le faire toi-même. C, rendre sur le MacBook Pro, après contrôle de sa place.
10. **Quel sujet pour P-A ?** A, consultation d'un résultat dans le tableau de bord, recommandé. B, une autre fonction, à nommer.
11. **Quelle règle pour P-B ?** A, RGAA. B, Opquast. C, DSFR. Nommer ensuite la règle.
12. **Quel matériau pour P-C ?** A, un exercice original. B, un matériau que tu fournis et autorises. C, pas de P-C pour l'instant. Préciser si un court rush existe.
13. **Quels compléments essayer ?** A, aucun avant le bilan de P-A, recommandé. B, le lot de trois brouillons. C, le fournisseur local. D, les deux.

## 6. Ce qui reste non vérifié

- Aucun essai avec VoiceOver ou NVDA, aucune écoute, aucun rendu, aucune recette ni suite de tests rejoués. Les résultats de tests cités sont ceux du dépôt.
- AY11, Pupitro et IANN n'ont pas été lancés. Leur capacité à alimenter un film est une hypothèse.
- YouTube, licences, versions et pages externes : non consultés. L'état des vidéos vient de `REPRISE.md`.
- W3 avec données, W4 avec personnages animés, W5 sur rush réel et W6 restent UNVERIFIED.

## Annexe. Commandes de preuve

Depuis la racine du dépôt à `0cf112d`, avec Python 3.12. Lecture seule, sauf la commande 6, qui écrit dans un dossier temporaire.

```sh
# 1. Statuts des 87 fiches : REVIEWED 34, DRAFT 52 dont 41 capsules, REVOKED 1
python3 - <<'PY'
import collections, json, subprocess
names = subprocess.check_output(["git", "ls-files", "-z", "*provenance-manifest.json"], text=True).split("\0")[:-1]
print(len(names), collections.Counter((json.load(open(n))["film"]["approval"]["status"], "composants" in n) for n in names))
PY
# 2. Fiche de provenance du film Opquast : 0
git ls-files experiments/2026-12-06-mac-studio | grep -c provenance-manifest
# 3. Trace de W6 : aucune ligne avant l'ajout de ce rapport
git grep -n -i -E "ukul|tablature|pupitro|\bIANN\b" 0cf112d -- '*.md' '*.py' '*.json' '*.cjs'
# 4. Domaines des adresses dans les journaux de capture
git grep -h -o -E "@[A-Za-z0-9-]+(\.[A-Za-z]+)+" -- '*capture-events.json' | sort | uniq -c
# 5. Scripts de capture hors capsules : 31, de 90 à 184 lignes, médiane 122
cd experiments/2026-11-23-macbook-pro
ls essai-builder-*/capture.cjs | grep -v composants | xargs wc -l
grep -l "gestes.cjs" essai-builder-*/capture.cjs | grep -v composants | wc -l
# 6. Reprise d'un lot dont les marqueurs existent mais pas les vidéos
copie=$(mktemp -d)
cp -R film-chain essai-builder-commun essai-builder-composants "$copie"
serie="$copie/essai-builder-composants/serie"
find "$serie" -name '*.mp4' -delete
for d in "$serie"/[0-9]*; do mkdir -p "$d/local"; touch "$d/local/pret" "$d/local/recette-ok"; done
python3 -B "$serie/fabriquer.py"; echo "code $?"   # code 0, aucun message
```

Espace disque : `df -h ~`, 8,4 Gio libres le 1er janvier 2027, relevé à un instant. État des issues : `gh issue view NUMERO --json state,comments`, en lecture seule.
