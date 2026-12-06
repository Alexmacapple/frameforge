# Préparation de l’écoute des tutoriels et des capsules, 5 décembre 2026

## Portée

Le relevé couvre les 9 tutoriels de `film-unique-chapitres/Tutoriels/Vidéos` et les 41 capsules de `essai-builder-composants/serie/Catalogue`. Les fichiers locaux ont été lus sur le Mac Studio avec FFmpeg 9.0.2 depuis FrameForge `384ff38`. L’agent n’a rien écouté. Les relevés indiquent seulement les passages à vérifier en priorité pendant l’écoute humaine.

Seuils automatiques retenus :

- silence de 4 s ou plus sous −40 dBFS (`silencedetect`) ;
- plus de 3 s sans sous-titre entre deux repères ;
- débit de lecture supérieur à 17 caractères par seconde ;
- ligne de plus de 42 caractères ou sous-titre de plus de deux lignes.

Les pauses de 2 à 4 s entre deux phrases correspondent au rythme du montage. Elles sont seulement comptées.

| Statut | Contrôle | Résultat |
| --- | --- | --- |
| PASS | Relevé automatique sur les 50 vidéos | 50 MP4 lus et 50 SRT analysés. Aucune ligne trop longue ni aucun sous-titre de plus de deux lignes. Deux débits supérieurs à 17 caractères par seconde. |
| UNVERIFIED | Écoute humaine | La compréhension, la prononciation et la concordance entre la voix et l’image restent à valider par une personne. |
| UNVERIFIED | Lecture des SRT et VTT dans un lecteur (#37, #38) | Elle dépend du choix du lecteur. |
| NOT_APPLICABLE | Droits et crédits des voix (#39) | Ils relèvent de la recette de diffusion. |

## Points d’écoute des tutoriels

Pour chaque vidéo, noter `OK` ou décrire le problème avec son timecode.

### Phrases adaptées pour le visionnage par sujet

Ces phrases ont été resynthétisées. Il faut vérifier la voix, son raccord avec les phrases voisines et le sens de la phrase hors du film long.

- 02, 00:13,267 : « Commençons par une newsletter déjà remplie. »
- 05, 00:00,000 : « Avant d’ouvrir Outlook, copiez votre courriel depuis l’atelier. » La consigne d’ouverture a été ajoutée.
- 06, 02:13,600 : « Rouvrez la version en ligne. »
- 07, 03:29,360 : « Relisez la lettre allégée, puis copiez-la. Collez-la dans votre messagerie et faites un envoi de test. »
- 09, 00:14,980 : « Vous pouvez revenir à Mes newsletters pour reprendre votre travail. »

### Coller dans Outlook et faire un envoi de test

La revue visuelle est faite. Elle est consignée dans `research/retouche-tutoriel-outlook-2026-12-04.md`. Il reste l’écoute.

- De 00:42,400 à 00:48,200, le brouillon retouché ajoute un cadre ocre autour de « Coller à partir d’autres applications ». Vérifier que la narration désigne bien cette ligne.
- Le bouton « Coller malgré tout » est cité dans la narration sans être visible à l’image. Le bandeau le signale. Décider si cette explication suffit.
- La vérification des liens est expliquée, mais le geste d’ouverture des liens n’est pas montré. Décider si cette absence est acceptable.
- Après le dernier sous-titre, l’image reste seule pendant 3,0 s.

### Silences et passages sans sous-titre

- 02, 03, 04, 08 et 09 : environ 4,3 s de silence au début, pendant le carton de titre. Vérifier que cette durée convient pour une vidéo autonome.
- 02, de 00:15,740 à 00:20,920 : 5,2 s de silence, puis « Prévisualiser le montre, en lecture seule, sans rien créer. » Vérifier que l’image explique ce silence et que la phrase se comprend.
- 03, de 00:58,133 à 01:02,217 : 4,1 s de silence avant la phrase sur le pied de page.
- 07, de 02:26,213 à 02:30,832 : 4,6 s de silence avant « Pour des partenaires, proposez de gérer l’abonnement : ».
- 09, de 00:18,361 à la fin : 6,1 s de silence, dont 5,3 s après le dernier sous-titre. Décider si la fin est assez claire.
- 04 : l’image reste seule pendant 3,2 s après le dernier sous-titre.

## Points d’écoute des capsules

Les 39 autres capsules ne présentent aucun point au-dessus des seuils.

- 14 « Partie et accroche », 00:12,640 : sous-titre lu à 17,3 caractères par seconde. « Le titre de la partie et son accroche apparaissent sous la section. »
- 34 « Chiffres clés et liste », 00:15,860 : sous-titre lu à 17,7 caractères par seconde. « Complétez les deux derniers sous-titres et leurs textes. »

## Points à faire valider par Alex

1. Écoute des 9 tutoriels et des 41 capsules avec les repères ci-dessus, sans oublier les trois limites éditoriales d’Outlook.
2. Choix du lecteur utilisé pour vérifier les SRT et VTT (#37, #38).
3. Droits et crédits de la voix Libra-TTS `nina` avant toute diffusion (#39).
4. Diffusion éventuelle du brouillon Outlook retouché. Aucun média n’a été transmis.

Le relevé est reproductible avec `releve-ecoute.py`. Ce script est resté dans le dossier temporaire de la session et n’est pas versionné.
