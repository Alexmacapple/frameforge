# Tutoriels vidéo de l'atelier de courriels DSFR

Série d'essai de quatorze films courts sur l'atelier de courriels du dépôt public `builder-mail-dsfr`. Cette page est le sommaire de la série : l'ordre de visionnage, le sujet de chaque film, la section du guide de l'atelier qu'il illustre, et ce qui reste sans film.

Statut : essai. Aucun film n'est approuvé pour diffusion (`PUBLICATION-POLICY.md`). Les fiches sont en `DRAFT`.

## Les films, dans l'ordre de visionnage

Chaque film a son dossier à côté de celui-ci. Le film est dans `media/`, la transcription dans `transcript.txt`, les sous-titres dans `captions.srt` et `captions.vtt`.

### Découvrir

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 1 | Présentation de l'atelier | `essai-builder-introduction` | 47 s | figé | README, « Bon à savoir » |
| 2 | Ouvrir l'atelier : en ligne ou en fichier | `essai-builder-ouvrir` | 53 s | brouillon | README, « Deux façons de l'ouvrir » ; guide d'utilisation, « Variante web et mises à jour » |

### Créer une newsletter

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 3 | Partir d'un exemple, le remplir | `essai-builder-premiere-newsletter` | 54 s | figé | Prise en main, sections 1 à 4 |
| 4 | Choisir son plan, ajouter un composant | `essai-builder-composer` | 51 s | figé | Guide d'utilisation, « Composer », points 1 et 4 |
| 5 | Le catalogue des composants | `essai-builder-catalogue` | 53 s | brouillon | Guide d'utilisation, « Composer », point 4 |
| 6 | Organiser les blocs | `essai-builder-organiser` | 41 s | figé | Prise en main, section 3 ; guide d'utilisation, « Composer », point 4 |
| 7 | Ajouter une image à un article | `essai-builder-images` | 50 s | figé | Guide d'utilisation, « Images et identité du service » |
| 8 | Lien source et pré-en-tête | `essai-builder-liens` | 46 s | figé | Guide d'utilisation, « Composer » et « Récupérer le courriel » |

### Réutiliser

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 9 | L'identité de service | `essai-builder-identite` | 43 s | figé | Guide d'utilisation, « Images et identité du service » |
| 10 | Mes modèles | `essai-builder-modeles` | 35 s | figé | Guide d'utilisation, « Modèles et sauvegarde » |

### Envoyer

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 11 | Vérifier, corriger, copier | `essai-builder-copier-envoyer` | 46 s | figé | Prise en main, section 5 ; guide d'utilisation, « Récupérer le courriel » |

### Retrouver et protéger son travail

| N° | Film | Dossier | Durée | État | Section du guide de l'atelier |
|---|---|---|---|---|---|
| 12 | Retrouver et gérer ses newsletters | `essai-builder-gerer` | 43 s | figé | Guide d'utilisation, « Gérer Mes newsletters » |
| 13 | Garder une copie de sauvegarde | `essai-builder-sauvegarde` | 50 s | figé | Prise en main, « Ne pas perdre votre travail » |
| 14 | Retrouver ses newsletters depuis une sauvegarde | `essai-builder-restaurer` | 42 s | brouillon | Guide d'utilisation, « Modèles et sauvegarde » |

Durée totale : 10 min 54 s. « Figé » : deux rendus gardés successifs redonnent le même fichier et la fiche porte son empreinte. « Brouillon » : seul le brouillon témoin existe (`media/<film>-draft.mp4`), à regarder avant le rendu gardé.

## Ce qui reste sans film

- **Le collage dans la messagerie et l'envoi de test.** Le film 11 le dit sans le montrer. La chaîne ne filme qu'une page locale, et le rendu dans Outlook et Mélissa était en cours de qualification dans le dépôt du builder le 28 novembre 2026.
- **L'installation proprement dite.** Le navigateur de capture ne propose pas le bouton d'installation : le film 2 montre le texte de repli de l'atelier.
- **Le courriel trop lourd.** Le message ne se déclenche pas avec l'image de l'essai (5 Kio une fois réduite).
- **L'image depuis une adresse en ligne, « Télécharger le HTML », « Tout effacer », l'usage au clavier**, et les contrôles de lien autres que les contenus d'exemple.
- **Erreurs et récupération, plusieurs fenêtres, import JSON, page SNUM** : laissés au guide écrit.

## Ce que les films ne montrent pas comme le ferait un utilisateur

Ces limites sont déclarées dans la fiche de chaque film (`open_checks`) et en tête de son `capture.cjs`.

- **Préparatifs avant la première phrase.** La plupart des films partent d'une newsletter déjà créée ou importée par le script, sans geste du pointeur.
- **Listes déroulantes natives et sélecteur de fichier.** Ils ne s'affichent pas dans le navigateur de capture : le pointeur va sur le champ et le script y pose la valeur ou le fichier.
- **Gestes montrés au pointeur sans être exécutés** : « Supprimer », « Retirer l'image », la source d'image en ligne.
- **Fenêtres de confirmation.** Certaines sont validées entre deux phrases, quand aucun sous-titre ne couvre leur bouton.

## Écarts entre les films

- **Agrandissement.** 1,5 pour la plupart ; 1,25 quand une fenêtre de confirmation doit tenir à l'image ; 1,1 pour le film 13, dont la section est en fin de page ; aucun pour le film 14, dont la fenêtre de confirmation fait 1 882 px de large dans l'atelier.
- **Navigateur de capture.** Les films 1, 3, 4, 6 et 11 sont tournés avec le navigateur allégé, en anglais : « Choose File » apparaît brièvement dans deux d'entre eux. Les autres sont tournés avec `FF_CAPTURE_LANG=fr-FR`.
- **Version de l'atelier.** Atelier portable au commit `8442667` du builder pour tous les films, sauf le film 2, tourné sur la version web et l'atelier portable du commit `290b965`.
- **Machine.** Tous les films sont rendus sur le Mac Studio (macOS 27.0). D'après le ticket 67, le MacBook Pro ne les redonnera pas à l'identique.

## Fichiers communs

- `gestes.cjs` : la façon de défiler, de viser et de cliquer, partagée par les captures écrites après les cinq premiers films.
- `illustration.py` : dessine `illustration-permanence.png`, l'image fictive chargée dans le film 7. Le fichier PNG n'est pas versionné ; il se régénère à l'identique.

## Refaire un film

Ordre des étapes et pièges : `film-chain/README.md`, « Fabriquer un film neuf ». Les captures écrites avec `gestes.cjs` se lancent avec `FF_PLAYWRIGHT` (chemin du module Playwright) et `FF_CAPTURE_LANG=fr-FR`.
