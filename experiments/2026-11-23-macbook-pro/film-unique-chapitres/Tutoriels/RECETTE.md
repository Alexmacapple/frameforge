# Recette des tutoriels autonomes

4 décembre 2026. Découpage du film unique préparé à partir du builder `cef7d83`. Les coupes suivent les neuf cartons du montage original. Le départ est calé sur l’image la plus proche à 30 images/s. Le film long garde son empreinte.

| Vidéo | Plage dans le film long | Durée | SHA-256 |
|---|---|---:|---|
| Ouvrir l’atelier | 00:00:00.000 à 00:00:31.433 | 31.433 s | `873ddec533c9a7a59a8d77f11e6aee00afcffeea0eadef551b1ca744f00b70ba` |
| Créer une newsletter à partir d’un exemple | 00:00:31.433 à 00:01:16.000 | 44.600 s | `1b9321a4a0d617f057c13b9259f274bb54e0c2af866662fb3d8aac68576523e0` |
| Personnaliser les textes et les liens | 00:01:16.000 à 00:02:27.633 | 71.633 s | `3a3ccc73233d5acf4545ce743bd47db999a588edfcd150a87e710cb7f64a1afa` |
| Vérifier et copier le courriel | 00:02:27.633 à 00:03:31.000 | 63.367 s | `94d51c4968344e677fe413960bd588ab166e20df55ba3a2c795bc5fe42f0a991` |
| Coller dans Outlook et faire un envoi de test | 00:03:31.000 à 00:05:05.000 | 98.733 s | `bf2fbfc14d2aa8cb70d6327343f9d41c26bb7f1a4e131d72ee1603dbaa046530` |
| Gérer et sauvegarder ses newsletters | 00:05:05.000 à 00:07:24.000 | 139.000 s | `7c35be390b2b0b9e07fe738f189c5aa581ce8726cb09a81d68f2acf1fb7372d7` |
| Composer une newsletter à partir d’un plan | 00:07:24.000 à 00:11:02.600 | 218.600 s | `4f433818fea03fa3b178af9d21eda284564ae73fc3bf0f4b0af5d92c94cbde57` |
| Réutiliser ses modèles et son identité de service | 00:11:02.600 à 00:12:12.500 | 69.900 s | `f1db531f0edb2b1eadebb45aff4cdbcd16c480f092391f61134d43943fa19415` |
| Trouver de l’aide dans le guide | 00:12:12.500 à 00:12:37.000 | 24.500 s | `38e840c443da477ff0ca0307a23349f4fc07f29580dea12710512e96a48f3f96` |

- **PASS** — Décodage complet des deux pistes par FFmpeg, présence du son et mesure audio associée à chaque empreinte. Les repères SRT et VTT restent dans leur vidéo, sans recouvrement. Les cinq nouvelles phrases ont été retrouvées dans le MP4 par comparaison de leur forme d’onde.
- **PASS** — Les plages sources se suivent et couvrent les 12 min 37 s du montage. La capsule Outlook ajoute une consigne d’ouverture. Les phrases des scènes 5, 47, 73 et 83 et leurs sous-titres ont été adaptés pour le visionnage par sujet.
- **UNVERIFIED** — Écoute humaine et revue éditoriale de ce nouveau lot. Les captures Outlook gardent le masquage et les limites décrites dans le relevé de fabrication d’origine. Les vidéos sont des brouillons locaux.
- **NOT_APPLICABLE** — Contrôle d’un support de diffusion.

Les commandes, synthèses et planches se trouvent dans `local/`, à côté du dossier Tutoriels.

## Contrôles complémentaires

- **PASS** — Dans Chromium, les neuf vidéos, sous-titres et transcriptions sont accessibles depuis l’index. Le parcours complet et le catalogue des composants y sont reliés. Le premier MP4 a été ouvert dans Chromium.
- **PASS** — Les neuf fichiers SRT concordent avec les VTT. Le contrôle reconnaît la phrase de la vidéo 2 (corrélation 1,000) et rejette la version de contre-essai dans laquelle elle est rendue muette (0,000).
- Trois plans retouchés ont été contrôlés à l’image. Les captures se trouvent dans `local/phrase-02.png`, `local/introduction-05.png` et `local/phrase-07.png`.
