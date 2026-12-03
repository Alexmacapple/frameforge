# Fabrication du film unique

Tournage du 30 novembre 2026, sur le Mac Studio, d'après [storyboard-film-unique.md](storyboard-film-unique.md), version 10, et le mandat [goal-film-final.md](goal-film-final.md). Statut : brouillon, en attente de l'écoute et de l'approbation d'Alex. Rien n'est publié ni commité.

## Ce qui est produit

Le film est fait de quatre parties, chacune capturée d'un seul tenant et gardée par sa propre fiche. Une copie assemblée sert à regarder l'ensemble.

| Partie | Chapitres et scènes | Durée | Agrandissement | État |
|---|---|---|---|---|
| `film-unique-partie1` | 1 à 4, scènes 1 à 23 | 3 min 31 s | 1,2 | brouillon témoin ; rendu gardé refusé deux fois |
| `film-unique-partie2` | 5, scènes 24 à 33 | 1 min 34 s | 1,2 | figée |
| `film-unique-partie3` | 6, scènes 34 à 47 | 2 min 19 s | 1 | figée |
| `film-unique-partie4` | 7 à 9, scènes 48 à 83 | 5 min 13 s | 1,2 | brouillon témoin ; la première version a vu son rendu gardé refusé une fois, la seconde (voix de la scène 68 corrigée) n'a pas encore été rendue sous garde |

- Durée totale : 12 min 37 s (757,0 s, mesurés sur la copie assemblée). Le premier test reçu est montré à 4 min 50 s.
- Copie assemblée : `film-unique-assemblage/film-unique.mp4` (H.264 1920 × 1080, AAC 48 kHz, décodée d'un bout à l'autre sans erreur), avec `chapitres.vtt` (neuf chapitres), `sous-titres.vtt` et `assemblage.json`. Produite par `assembler_film_unique.py`, qui prend le film figé quand il existe, sinon le brouillon témoin. Ce n'est pas un film gardé par la chaîne.
- Planche test du chapitre 2 : `film-unique-ch2-exemple`, figée (deux rendus gardés identiques au témoin).

Empreintes SHA-256, seize premiers caractères :

- partie 1, brouillon témoin : `385803a9d28ded46` ;
- partie 2, film figé et témoin : `c66cea2358329dac` ;
- partie 3, film figé et témoin : `dc830528ee391ff3` ;
- partie 4, brouillon témoin : `86bb36f5f2cc35a8` (la version précédente, `a4411b9e1d26756d`, est rangée dans `media/version-1/`) ;
- copie assemblée : `d353ef2f6b04d9c0` (la précédente est rangée dans `film-unique-assemblage/version-1/`) ;
- planche test du chapitre 2 : `f6e0b39d05c80593`.

## Contrôles passés

- `check_manifest.py` : aucun FAIL sur les quatre fiches. Il ne reste que les points ouverts déclarés (`UNVERIFIED`), dont l'écoute.
- Chaque capture rend un journal où chaque scène a son résultat observé, égal à la valeur attendue de la fiche, et daté dans le sous-titre de sa phrase. Les messages et les fenêtres qu'une scène montre sont contrôlés dans le cadre réellement visible, celui de l'agrandissement retenu.
- Contrôle de composition de HyperFrames (lisibilité et débordement des sous-titres) : passé pour les quatre parties, avant chaque rendu témoin.
- Planches contact relues pour chaque partie.
- Répétition stricte : `repetition/stricte-v9.cjs`, 73 contrôles sur 73, et essai négatif en échec, comme attendu.

## Comment

- **Code filmé : `cef7d83`**, le `main` publié du builder. Le storyboard visait `79533cd`, mais le builder a avancé pendant la rédaction (#263, #265). Les répétitions des versions 8 et 9 et toutes les captures sont sur `cef7d83`.
- **Voix** : Libra-TTS, voix `nina`, graine 0, ramenée à −23 LUFS, comme les films approuvés. Une resynthèse redonne les mêmes clips à l'octet : deux fois pour la partie 4, seul le clip dont le texte a changé diffère.
- **Enchaînement des parties** : les parties 3 et 4 partent d'un état de navigateur préparé hors film (`preparer-etat.cjs`, qui rejoue la partie 1 avec les valeurs du storyboard). L'état est chargé par `FF_CAPTURE_STATE`, ajouté à `film-chain/capture_lib.cjs`, avec son test (`test_capture_lib.py`, 13 tests passés avec le vrai Playwright). Le nom et l'empreinte de l'état figurent au journal de capture.
- **Cartons** : le titre d'ouverture de chaque partie est le carton de son premier chapitre. Les cartons des autres chapitres (2, 3, 4, 8, 9) et ceux des scènes 23 et 82 sont affichés par le script de capture au-dessus de la page (`film-unique-gestes.cjs`) ; la fiche le déclare.
- **Agrandissement** : 1,2 plutôt que 1,5, pour que les fenêtres modales de l'atelier tiennent entières au-dessus des sous-titres. Partie 3 à 1, car la fenêtre de restauration occupe presque toute la largeur de l'écran.
- **Chapitre 5** : captures faites dans la VM `pac-windows` du Mac Studio, montrées dans une page locale filmée (`film-unique-partie2/outlook.html`). Données du compte masquées par `preparer_captures.py`. Le pilotage de Windows est passé par un relais PowerShell lancé dans la session de l'utilisateur, avec une garde sur la fenêtre au premier plan et sur le point visé. Ce relais a été retiré en fin de tournage.

## Écarts et limites

- **Reproductibilité des parties 1 et 4** : non vérifiée. Le garde refuse leur rendu (`film_output_packets_changed`), comme pour le film « Télécharger le HTML » : des paquets audio diffèrent d'un rendu à l'autre. Les films longs à beaucoup de clips y sont plus exposés. Deux voies, à décider par Alex : relancer les rendus jusqu'à obtenir le témoin, ou faire évoluer le garde pour comparer le son décodé plutôt que les paquets (un développement de la chaîne, par PR).
- **Brouillon de l'autre session dans la VM** : la fenêtre « Essai soulignement - B » de l'Outlook classique est restée ouverte et n'a pas été modifiée. Pendant la mise au point, un clic de mise au premier plan est tombé une fois dans ce brouillon, sans saisie ; la garde a été renforcée aussitôt.
- **Envois réels** : deux messages de test, envoyés de l'adresse du compte vers elle-même, à 23 h 09 et 23 h 15. La boîte de réception contient un avertissement d'Outlook.com, du 28 novembre, sur une limite quotidienne d'envoi.
- **Images de la VM** : cadres de surlignage de NVDA sur certaines captures, et filigrane « Activer Windows » ; les bandeaux le disent.
- **Scène 30** : le message « Coller malgré tout » n'est pas capturé ; le bandeau le dit.
- **Réglage du nouvel Outlook** : déjà sur « Conserver la mise en forme source » ; montré, pas modifié.
- **Chapitres** : `chapitres.vtt` accompagne la copie assemblée, mais la chaîne ne sait pas encore produire de repères de chapitres dans un film gardé.
- **Non fait** : l'écoute et l'approbation d'Alex, l'essai avec un débutant, toute publication, tout commit ou PR.
