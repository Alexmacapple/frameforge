# Tutoriels vidéo de l'atelier de courriels DSFR

Série d'essai de dix-sept films courts sur l'atelier de courriels du dépôt public `builder-mail-dsfr`. Cette page est le sommaire de la série : l'ordre de visionnage, le sujet de chaque film, la section du guide de l'atelier qu'il illustre, et ce qui reste sans film.

Statut : essai. Les dix-sept films sont approuvés par Alex le 28 novembre 2026, image et voix, dans leur version figée (`EDITORIAL-APPROVAL.md` dans chaque dossier, fiches en `REVIEWED`). Aucun n'est autorisé à la diffusion (`PUBLICATION-POLICY.md`).

## Les films, dans l'ordre de visionnage

Chaque film a son dossier à côté de celui-ci. Le film est dans `media/`, la transcription dans `transcript.txt`, les sous-titres dans `captions.srt` et `captions.vtt`.

### Découvrir

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 1 | Présentation de l'atelier | `essai-builder-introduction` | 47 s | figé | README, « Bon à savoir » |
| 2 | Ouvrir l'atelier : en ligne ou en fichier | `essai-builder-ouvrir` | 53 s | figé | README, « Deux façons de l'ouvrir » ; guide d'utilisation, « Variante web et mises à jour » |
| 3 | Deux versions : choisir, et emporter ses newsletters | `essai-builder-versions` | 54 s | figé | README, « Ne pas perdre votre travail », dernier point ; guide d'utilisation, « Variante web et mises à jour » |

### Créer une newsletter

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 4 | Partir d'un exemple, le remplir | `essai-builder-premiere-newsletter` | 54 s | figé | Prise en main, sections 1 à 4 |
| 5 | Choisir son plan, ajouter un composant | `essai-builder-composer` | 51 s | figé | Guide d'utilisation, « Composer », points 1 et 4 |
| 6 | Le catalogue des composants | `essai-builder-catalogue` | 53 s | figé | Guide d'utilisation, « Composer », point 4 |
| 7 | Organiser les blocs | `essai-builder-organiser` | 41 s | figé | Prise en main, section 3 ; guide d'utilisation, « Composer », point 4 |
| 8 | Ajouter une image à un article | `essai-builder-images` | 50 s | figé | Guide d'utilisation, « Images et identité du service » |
| 9 | Lien source et pré-en-tête | `essai-builder-liens` | 46 s | figé | Guide d'utilisation, « Composer » et « Récupérer le courriel » |
| 10 | Utiliser l'atelier au clavier | `essai-builder-clavier` | 38 s | figé | Guide d'utilisation, « Composer », points 4 et suivants |

### Réutiliser

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 11 | L'identité de service | `essai-builder-identite` | 43 s | figé | Guide d'utilisation, « Images et identité du service » |
| 12 | Mes modèles | `essai-builder-modeles` | 35 s | figé | Guide d'utilisation, « Modèles et sauvegarde » |

### Envoyer

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 13 | Vérifier, corriger, copier | `essai-builder-copier-envoyer` | 46 s | figé | Prise en main, section 5 ; guide d'utilisation, « Récupérer le courriel » |
| 14 | Un courriel trop lourd : le repérer, l'alléger | `essai-builder-poids` | 53 s | figé | Guide d'utilisation, « Récupérer le courriel », paragraphes sur le poids |

### Retrouver et protéger son travail

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 15 | Retrouver et gérer ses newsletters | `essai-builder-gerer` | 43 s | figé | Guide d'utilisation, « Gérer Mes newsletters » |
| 16 | Garder une copie de sauvegarde | `essai-builder-sauvegarde` | 50 s | figé | Prise en main, « Ne pas perdre votre travail » |
| 17 | Retrouver ses newsletters depuis une sauvegarde | `essai-builder-restaurer` | 42 s | figé | Guide d'utilisation, « Modèles et sauvegarde » |

Durée totale : 13 min 19 s. « Figé » : deux rendus gardés successifs redonnent le même fichier et la fiche porte son empreinte ; le brouillon témoin reste à côté (`media/<film>-draft.mp4`).

## Ce qui reste sans film

La liste détaillée des films encore à produire, classée par utilité et appuyée sur le code du builder, est dans [videos-manquantes.md](videos-manquantes.md). En résumé :

- **Le collage dans la messagerie et l'envoi de test.** Le film 13 le dit sans le montrer. La chaîne ne filme qu'une page locale, et le rendu dans Outlook et Mélissa était en cours de qualification dans le dépôt du builder le 28 novembre 2026.
- **L'installation proprement dite et la mise à jour.** Le navigateur de capture ne propose pas le bouton d'installation, et le bandeau de mise à jour n'apparaît que lorsqu'une nouvelle version est publiée : le film 2 montre le texte de repli de l'atelier, le film 3 dit ces deux points sans les montrer.
- **L'image depuis une adresse en ligne, « Télécharger le HTML », « Tout effacer »**, et les contrôles de lien autres que les contenus d'exemple et le poids.
- **Erreurs et récupération, plusieurs fenêtres, import JSON, page SNUM** : laissés au guide écrit.

## Ce que les films ne montrent pas comme le ferait un utilisateur

Ces limites sont déclarées dans la fiche de chaque film (`open_checks`) et en tête de son `capture.cjs`.

- **Préparatifs avant la première phrase.** La plupart des films partent d'une newsletter déjà créée ou importée par le script, sans geste du pointeur.
- **Listes déroulantes natives et sélecteur de fichier.** Ils ne s'affichent pas dans le navigateur de capture : le pointeur va sur le champ et le script y pose la valeur ou le fichier.
- **Ouverture d'un fichier téléchargé.** Dans les films 2 et 3, le script ouvre l'atelier portable à la place du double-clic dans le Finder.
- **Gestes montrés au pointeur sans être exécutés** : « Supprimer », « Retirer l'image », la source d'image en ligne.
- **Fenêtres de confirmation et boutons de fin de page.** Certains sont cliqués entre deux phrases, quand aucun sous-titre ne les couvre.
- **Cadrage du film au clavier.** Dans le film 10, toutes les actions sont des frappes clavier ; seuls les défilements qui ramènent l'élément actif en haut de l'image sont faits à la molette.

## Écarts entre les films

- **Agrandissement.** 1,5 pour la plupart ; 1,25 quand une fenêtre de confirmation ou des boutons de fin de page doivent tenir à l'image ; 1,1 pour le film 16 ; aucun pour le film 17, dont la fenêtre de confirmation fait 1 882 px de large dans l'atelier (ticket 258 du builder).
- **Navigateur de capture.** Les films 1, 4, 5, 7 et 13 sont tournés avec le navigateur allégé, en anglais : « Choose File » apparaît brièvement dans deux d'entre eux. Les autres sont tournés avec `FF_CAPTURE_LANG=fr-FR`.
- **Version de l'atelier.** Atelier portable au commit `8442667` du builder pour tous les films, sauf les films 2 et 3, tournés sur la version web et l'atelier portable du commit `290b965`.
- **Machine.** Tous les films sont rendus sur le Mac Studio (macOS 27.0). D'après le ticket 67, le MacBook Pro ne les redonnera pas à l'identique.

## Fichiers communs

- `gestes.cjs` : la façon de défiler, de viser et de cliquer, partagée par les captures écrites après les cinq premiers films.
- `illustration.py` : dessine `illustration-permanence.png`, l'image fictive chargée dans le film 8.
- `photo.py` : dessine `photo-atelier.png`, l'image volontairement lourde du film 14.

Les deux images ne sont pas versionnées ; chaque script les régénère à l'identique.

## Refaire un film

Ordre des étapes et pièges : `film-chain/README.md`, « Fabriquer un film neuf ». Les captures écrites avec `gestes.cjs` se lancent avec `FF_PLAYWRIGHT` (chemin du module Playwright) et `FF_CAPTURE_LANG=fr-FR`.
