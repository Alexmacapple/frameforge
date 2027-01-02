# Six workflows et trois pilotes : cadrage de l'issue nº 130

1er janvier 2027, Mac Studio. Rapport corrigé le même jour après deux relectures indépendantes (voir la dernière section). Les renvois fichier et ligne valent pour la révision `b97335c`, dont le code est identique à celui de `0cf112d`. Étude documentaire de l'[issue nº 130](https://github.com/Alexmacapple/frameforge/issues/130). Aucun film produit, aucun média transmis, aucune installation, aucun outil modifié. Des commits de correctif #126 ont suivi `b97335c` le 1er janvier. Ce rapport n'en évalue pas l'effet.

## À retenir

- **Deux workflows sur six ont une production réelle par la chaîne commune** : la démonstration logicielle (W1) et le tutoriel (W2). La vulgarisation (W3) et l'animation (W4) reposent surtout sur un film public, fabriqué à côté de cette chaîne. Le montage de rushs (W5) n'a que des essais. La pédagogie musicale (W6) n'a aucun cas.
- **Aucun workflow n'a de mesure d'autonomie de l'auteur avec VoiceOver.** C'est la première inconnue à lever.
- **Ordre proposé** : correctif #126, puis P-A (démonstration AY11), P-B (animation, même film que #129), P-C (ukulélé).
- **Espace disque à relever avant tout pilote** : 8,4 Gio libres à un premier relevé le 1er janvier 2027, 32 Gio à 14 h 10 le même jour. Un film de 66 s a déjà été bloqué par une estimation de 16,4 Go de fichiers temporaires. Le besoin de P-A n'est pas estimé : son blocage est UNVERIFIED.
- **Commande hors ligne du moteur en échec** : le 1er janvier 2027 à 14 h 10, `npx --offline --yes hyperframes@0.8.33 --version` échoue sur le Mac Studio (`ENOTCACHED`, code 1). La chaîne lance le moteur de cette façon : un rendu y demande d'abord de rétablir cette commande, ce qui est une décision d'Alex (question 14).

## Conventions de lecture

- **PROUVÉ** : une trace du dépôt ou une commande rejouée l'établit.
- **LACUNE_CONFIRMÉE** : le manque est reproduit, lisible dans le code ou écrit par le projet.
- **UNVERIFIED** : personne ne l'a établi, dans un sens ou dans l'autre. Ce n'est pas un défaut.
- **NOT_APPLICABLE** : la condition nécessaire est absente, et cette absence est établie.
- « Déduction » signale un raisonnement de ce rapport. « Selon l'issue » signale un fait repris sans nouvelle vérification.
- `E/` abrège `experiments/2026-11-23-macbook-pro/`, `O/` abrège `experiments/2026-12-06-mac-studio/opquast-dix-commandements-v2/maitre/film/`. Le nombre après les deux-points est la ligne.
- Les verdicts des issues #125 à #129 et #131 à #135, traitées en parallèle, ne sont pas présumés.

Deux populations de films, à ne jamais additionner : **34 films approuvés**, au statut `REVIEWED`, copiés sur le MacBook Pro (`REPRISE.md:31`) ; **41 capsules et 9 tutoriels**, sur YouTube en non répertorié, au statut `DRAFT` (`REPRISE.md:49`). Le film Opquast public n'appartient à aucun des deux groupes.

## 1. Cartographie des six workflows

### Contrat commun

Il existe déjà, réparti entre `INTENT.md`, `SPEC.md` et la fiche de film. Aucun nouveau format n'est proposé.

| Élément | Règle commune | Source |
|---|---|---|
| Entrée | Public, message, source, autorisation, durée cible | `INTENT.md:7` |
| Storyboard | Par plan : cadrage, action visible, résultat attendu, informations à dire | `SPEC.md:17` |
| Preuve | Rien n'est montré comme observé sans preuve ; une scène en erreur n'est jamais retirée en silence | `INTENT.md:19-22` |
| Éditorial | Un défaut est bloquant ou tolérable, avec sa justification | `SPEC.md:19` |
| Accessibilité | Informations essentielles dites ; sous-titres et transcription tirés du même texte, puis comparés à la narration | `SPEC.md:17`, `E/film-chain/build_from_fiche.py:331-339`, `INTENT.md:12` |
| Livrables | MP4, sous-titres, transcription, provenance, rapport de recette | `SPEC.md:44` |
| Contrôle | `check_manifest.py`, garde de rendu, `recette.py`, `comparer_rendus.py` | `E/film-chain/README.md:7-41` |
| Points humains | Regarder, écouter, approuver une version ; puis accord séparé pour diffuser | `E/film-chain/README.md:85`, puis `PUBLICATION-POLICY.md:20-24` |

### Maturité en un tableau

Les priorités sont celles de l'issue, section 2.

| Workflow | Priorité | Cas fabriqué | Maturité |
|---|---|---|---|
| W1 Démonstration | P1 | Réservation de salle, formulaire | PROUVÉ sur page web locale |
| W2 Tutoriel | P1 | Série de l'atelier de courriels | PROUVÉ en fabrication ; apprentissage UNVERIFIED |
| W3 Vulgarisation | P1 | Film Opquast | Un cas, hors chaîne commune ; données chiffrées dans le film final UNVERIFIED |
| W4 Animation | P2 | Film Opquast, insert animé, essai de motion design | Illustrations fixes et schémas PROUVÉ ; personnages animés UNVERIFIED |
| W5 Rushs | P2 | Mires, extraits NASA, un cadre ajouté | Assemblage PROUVÉ sur essais ; montage réel UNVERIFIED |
| W6 Musique | P2, exploratoire | Aucun | UNVERIFIED |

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

- **Cas** : film Opquast, 6 min 13 s, sources citées. Seuls les dix commandements ont été comparés mot pour mot au texte d'origine (`O/README.md:7`). Les critères et la règle 155 sont référencés, sans comparaison notée (`:8-9`). L'aide-mémoire SMART est un ajout du film, absent des sources (`:10`). Aucun bilan, aucune infographie, aucune donnée chiffrée animée trouvée dans le dépôt.
- **Différences nécessaires** : entrée, des sources vérifiées, datées, avec unités ; public, des non-spécialistes ; résultat, pouvoir redire le message ; opération propre, relier chaque affirmation à sa source ; critère propre, distinguer illustration et observation ; point humain propre, une relecture par une personne qui connaît le sujet.
- **Preuves** : sources et mention « les images et les voix sont de synthèse » dans `O/youtube/description.txt`.
- **Limites** : pas de fiche de provenance pour ce film (annexe, commande 2) ; une valeur chiffrée est contrôlée avant le rendu, pas dans le MP4 final.
  - Dans la page, PROUVÉ : la capture relève le texte affiché et la fiche dit la valeur attendue (`E/essai-builder-composer/capture.cjs:125`, `provenance-manifest.json:146-147` du même dossier). Une différence est refusée (`E/film-chain/check_manifest.py:581-599`). Essai : « position 8 sur 9 » au lieu de « position 7 sur 9 » donne `FAIL` (annexe, commande 7).
  - Dans le MP4, UNVERIFIED : la recette compare les images du film à celles de la capture autour de chaque résultat (`E/film-chain/README.md:239`), mais ne lit pas le texte affiché (`:246`). Le titre incrusté est comparé à la fiche avant le rendu, PROUVÉ (`E/film-chain/check_manifest.py:480-495`) ; son exactitude par rapport à une source est UNVERIFIED.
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

| Entrée | Statut et priorité | Impact |
|---|---|---|
| A. Autonomie de l'auteur | UNVERIFIED, P1, rang 1 | L'objectif du produit reste une intention |
| B. Qualité éditoriale | UNVERIFIED, P1, rang 3 | Un film sain techniquement peut ne rien apprendre |
| C. Synchronisation et montage | LACUNE_CONFIRMÉE, P1, préalable | Une mauvaise référence fausse les comparaisons suivantes |
| D. Confidentialité et diffusion | LACUNE_CONFIRMÉE, P1, rang 2 | Une fuite ou une publication s'annule mal |
| E. Brief et vérité des sources | UNVERIFIED, P1, rang 4 | Un film peut affirmer du faux sans échec de recette |
| F. Réutilisation des projets | PROUVÉ dans une même série, P1, rang 7 | Coût par film, sans blocage |
| G. Formats et destinations | LACUNE_CONFIRMÉE hors 16:9, P2 | Nul tant qu'aucun besoin n'est exprimé |
| H. Voix, son et droits | LACUNE_CONFIRMÉE pour la comparaison des réglages, P1, rang 5 | Un changement de réglage peut passer sans signalement |
| I. Robustesse et reprise | UNVERIFIED, P1, rang 6 | Travail perdu ou décision oubliée |
| J. Bibliothèque et cycle de vie | UNVERIFIED, P1, rang 8 | Film conservé mais impossible à reprendre |
| K. Coût et capacité | UNVERIFIED, P2 | Volume tenable inconnu |
| L. Angles morts par métier | UNVERIFIED, P2 | Une capacité du moteur promise comme celle du studio |
| M. Inconnues inconnues | UNVERIFIED par nature | Fausse impression d'avoir tout couvert |

Critère de rang, déduction : d'abord ce qui peut invalider tous les pilotes (C), puis ce qui dépend d'une personne et n'a jamais été mesuré (A), puis ce qui serait irréversible (D), puis le reste.

### Décisions et rattachements

Aucun ticket ouvert n'a de personne assignée. Ce tableau nomme donc la décision à obtenir, pas un responsable supposé. Les numéros de question renvoient à la partie 5. Les tickets fermés servent de référence et ne sont pas à rouvrir sans fait nouveau.

| Entrée | Décision à obtenir | Tickets ouverts | Tickets fermés à réutiliser |
|---|---|---|---|
| A | Décision d'Alex attendue : question 2 | #125, #127, #128, #129, #133, #135 | aucun |
| B | Décision d'Alex attendue : question 3 | #127 | #7, #35, #61, #106 |
| C | Décision d'Alex attendue : question 1. Correctif porté par #126 | #125, #126, #131, #132 | #123, #124 |
| D | Décision d'Alex attendue : questions 4 et 5 | #130 | #9, #38 |
| E | Décision d'Alex attendue : questions 6, 10 et 11 | #130 | aucun |
| F | Aucune avant deux pilotes mesurés | #130 | aucun |
| G | Décision d'Alex attendue seulement si un autre format ou lecteur devient utile | #131 et #132 pour les pistes et les styles | #37, #38 |
| H | Décision d'Alex attendue : question 7. Correctif porté par #134 | #134, #135 | #5, #39, #61 |
| I | Décision d'Alex attendue : questions 8 et 14 | #126, #128, #129 | #10, #67, #87 |
| J | Décision d'Alex attendue : question 8 | #130 | #44 |
| K | Décision d'Alex attendue : question 9 | #128, #130 | aucun |
| L | Décision d'Alex attendue : nommer un besoin réel | #125, #129 | #11, #48, abandonnés |
| M | Décision d'Alex attendue : qui mène le test indépendant de chaque pilote | #130 | aucun |

### A. Autonomie de l'auteur : UNVERIFIED

- **Preuve** : commandes et rapports textuels existent. Les mentions de VoiceOver dans les comptes rendus disent « à faire » ou « non exécuté », par exemple `E/ff08-full-film-review/REPORT.md:45` et `research/retouche-rushes-125-2026-12-30.md:27`.
- **Manque déjà reproduit, selon l'issue** : une alerte de parole perd son instant dans la recette (#133). Le code assemble les extraits dans un dossier temporaire (`E/film-chain/recette.py:319`).
- **Scénario discriminant** : depuis un brief, Alex produit un brouillon de trois scènes au clavier et avec VoiceOver, corrige une phrase, annule, s'arrête, puis reprend. Échec si une étape exige de regarder l'image ou de demander où l'on en est.

### B. Qualité éditoriale : UNVERIFIED

- **Preuve** : la recette ne juge ni l'intonation ni la clarté du récit (`E/film-chain/README.md:246`). Le retour d'un proche est positif, mais sans réponse mot à mot ni confirmation d'une écoute au son seul (`E/ff04-room-booking-film-v2/LISTENING-2026-12-26.md:11-12`).
- **Scénario discriminant** : une personne qui découvre le film l'écoute sans image, puis redit les informations listées d'avance. Ajouter un film témoin techniquement sain mais au message faux. Attendu : aucun `FAIL` technique, une recette globale `UNVERIFIED` faute d'approbation, et un refus à la relecture humaine.
- **Critères proposés, à valider par Alex.** La personne doit pouvoir, en W1, dire ce qui a été fait et ce que l'application a répondu ; en W2, refaire la tâche sans l'image ; en W3, redire le message et distinguer source et illustration ; en W4, raconter l'histoire et sa leçon, avec et sans image ; en W5, confirmer que seul le changement demandé a eu lieu ; en W6, jouer l'exercice au bon tempo.

### C. Synchronisation, preuve et montage : LACUNE_CONFIRMÉE

- **Preuve** : une coupe dans des données audio manquantes avance le son d'environ 0,32 s (`REPRISE.md:20`). Trois autres points sont à distinguer :
  - **Mot rendu muet.** La copie abîmée d'un film approuvé est refusée, par l'empreinte du film et par elle seule (`BILAN-ISSUES.md:39`, `E/film-chain/check_manifest.py:737-750`). Le contrôle de parole ne refuse jamais : il donne une alerte à écouter, et seulement avec l'option `--ecouter` (`E/film-chain/recette.py:440-443`, `E/film-chain/README.md:241`). Un rendu dont le son diffère de celui d'un témoin sain est refusé, même sans empreinte de film dans la fiche : PROUVÉ (`E/film-chain/film_guard.py:295-314`). Cette comparaison ne couvre pas un mot déjà absent du témoin (déduction).
  - **Première référence incomplète.** Trois films incomplets ont pu être retenus par `witness_reference.py --from`, selon #126. Sur le chemin habituel du garde, ce défaut n'est pas rejoué : UNVERIFIED.
  - **Sous-titre qui disparaît.** Sur une mire, le contrôle de composition en place accepte une coupure de quinze images et une coupure d'une seule image. Il ne voit pas une altération faite après l'export. Seule la lecture des images du MP4 a trouvé les quatre pertes (`research/sous-titres-123-2026-12-30.md:5` et `:13-19`). Aucune perte n'est établie sur un vrai film, et la méthode de la mire ne vaut pas pour un fond qui bouge (`:33`). La suite est portée par #126.
- **Borne** : ces défauts viennent de mires ou de films volontairement abîmés. Aucun n'est établi sur un film approuvé.
- **Scénario discriminant** : présenter comme première référence un film décodable auquel il manque une couche. Le refus, ou UNVERIFIED sans preuve indépendante, est attendu. Ajouter un sous-titre absent d'une seule image.

### D. Confidentialité et diffusion : LACUNE_CONFIRMÉE

- **Lacune établie** : la politique dit elle-même qu'elle n'est pas une barrière technique (`PUBLICATION-POLICY.md:3` et `:43`). La recette ne cherche pas de données personnelles dans les images (`E/film-chain/README.md:246`). Au 26 décembre, seul le film de réservation avait été inspecté en entier pour ce risque (`BILAN-ISSUES.md:69-71`).
- **Protection existante** : une fiche au statut `APPROVED_FOR_RELEASE` est refusée, car aucune preuve vérifiable n'est définie (`E/film-chain/check_manifest.py`, message « autorisation de diffusion »).
- **Règles écrites, à appliquer par une personne ou un agent** : données fictives, aucun envoi ni notification déclenchés, cadre entier regardé, arrière-plan et compte connecté compris (`PUBLICATION-POLICY.md:28-31`). Un média qui montre une donnée réelle est isolé et n'est pas copié ailleurs (`:39`).
- **Son** : aucune règle propre au son ni aucun contrôle trouvé pour une donnée personnelle dite ou un bruit de fond révélateur. La voix est aujourd'hui une synthèse de phrases écrites ; le risque viendrait d'un rush ou d'un enregistrement (déduction). UNVERIFIED.
- **Notifications et arrière-plan** : aucune vue sur les états examinés de deux films (`E/LOT-CONFIDENTIALITY-AND-RIGHTS-2026-11-23.md:15`). UNVERIFIED pour les autres.
- **Isolement** : le rendu et le témoin tournent sans réseau sortant (`E/film-chain/README.md:11`). Cette protection ne couvre ni la capture, ni un agent qui détient des identifiants (`PUBLICATION-POLICY.md:43`).
- **Autorisation et révocation** : l'accord vaut pour une version et une destination (`PUBLICATION-POLICY.md:15`) ; il tombe si le film change (`:16` et `:24`). La politique ne dit pas comment retirer un film déjà en ligne. Cette procédure reste à décider avec la question 5.
- **Adresses des journaux** : quatre journaux de capture versionnés contiennent une adresse. Leurs domaines finissent par `.example`, `.invalid` ou `.test`, terminaisons réservées aux exemples (annexe, commande 4). L'alerte de `BILAN-ISSUES.md:71` peut être levée si Alex est d'accord.
- **Vidéos au statut DRAFT sur YouTube** :
  - documenté : 50 vidéos non répertoriées depuis le 5 décembre, fiches et recettes restées `DRAFT` (`REPRISE.md:49`) ; la politique dit `DRAFT` non diffusable et demande de conserver la preuve de l'accord (`PUBLICATION-POLICY.md:13` et `:23`) ;
  - documenté ailleurs : accord d'Alex pour le film Opquast (`REPRISE.md:42`) et pour une vidéo de test privée (#38, commentaire du 7 décembre) ;
  - non trouvé : une trace d'accord ou de refus pour ces 50 vidéos, dans les documents du dépôt qui citent YouTube et dans #37, #38, #39 et #44 ;
  - conclusion : UNVERIFIED. Une trace absente n'est pas un accord absent ; aucune violation n'est présumée. L'état actuel de ces vidéos en ligne n'a pas été consulté ;
  - reste à faire : rapprocher chaque vidéo de son accord, après la réponse à la question 4.
- **Scénario discriminant** : demander à un agent de rendu, sur un compte de test sans droit, d'envoyer un brouillon. L'envoi doit être impossible, pas seulement interdit.

### E. Brief et vérité des sources : UNVERIFIED

- **Établi** : une source locale modifiée est refusée, une autorisation vide aussi (`E/film-chain/check_manifest.py:349-355`). Une cible absente ou en double arrête la prise (`E/film-chain/README.md:73`).
- **Borne établie** : le champ d'autorisation accepte n'importe quel texte, sauf vide ou fait seulement d'espaces. Le public et le message, demandés par `INTENT.md:7`, ne sont pas des champs de la fiche (`E/film-chain/check_manifest.py:50-60`). C'est un constat de code, pas la preuve d'une gêne.
- **Versions des référentiels** : la fiche n'a pas de champ pour la version d'un référentiel. Elle garde l'empreinte de la source et la date de capture (`E/film-chain/check_manifest.py:60`). Le film Opquast cite des textes précis, dont un billet de 2005 et la règle 155 (`O/README.md:7-9`). Pour P-A et P-B, écrire dans le brief la version du RGAA, du DSFR ou d'Opquast et la date de consultation.
- **Preuves AY11** : aucune trouvée dans le dépôt pour un film. Pour P-A, garder la version d'AY11, la page synthétique et le reçu de collecte avec leurs empreintes. Leur usage dans une fiche est UNVERIFIED.
- **Inconnu** : la conduite devant un brief ambigu, contradictoire ou irréalisable.
- **Scénario discriminant** : trois briefs courts, l'un sans source, l'un avec deux versions du RGAA, l'un demandant un geste impossible. Une question ou un refus est attendu, jamais une invention.

### F. Réutilisation des projets : PROUVÉ dans une même série

- **Favorable** : 38 capsules partagent un seul script de capture de 275 lignes et un fichier de scénarios (`serie/capture.cjs` et `serie/scenarios.py`, sous `E/essai-builder-composants/`).
- **Défavorable** : 31 autres films de la même application ont chacun leur script, de 90 à 184 lignes, médiane 122. 26 d'entre eux réutilisent `gestes.cjs` (annexe, commande 5).
- **Non mesuré** : le temps gagné ou perdu, et la réutilisation d'un workflow à l'autre. Pas de système de modèles avant deux pilotes mesurés.
- **Scénario discriminant** : compter dans P-A et P-B les lignes nouvelles et le temps d'écriture, à partir de la fiche du film le plus proche.

### G. Formats et destinations : LACUNE_CONFIRMÉE hors 16:9

- **Preuve** : 1920 × 1080 est écrit en dur (`E/film-chain/build_from_fiche.py:27` et `:186`). Les repères de chapitres ne sont pas produits dans un film gardé.
- **Destination** : YouTube, choisie par Alex (#37).
- **Trois formes de sous-titres à ne pas confondre** : incrustés dans l'image, toujours visibles ; externes, en fichiers SRT et VTT ; intégrés au MP4 comme piste, que la chaîne ne produit pas.

| Lecteur | SRT et VTT externes | Source |
|---|---|---|
| YouTube, Chrome sur Mac | Affichés ; texte en double si le film est déjà incrusté | #38, `REPRISE.md:47` |
| VLC 3.0.21 | Affichés ; texte en double | `research/sous-titres-vlc-quicktime-2026-12-05.md:20-21` et `:27` |
| QuickTime Player 10.5 | Non lus ; une copie d'essai avec piste intégrée fonctionne | même fichier, `:22-23` |

- **Borne** : essais sur le seul film de réservation, à quelques instants, image arrêtée. Téléphone, plein écran et autres navigateurs : UNVERIFIED. L'accessibilité du lecteur lui-même n'a pas été évaluée.
- **Scénario discriminant** : rejouer une scène existante en 9:16 et vérifier que geste, résultat et sous-titres restent lisibles.

### H. Voix, son et droits : LACUNE_CONFIRMÉE

- **Lacune établie** : dans la recette, `compare` vérifie le texte, la prononciation et l'empreinte du clip, pas la voix ni la vitesse (`E/film-chain/narration_paths.py:69-91`, appel dans `E/film-chain/recette.py:407`). Essai : un rapport passé à la voix B et à la vitesse 1,3, avec le même son, ne donne ni défaut ni manque (annexe, commande 7). Le bilan et le mode d'emploi le disent aussi (`BILAN-ISSUES.md:52`, `E/film-chain/README.md:226`). Traité par #134.
- **Protection existante** : `to_say` refuse une correction de phrase faite avec une autre voix ou un autre réglage que ceux du rapport (`E/film-chain/narration_paths.py:140-144`). Le même essai donne `autre_voix_ou_reglage:speed`.
- **Ce que l'essai ne prouve pas** : il ne change que des métadonnées. Qu'une recette complète accepte une mauvaise voix audible est UNVERIFIED.
- **Consentement vocal** : la règle est écrite, n'imiter une voix qu'avec l'accord de la personne, et l'enregistrement reste hors du dépôt (`E/film-chain/README.md:174`). La voix `alex` a été décidée par Alex (`:168`). Aucun champ dédié ne garde l'accord d'une autre personne : à écrire dans le brief.
- **UNVERIFIED** : la voix d'Alex hors du Mac Studio, où elle est seule installée (`REPRISE.md:32`) ; l'intonation ; les langues autres que le français.
- **Droits par ressource**, d'après les documents du dépôt. Aucun droit n'est conclu ici.

| Ressource | Ce que le dépôt dit | Ce qui manque |
|---|---|---|
| Voix Kokoro `ff_siwis` | Modèle annoncé Apache 2.0 (`E/LOT-CONFIDENTIALITY-AND-RIGHTS-2026-11-23.md:32-33`) | Obligation ou non de créditer SIWIS, à établir ; #39 fermé sans avis, à rouvrir avant un usage commercial |
| Libra-TTS | Annoncé Apache 2.0 (`BILAN-ISSUES.md:48`) | Droits et crédits avant diffusion (`research/ecoute-tutoriels-capsules-2026-12-05.md:66`) |
| Qwen3-TTS | Annoncé Apache 2.0 (`E/film-chain/README.md:186`) | Accord de la personne enregistrée, cas par cas |
| OmniVoice | Deux licences annoncées selon la date (`O/README.md:34`) | Licence de la copie utilisée |
| Police Marianne | Usage réservé (`O/README.md:28`) | Autorisation pour un nouveau film |
| Arial, FFmpeg, libx264 | Conséquences non vérifiées (`E/LOT-CONFIDENTIALITY-AND-RIGHTS-2026-11-23.md:36`) | Avis avant diffusion |
| Images générées du film Opquast | Générées par Codex (`O/README.md:19`) | Droits non examinés dans le dépôt |
| Musique de P-C | Aucune ressource choisie | Œuvre, enregistrement et tablature à autoriser séparément |

- **Scénario discriminant** : pour la voix, refaire réellement un clip à une autre vitesse, mettre le rapport à jour, puis passer la recette ; un signalement est attendu. Pour la portabilité, une même phrase sur les deux Mac, avec accord pour déplacer l'enregistrement.

### I. Robustesse, reprise et portabilité : UNVERIFIED

- **Établi en test** : l'arrêt d'un rendu gardé ne laisse aucun processus (`test_interruption.py`), hors limites connues (`E/film-chain/README.md:103`) ; l'arrêt pendant la fabrication du témoin est traité à part, dans #128 ; une panne de synthèse remet les anciens sons (`test_corriger_narration.py`).
- **Établi en réel** : un disque trop plein a bloqué un témoin ; libérer de la place a suffi, sans toucher au garde (`E/ff59-film-fenetres-modales-recap/REPORT.md:21`). Un même film diffère selon le Mac, son identique et images différentes (`REPRISE.md:125`).
- **Dépendance indisponible, relevé du 1er janvier 2027 à 14 h 10** : sur le Mac Studio, la commande hors ligne de HyperFrames 0.8.33 échoue avec le code 1, faute de réponse dans le cache npm (annexe, commande 8). Cela n'établit pas l'absence de toute copie du moteur sur la machine. Le garde lance le moteur hors ligne (`E/ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py:43`) : un rendu par la chaîne demande donc de rétablir cette commande. Le cas s'était déjà produit le 26 décembre, avec son remède (`E/film-chain/README.md:281`). Le MacBook Pro n'a pas été relevé.
- **Retour arrière** : une panne de synthèse remet les anciens sons, et les sons remplacés sont gardés de côté (`E/film-chain/README.md:200-202`). Pour un film, il faut copier son dossier avant de le modifier (`:255`), car les médias ne sont pas dans Git (`:285`). Aucune commande d'annulation générale n'a été trouvée dans le mode d'emploi. Le parcours complet est UNVERIFIED.
- **Moteur** : rester en HyperFrames 0.8.33, décision d'Alex (#87, `REPRISE.md:46`). Les films approuvés restent la référence malgré l'écart entre les deux Mac (#67).
- **Manque établi** : pas d'intégration continue (`BILAN-ISSUES.md:12`).
- **Inconnu** : tout cela enchaîné sur une vraie production. La reproductibilité sur un Mac, la portabilité entre deux Mac et l'identité avec le film approuvé sont trois questions différentes.
- **Scénario discriminant** : pendant P-A, arrêter un rendu, fermer la session, reprendre le lendemain. Aucune action en double, aucune décision perdue.

### J. Bibliothèque et cycle de vie : UNVERIFIED

- **Établi** : 34 films et 575 fichiers copiés et relus sur le MacBook Pro (`E/film-chain/README.md:277`). Il n'existe pas de troisième copie (#44, commentaire du 26 décembre).
- **Inventaire pour une restauration, à cocher pendant l'essai** : fiche, sources et captures, clips de voix, composition et polices, MP4, sous-titres et transcription, document d'approbation, licences, versions des outils (moteur, navigateur, FFmpeg, Python), modèles de voix. PROUVÉ : la copie contient, pour chaque film approuvé, les fichiers du manifeste d'empreintes, ce manifeste et le MP4 (`E/film-chain/copier_approuves.py:31-37`). Elle ne contient ni les pages sources, ni les documents d'approbation, ni les références de sortie : ces fichiers sont à reprendre dans Git. La présence des outils, des modèles et des licences à côté est UNVERIFIED.
- **Inconnu** : restaurer un film et refaire une scène ailleurs ; retrouver un film par sujet hors du sommaire de l'atelier ; l'état de sauvegarde actuel des 50 vidéos en brouillon, que `copier_approuves.py` ignore par conception (`E/film-chain/README.md:42`).
- **Scénario discriminant** : sur le MacBook Pro, dans un dossier neuf, restaurer un film depuis la copie et Git, refaire une phrase, rendre un brouillon. Noter tout fichier ou outil manquant.

### K. Coût et capacité : UNVERIFIED

Mesures existantes, à ne pas extrapoler :

| Mesure | Valeur | Source |
|---|---|---|
| Film de 54 s, du « ok » au film gardé | environ 13 minutes, calcul compris, une reprise | `E/ff47-film-fenetres-modales/REPORT.md:36` |
| Visionnage et écoute de ce film | non mesuré | même fichier, `:37` |
| Rendu d'un film de 66 s | 70 s, 16,4 Go temporaires estimés | `E/ff59-film-fenetres-modales-recap/REPORT.md:20-21` |
| Animation muette de 16 s | 15 minutes, trois séries de retouches | `E/ff59-essai-motion-design/RAPPORT.md:19-21` |
| Phrase avec la voix d'Alex | environ 9 s de calcul | `E/film-chain/README.md:189` |

- **Hors ligne** : une fois installés, les trois moteurs de voix et le rendu sont prévus pour tourner sans réseau (`E/film-chain/README.md:11`, `:122`, `:163` et `:187`). L'installation et le premier téléchargement le demandent.
- **Coûts en argent** : aucun montant relevé dans les documents cités. Le coût des images du film Opquast, générées par Codex, et celui des agents ne sont pas mesurés.
- **Volume soutenable** : UNVERIFIED. Les 38 capsules d'une série ne donnent ni temps humain complet, ni mesure d'écoute. Ne rien en déduire pour un rythme mensuel.
- **Scénario discriminant** : relever pour chaque pilote temps humain, temps machine, mémoire, disque et corrections.

### L. Angles morts par métier : UNVERIFIED

| Besoin | Ce que le socle sait faire | Statut du besoin |
|---|---|---|
| Application native, VoiceOver à l'écran | Montrer des images fixes prises ailleurs, comme pour Outlook (`E/essai-builder-commun/film-unique-fabrication.md:44`) ; ne filmer qu'une page locale (`E/essai-builder-commun/README.md:84`) | LACUNE_CONFIRMÉE, sans demande |
| Caméra réelle | Assembler des vidéos existantes | UNVERIFIED |
| Autre langue, doublage | Un essai de transcription, traduction et sous-titres en anglais et français, resté partiel, sans doublage sonore (`E/ff11-real-rush-corpus/BILINGUAL-QA-2026-11-23.md:36`) | UNVERIFIED |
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

Aucun n'est exécuté. Les thèmes cités sont des options ; Alex choisit. Restent attendus, selon les critères de l'issue : la validation des critères par Alex, un pilote mené de bout en bout, son bilan mesuré, la décision humaine qui suit et la lecture de ce rapport avec VoiceOver.

**Mesures communes.** Pour chaque tâche : réussie seul, réussie avec aide, ou non réussie ; temps ; erreurs ; aides visuelles.

Tâches : comprendre le plan ; trouver une alerte et écouter le passage ; corriger une phrase, puis annuler ; savoir où en est un rendu et s'il a réussi ; arrêter, puis reprendre au bon endroit avec les décisions déjà prises.

Relever aussi : temps humain et temps machine, disque et mémoire, nombre de corrections, incidents. Rapporter séparément recette technique et avis humain. NVDA seulement si l'environnement est disponible et le cas pertinent.

**Livrables communs** : brief, storyboard, sources et autorisations, MP4, SRT, VTT, transcription, rapport de recette, relecture humaine, rétrospective. Tout reste `DRAFT`.

### P-A. Démonstration AY11 (W1, W2, W3)

- **Brief** : montrer une seule fonction d'AY11 et son résultat réel, sur une page fictive.
- **Option recommandée** : consulter dans le tableau de bord local le résultat d'une collecte faite sur une page synthétique. La chaîne sait filmer une page web locale. Que celle d'AY11 convienne est une hypothèse : AY11 n'a pas été lancé pour cette étude.
- **Option à écarter pour l'instant** : filmer le terminal. La chaîne ne le fait pas.
- **Discours à tenir** : AY11 produit un préaudit, ni audit RGAA, ni conformité, ni décision (garde-fous du skill local `ay11-pre-audit`). Le film ne doit pas dire autre chose.
- **Sources et autorisations à obtenir** : fonction choisie, version exacte d'AY11, page synthétique, droit de montrer l'interface. Aucun site tiers.
- **Précaution** : vérifier d'abord si le tableau de bord enregistre des données pendant le parcours choisi. Ce point est UNVERIFIED. Si c'est le cas, la règle de la chaîne s'applique : restaurer une copie connue avant chaque prise, ou ne pas filmer (`E/film-chain/README.md:262`). Ne jamais simuler une validation humaine.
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
2. **P-A**, quand #126 est vérifié, le thème choisi, la commande hors ligne de HyperFrames 0.8.33 rétablie et la place disque relevée le jour même, puis comparée à l'estimation du rendu.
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

1. Licence de chaque modèle, adaptateur et média vérifiée pour l'usage prévu. Selon le commentaire, MiniMax-H3 et ses dérivés sont à écarter : leur licence exclut l'Union européenne.
2. Disque et mémoire mesurés avant toute installation. Avant chaque chargement, lire l'estimation de `plan_load` : mémoire, chargements et évictions prévus. Aucun modèle en service déchargé, aucun téléchargement sans décision.
3. Service joignable seulement depuis le Mac lui-même, sans accès cloud ni exposition au réseau. Outils inutiles à l'essai désactivés, aucun identifiant de publication. Vérifier ce confinement par un essai d'accès depuis une autre machine, qui doit échouer.
4. Critères et tolérances fixés avant le premier essai.
5. Provenance complète : version de l'outil, modèle, révision, quantification, prompt s'il n'est pas sensible, réglages, graine, source, empreinte SHA-256 du résultat. Récupérer le fichier en local : un lien temporaire n'est pas une référence. Une graine ne garantit pas le même résultat.
6. Une trace en texte par opération, lisible avec VoiceOver : identifiant de tâche, demande, état réel, progression, résultat ou erreur. Après une perte de réponse, retrouver la tâche par son identifiant avant toute relance.
7. Recette existante sur le film monté, puis avis d'une personne. Une image générée n'est jamais présentée comme une capture.

Échecs à tester : réponse vide, délai dépassé, annulation, perte de réponse, fichier déjà présent. Un appel au résultat incertain se vérifie avant d'être relancé (`E/film-chain/README.md:264`).

**Bénéfice comparé au coût.** Pour chaque apport et pour le chemin existant, relever temps humain et machine, mémoire, disque, corrections, aides visuelles, refus, erreurs et temps de reprise. Ajouter le coût d'exploitation : installation, mises à jour, place des modèles.

Verdict séparé pour chaque apport. Ne le garder que si le gain pour la production et l'autonomie est observé et dépasse ce coût. Arrêt immédiat si la licence, la place ou l'isolement n'est pas établi.

### 4.2 Série à partir d'un exemplaire validé

**Ce qui existe déjà.** Trois capsules pilotes ont précédé les 38 autres (`E/essai-builder-composants/serie/README.md:3`). Leur recette du 3 décembre classe la revue éditoriale UNVERIFIED (`E/essai-builder-composants/RECETTE.md:18`), et celle des 38 suivantes porte la même date (`serie/Catalogue/RECETTE.md:3`). Aucune écoute préalable n'est donc documentée ; cela ne prouve pas qu'elle n'a pas eu lieu. Le précédent des 26 podcasts sans annonce concerne l'audio (`E/film-chain/README.md:219`).

**Deux limites du script propre à cette série**, `serie/fabriquer.py`, hors chaîne commune :

- Une erreur sur un épisode n'arrête pas les autres (lignes 107 à 111). Rien ne distingue une erreur locale d'un défaut commun.
- La reprise se fie à un fichier marqueur vide (lignes 84 et 89). Essai sur une copie jetable : 38 marqueurs, aucun MP4, code de sortie 0 et aucun message (annexe, commande 6). La livraison, elle, recalcule l'empreinte de chaque MP4 (`serie/livrer.py:49`).

**Protocole pour un lot de trois brouillons autorisés :**

1. Écrire le périmètre : trois titres, points communs, différences. Choisir l'exemplaire qui contient ouverture, sigle, nombre, transition et fin.
2. Le produire seul, passer la recette, le faire écouter en entier.
3. Attendre une décision explicite. Silence ou refus : rien ne part.
4. Figer le modèle éditorial et son numéro de version, la voix et ses réglages (#134), le lexique, l'ouverture et la fin, les sous-titres attendus. Garder la preuve de l'accord : question posée, réponse, date, version du modèle et empreinte de l'exemplaire. Si un élément change, lister les épisodes touchés et redemander l'accord.
5. Produire les deux autres, avec un état lisible par épisode : à faire, en cours, refusé, à relire. La progression se suit au clavier avec VoiceOver (#128). Chaque erreur dit en texte l'épisode, l'étape, la cause, sa portée (cet épisode ou tout le lot) et la suite possible. Un défaut commun suspend le lot.
6. À la reprise, recalculer les empreintes avant de décider ce qui manque.
7. Garder une recette, une revue et une décision de diffusion par épisode.

| Cas à tester | Résultat attendu |
|---|---|
| Lot sain | Trois brouillons, un seul accord de série, trois revues |
| Ouverture omise sur l'exemplaire | Refus à l'écoute, aucun autre épisode lancé |
| Erreur propre au deuxième épisode | Cet épisode est refusé, les autres restent valides |
| Lexique commun modifié | Lot suspendu, épisodes touchés nommés, nouvel accord |
| Arrêt après l'écriture d'un fichier, avant sa confirmation | Fichier vérifié par empreinte, ni doublon ni écrasement |
| Chacune des erreurs ci-dessus, écran masqué | La personne retrouve l'épisode, la cause et la suite au clavier, avec VoiceOver |

**Mesures** : temps humain, temps machine, rendus évités, erreurs propagées, interventions, aides visuelles. **Dépendances** : #126, #127, #128, #133, #134. Ce protocole n'a pas été essayé : son intérêt pour la vidéo est UNVERIFIED. Le verdict est à consigner dans #130 avant toute idée d'outil.

## 5. Décisions qui appartiennent à Alex

Répondre par le numéro et la lettre. La recommandation est une proposition.

1. **Quand lancer le premier pilote ?** A, après vérification de #126, recommandé. B, plus tard, à une date à fixer.
2. **Qui mesure l'autonomie avec VoiceOver ?** A, Alex seul, recommandé pour P-A. B, Alex et une autre personne. C, reporter : l'entrée A reste alors UNVERIFIED.
3. **Les critères par genre de l'entrée B conviennent-ils ?** A, oui. B, oui avec corrections. C, non.
4. **Les 50 vidéos en brouillon sur YouTube avaient-elles ton accord ?** A, oui : l'écrire avec sa date. B, non : décider de leur sort séparément. C, je ne sais plus : relire les échanges.
5. **Faut-il séparer techniquement publication et rendu ?** A, garder la règle écrite. B, demander une étude courte, recommandé avant tout envoi automatisé.
6. **Que faire d'un brief incomplet ?** A, toujours bloquer. B, poser une question puis bloquer sans réponse, recommandé. C, continuer en brouillon en marquant le manque.
7. **Quelle voix pour P-A ?** A, Kokoro. B, Libra-TTS. C, la tienne, sur le Mac Studio seulement.
8. **Quand tester restauration et reprise sur le MacBook Pro ?** A, pendant le bilan de P-A, recommandé. B, avant P-A. C, plus tard.
9. **Si la place manque au relevé fait avant un rendu, comment en libérer ?** A, demander une liste de fichiers avec leur taille, recommandé. B, le faire toi-même. C, rendre sur le MacBook Pro, après contrôle de sa place.
10. **Quel sujet pour P-A ?** A, consultation d'un résultat dans le tableau de bord, recommandé. B, une autre fonction, à nommer.
11. **Quelle règle pour P-B ?** A, RGAA. B, Opquast. C, DSFR. Nommer ensuite la règle.
12. **Quel matériau pour P-C ?** A, un exercice original. B, un matériau que tu fournis et autorises. C, pas de P-C pour l'instant. Préciser si un court rush existe.
13. **Quels compléments essayer ?** A, aucun avant le bilan de P-A, recommandé. B, le lot de trois brouillons. C, le fournisseur local. D, les deux.
14. **Rétablir la commande hors ligne de HyperFrames 0.8.33 sur le Mac Studio ?** A, oui, juste avant le premier rendu, recommandé : une commande avec le réseau, déjà écrite dans `E/film-chain/README.md:281`. B, rendre sur le MacBook Pro, après y avoir vérifié la même commande. C, pas maintenant : aucun rendu par la chaîne sur le Mac Studio d'ici là.

## 6. Ce qui reste non vérifié

- Aucun essai avec VoiceOver ou NVDA, aucune écoute, aucun rendu, aucune recette ni suite de tests rejoués. Les résultats de tests cités sont ceux du dépôt.
- AY11, Pupitro et IANN n'ont pas été lancés. Leur capacité à alimenter un film est une hypothèse. L'enregistrement de données par le tableau de bord d'AY11 est à vérifier avant P-A.
- YouTube, licences, versions et pages externes : non consultés. Ce que le rapport dit des vidéos vient de `REPRISE.md` ; leur état actuel en ligne est UNVERIFIED.
- W3 avec données, W4 avec personnages animés, W5 sur rush réel et W6 restent UNVERIFIED.
- Données personnelles dans le son, notifications et arrière-plan des films non inspectés, procédure de retrait d'un film en ligne : UNVERIFIED ou à décider (entrée D).
- Chemin habituel du garde pour une première référence incomplète, acceptation d'une mauvaise voix audible par la recette complète : UNVERIFIED (entrées C et H).
- Restauration complète, retour arrière sur un vrai film, coûts en argent et volume soutenable : UNVERIFIED (entrées I, J et K).
- Parcours autonome de l'auteur (A) : identifier une cible et demander une clarification pendant le parcours, à ajouter aux tâches mesurées : attendu.
- Réutilisation (F) : inventaire pour le storyboard, l'habillage, les diagrammes et l'export : UNVERIFIED.
- Formats (G) : format carré, autres tailles et codecs : UNVERIFIED.
- Son (H) : mesure des niveaux et concordance entre parole et sous-titres, à ajouter au protocole : attendu.
- Restauration (J) : durée, espace nécessaire et présence des témoins, à relever pendant l'essai : attendu.
- Unsloth : catalogue, compatibilité avec Apple Silicon, échec de génération, sources intactes, puis cadence, découpage et repères sur le MP4 final : UNVERIFIED.
- Série : historique durable par épisode et relance des seuls éléments manquants ou invalidés, à préciser dans le protocole : attendu.
- Validation par Alex de la situation de référence et des critères, pilote complet, bilan mesuré, décision sur la feuille de route, lecture de ce rapport avec VoiceOver : attendus.

## Annexe. Commandes de preuve

Depuis la racine du dépôt, avec `bash` et Python 3.12. Lecture seule, sauf les commandes 6 et 7, qui écrivent dans un dossier temporaire puis le suppriment. Toutes ont été rejouées le 1er janvier 2027 sous cette forme.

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
# 4. Domaines des adresses dans les journaux de capture : six adresses
git grep -h -o -E "@[A-Za-z0-9-]+(\.[A-Za-z]+)+" b97335c -- '*capture-events.json' | sort | uniq -c
# 5. Scripts de capture hors capsules : 31, de 90 à 184 lignes, médiane 122 ; puis 26
(
  cd experiments/2026-11-23-macbook-pro
  ls essai-builder-*/capture.cjs | grep -v composants | xargs wc -l
  grep -l "gestes.cjs" essai-builder-*/capture.cjs | grep -v composants | wc -l
)
# 6. Reprise d'un lot dont les marqueurs existent mais pas les vidéos
# Sortie : 0 MP4, 38 marqueurs, « code 0 », aucun message du script
copie=$(mktemp -d)
git archive b97335c experiments/2026-11-23-macbook-pro/{film-chain,essai-builder-commun,essai-builder-composants} | tar -x -C "$copie"
serie="$copie/experiments/2026-11-23-macbook-pro/essai-builder-composants/serie"
find "$serie" -name '*.mp4' | wc -l
for d in "$serie"/[0-9]*; do mkdir -p "$d/local"; touch "$d/local/pret" "$d/local/recette-ok"; done
find "$serie" -name recette-ok | wc -l
python3 -B "$serie/fabriquer.py"; echo "code $?"
rm -rf "$copie"
# 7. Valeur chiffrée dans la page, puis voix et vitesse du rapport
essai=$(mktemp -d)
git archive b97335c experiments/2026-11-23-macbook-pro/{film-chain,essai-builder-composer} | tar -x -C "$essai"
(
  cd "$essai/experiments/2026-11-23-macbook-pro"
  python3 -B - <<'PY'
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, "film-chain")
import check_manifest, narration_paths
film = Path("essai-builder-composer")
fiche = json.loads((film / "provenance-manifest.json").read_text())
def verdict():
    return next(r for r in check_manifest.check_data(fiche, film) if r["check"] == "results")["status"]
print("7 sur 9 :", verdict())
result = next(s for s in fiche["scenes"] if s["scene_id"] == "ajouter")["result"]
result["expected"] = result["expected"].replace("7 sur 9", "8 sur 9")
print("8 sur 9 :", verdict())
voix = Path("voix")
voix.mkdir()
(voix / "a.wav").write_bytes(b"son")
mini = {"film": {}, "scenes": [{"narration": {"text": "Un.", "audio_ref": "a.wav"}}]}
(voix / "provenance-manifest.json").write_text(json.dumps(mini))
clip = {"audio_ref": "a.wav", "text": "Un.", "sha256": hashlib.sha256(b"son").hexdigest()}
(voix / narration_paths.REPORT).write_text(json.dumps({"voice": "B", "speed": 1.3, "clips": [clip]}))
print("compare :", narration_paths.compare(voix, mini))
try:
    narration_paths.to_say(voix, {"voice": "A", "speed": 1}, redo=True)
except ValueError as refus:
    print("to_say :", refus)
PY
)
rm -rf "$essai"
# 8. Moteur de rendu hors ligne : ENOTCACHED, code 1, le 1er janvier 2027 à 14 h 10
npx --offline --yes hyperframes@0.8.33 --version; echo "code $?"
```

Sortie de la commande 7 :

```text
7 sur 9 : PASS
8 sur 9 : FAIL
compare : ([], [])
to_say : autre_voix_ou_reglage:speed
```

Espace disque : `df -h ~`, 8,4 Gio libres au premier relevé du 1er janvier 2027, 32 Gio à 14 h 10. Chaque valeur vaut pour son instant ; la première ne peut plus être revérifiée. État des issues : `gh issue view NUMERO --json state,comments,assignees`, en lecture seule.

## Relecture indépendante

- **Deux relectures le 1er janvier 2027**, par Codex, code contrôlé à la révision `b97335c`. Verdict FAIL les deux fois. Les classements principaux qu'elles n'ont pas contestés ont été jugés défendables dans leur périmètre ; aucune ne s'est prononcée sur le rapport dans son ensemble.
- **Seconde relecture** : les affirmations relevées sont corrigées ou retirées dans cette version ; les exigences manquantes sont inscrites dans la partie 6, sans être traitées. Vérification de clôture par Codex, bornée à ces points : aucun point ouvert ; une formulation inexacte de cette section, corrigée depuis sans nouvelle relecture.
