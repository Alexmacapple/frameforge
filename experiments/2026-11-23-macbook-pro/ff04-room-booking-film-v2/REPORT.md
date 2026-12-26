# Film de réservation, version 2 : troisième phrase corrigée

26 décembre 2026. Statut : **DRAFT**, en attente de l'approbation d'Alex. Aucune diffusion autorisée.

## Pourquoi

Le film approuvé le 23 novembre (`../ff04-room-booking-film/`) dit « La réservation est envoyée ». Or `booking.html` affiche un message et n'envoie rien. Alex a choisi de corriger la phrase le 26 décembre (issue #8).

- Avant : « La réservation est envoyée. Un message confirme la salle et l'option. »
- Après : « Le bouton Réserver est activé. Un message confirme la salle et l'option. »

Le film approuvé n'est pas modifié : son empreinte reste `9c834228…f543`.

## Ce qui change

- `voice3.wav` : même voix Kokoro `ff_siwis`, même vitesse 1,2 et même graine, synthèse sans réseau sur le MacBook Pro. Durée 4,225 s au lieu de 4,025 s.
- Troisième sous-titre : nouveau texte, tenu jusqu'à 13,4 s au lieu de 13,2 s.
- Page, capture, gestes et deux premières voix : copiés sans changement.

## Vérifié sur le Mac Studio

- Film : `media/room-booking.mp4`, local, SHA-256 `9ae6faf37864d142c57c5ee3a2a490af0a2382c2b45d8850b999ef403828bc07`, 15 s. Deux rendus gardés identiques à l'octet.
- `recette.py --ecouter` : aucun refus. L'écoute automatique ne signale aucun mot. Code 2, car les deux points ouverts de la fiche et l'approbation humaine manquent.
- `comparer_rendus.py --changee reservation-confirmee` : PASS. Le son des deux premières scènes est identique, leur image varie d'au plus 4 niveaux sur 255.
- Niveau de la nouvelle voix : −22,7 LUFS, contre −22,8 LUFS pour l'ancienne.

## Non vérifié

- L'écoute et le visionnage par une personne.
- La compréhension du film sans l'image, par quelqu'un qui le découvre (issue #35).
- `../ff04-habillage-v2/`, brouillon du 23 novembre, garde l'ancienne phrase.
