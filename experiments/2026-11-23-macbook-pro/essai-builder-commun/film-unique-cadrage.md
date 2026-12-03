# Cadrage d'un film unique : créer une newsletter de bout en bout

Passe « connus et inconnus » (PDG) du 30 novembre 2026, faite par un agent distinct en lecture seule, sur le builder à `79533cd` et les 31 films de la série. Ce document sert à décider du film unique avant d'en écrire le storyboard.

## Ce que le code du builder dit des termes de la demande

- **Composants.** Le catalogue compte 52 composants en 9 familles (`reference/catalogue.json`). Il n'existe pas de distinction « par défaut » et « personnalisé » : la newsletter vide a 6 blocs (`app/source/model.js`, l. 182) et les points de départ n'emploient que 11 composants distincts (`library-actions.js`, l. 13). Les autres sont 41, accessibles par « Ajouter un composant ».
- **Points de départ.** 4 exemples (`examples.js`, l. 8 à 36), mais 3 plans dans la liste « Point de départ » (`shell.html`, l. 17) : la revue de presse n'existe qu'en exemple.
- **Options de contribution.** Ce n'est pas une fonction de l'interface. Le terme désigne le skill `newsletter-contribution`, destiné à un agent IA (« Pour l'équipe technique », README l. 61). Son résultat rejoint l'utilisateur par « Importer du JSON », qui n'a pas de film. Dans l'interface, « contribution » n'apparaît que dans les composants « Appel à contribution » (n° 32 et 33).

## Couverture du parcours par les films existants

Ouvrir en ligne ou en portable, partir d'un exemple ou d'un plan, nommer, remplir, ajouter et organiser les blocs, relire, vérifier et copier, sauvegarder : chaque étape a au moins un film. Aucun geste filmé n'est devenu obsolète entre `8442667` et `79533cd` : seul `render.js` change, pour le HTML copié.

Sans film : le geste réel du collage, l'envoi de test, Gmail et Mélissa, l'import JSON, le téléphone.

## Défaut trouvé dans le film Outlook classique

La capture de l'Outlook classique vient du commit `29481ca` (branche `docs/captures-revue-2026-11-26`, absente de `main`), antérieur au correctif #259 (« courriel centré », `79533cd`). Elle montre un léger décrochement entre l'en-tête et le corps, et un petit carré vide en haut à droite. La phrase « le même cadre continu, centré » n'est donc pas prouvée par l'image. Aucune capture postérieure au #259 n'est dans `main`.

## Manques pour l'autonomie, par gravité

1. Bloquant : collage réel et envoi de test jamais montrés.
2. Bloquant : les deux films Outlook ne sont pas approuvés, et la capture classique est antérieure au #259.
3. Élevé : plan et exemple portent les mêmes noms, et la liste « Point de départ » est invisible à l'image.
4. Élevé : le piège du presse-papiers n'est dit que dans le film classique.
5. Moyen : ni Gmail, ni Mélissa, ni import JSON.
6. Moyen : second pointeur dans onze des dix-sept premiers films, navigateur en anglais dans cinq.

## Faisabilité

Un film qui suit le parcours durerait environ 8 à 10 minutes (environ 45 s par étape ; la prise en main annonce cinq minutes de lecture). La chaîne ne peut pas montrer Outlook et Windows en mouvement, la liste « Point de départ », le sélecteur de fichier, le double-clic dans le Finder, le bouton d'installation, ni l'envoi et la réception.

## Non lu

`docs/protocole-test-206.md` (ce que ratent de vrais utilisateurs), `app/snum/`, et le contenu image des vidéos.
