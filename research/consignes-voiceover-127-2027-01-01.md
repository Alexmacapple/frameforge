# Consignes utilisables sans voir l’écran, étude de l’issue nº 127

1er janvier 2027, révision de départ `0cf112d`. Étude sur textes et journaux, sans écoute ni image.

## Verdict : EXTRACT_ONLY

La [grille du 30 décembre](consignes-sans-image-2026-12-30.md) suffit pour écrire une consigne. Appliquée ici aux 9 tutoriels, elle fait ressortir 38 écarts probables, dont 14 classés bloquants. Il lui manque une question sur ce qui se passe entre les consignes, et aucun guide de fabrication n’y renvoie.

Ajout minimal proposé, à décider par Alex :

1. Une septième question dans la grille, rédigée plus bas.
2. Un renvoi vers la grille à l’étape 1 de « Fabriquer un film neuf », là où l’on écrit les phrases (`film-chain/README.md`, ligne 70).

Rien d’autre : aucun contrôle automatique, aucun nouveau skill, aucun film modifié.

## Méthode et limites

- **Observé** : les 9 sous-titres SRT, les 9 transcriptions, les journaux de capture, les scripts de capture, les bandeaux Outlook et le storyboard.
- **Calculé** : l’instant d’un geste vaut `script_s` du journal, plus le début de la partie (`assemblage.json`), moins `start_ms` du tutoriel, plus `intro_ms` (`provenance.json`).
- **Déduit** : un écart est retenu si une commande, un état ou un résultat utile figure dans le script ou le journal et manque dans la voix. Le niveau est un jugement d’agent, pas une mesure.
- **Non vu** : les MP4 ne sont pas dans ce worktree. « À l’écran » veut dire « visible selon le journal ou le script ».
- Les transcriptions des tutoriels reprennent les sous-titres et rien d’autre (`fabriquer.py`, ligne 111). Aucune information de la liste ne se trouve donc seulement dans la transcription, et les titres des cartons n’y sont pas.
- Les libellés sont ceux de l’atelier au commit `cef7d83`. Ils ne sont pas vérifiés dans la version actuelle.

Niveaux employés :

- **Bloquant** : à l’écoute, on ne sait pas quelle commande activer, ou si l’action a réussi. Il s’appuie sur la « information essentielle inaccessible » de `SPEC.md`, ligne 19.
- **Gênant** : on peut avancer, mais il faut chercher ou deviner.
- **Mineur** : le sens reste accessible.

## Recouvrement et lacunes

Objet propre de #127 : suivre les consignes et accomplir la tâche sans voir l’écran.

| Source | Ce qui est déjà couvert | Ce qui reste hors de portée | Preuve |
| --- | --- | --- | --- |
| #7 | Concordance entre voix, sous-titres et transcription ; bouton, contexte et résultat visibles | Un texte fidèle peut omettre la commande. Seul le film de réservation a été contrôlé ainsi | `BILAN-ISSUES.md`, lignes 62 et 63 |
| #8 | Recette du MP4 ; affirmation fausse corrigée dans le film de réservation | La recette ne juge pas si la consigne suffit | `BILAN-ISSUES.md`, lignes 16 et 100 |
| #35 | Retour d’un proche : film « compréhensible et clair » | On restitue le film, on ne fait pas la tâche. Son seul et découverte non confirmés | `LISTENING-2026-12-26.md` (réservation V2), lignes 6, 11 et 12 |
| #36 | Voix déclarée conforme aux sous-titres par Alex | Conformité au texte, pas utilité du texte | `REPRISE.md`, ligne 91 |
| #61 | Mots muets ou changés signalés | Compare au texte prévu ; une information jamais écrite n’est pas signalée | `BILAN-ISSUES.md`, lignes 80 à 84 |
| #101 | NO_CHANGE : inventaire des éléments visibles non retenu | Un élément visible peut rester non annoncé | `BILAN-ISSUES.md`, ligne 88 |
| #105 | Cible unique au nom exact avant chaque clic | Le nom exact est connu du script, mais rien n’oblige la voix à le dire | `BILAN-ISSUES.md`, ligne 92 |
| #106 | Temps de lecture du titre d’ouverture | Le titre reste affiché sans être dit | `BILAN-ISSUES.md`, ligne 93 ; `build_from_fiche.py`, lignes 329 et 330 |
| Grille du 30 décembre | Chemin, libellé, rôle, action, état, résultat | Titres, sélections silencieuses, attentes et fins ; 2 maquettes, aucun tutoriel | Grille, lignes 9 à 14 |
| Relevé du 5 décembre | Silences et passages sans sous-titre des 50 vidéos | Ne dit pas ce qui change à l’image, ni pendant la parole | Relevé, lignes 5, 9 et 10 |
| Skill UX Checklist | « Signal de succès » d’un écran | Porte sur l’interface, pas sur la narration d’un film | `grille-parcours-ecran.md` du skill, ligne 18 |

**Lacune distincte confirmée** : aucun de ces contrôles ne compare ce que le script active à ce que la voix nomme. Pour UX Checklist, la conclusion est NO_CHANGE.

## Liste horodatée des écarts

Les instants sont ceux de chaque tutoriel (minutes:secondes). Abréviations des sources, toutes sous `experiments/2026-11-23-macbook-pro/` :

- **S** suivi du numéro : SRT du tutoriel, dans `film-unique-chapitres/Tutoriels/Vidéos/`.
- **C1, C3, C4** : `capture.cjs` de `film-unique-partie1`, `partie3`, `partie4`.
- **J1, J3, J4** : `capture-events.json` des mêmes dossiers.
- **O** : `film-unique-partie2/outlook.html`.
- **SB** : `essai-builder-commun/storyboard-film-unique.md`.
- « l. » signifie « ligne ».

Les corrections valent pour une prochaine écriture. Elles ne demandent aucune reprise des films existants.

### 01 Ouvrir l’atelier

Aucun écart retenu. Le titre affiché, « Ce que fait l’atelier, et où le trouver », est repris par la première phrase (S01, l. 3 et 4). L’adresse de l’atelier n’est pas dite ; rien dans les sources n’indique qu’elle soit à l’écran. C’est un manque pour tout le monde.

### 02 Créer une newsletter à partir d’un exemple

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 02-1, 00:20,6, bloquant | Quel exemple ouvrir, comment en sortir | « Prévisualiser le montre, en lecture seule » | Quatre cartes ; « Information de service » choisie ; bouton « Fermer » activé | « Dans l’exemple Information de service, activez Prévisualiser. Lisez, puis activez Fermer. » | S02 l. 17-18 ; C1 l. 72-78 ; J1 l. 7-8 |
| 02-2, 00:26,9, gênant | On change d’écran | « en fait votre newsletter » | L’éditeur s’ouvre avec sept blocs | Ajouter « L’éditeur s’ouvre, avec sept blocs. » | S02 l. 22-23 ; C1 l. 80-83 ; J1 l. 9 |
| 02-3, 00:35,5, gênant | Nom de la zone des blocs | « À gauche », « À droite » | Intitulé « Composants du courriel » | « Sous Composants du courriel, à gauche, les blocs dans l’ordre. » | S02 l. 31-37 ; C1 l. 85-88 |

Pour 02-1, « le » renvoyait à « un exemple » dans la voix d’origine (`film-unique-partie1/provenance-manifest.json`, l. 144). La phrase adaptée dit « une newsletter » (S02, l. 12-13) : le pronom n’a plus d’appui.

### 03 Personnaliser les textes et les liens

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 03-1, 00:00,0 à 00:03,7, mineur | But de la vidéo | Rien, puis « Le nom sert à retrouver la newsletter. » | Carton « Mettre ses propres textes et liens » | Commencer par « Remplacez les textes et les liens de l’exemple. » | S03 l. 2-3 ; C1 l. 100 |
| 03-2, 00:13,1, gênant | Bloc et champ à ouvrir | « Cliquez sur un bloc », « Remplacez Votre service » | Bloc « 1. En-tête Marianne », champ « Nom du service » | « Ouvrez le bloc 1, En-tête Marianne. Dans Nom du service, remplacez Votre service. » | S03 l. 12-18 ; C1 l. 113-121 |
| 03-3, 00:42,9, bloquant | On passe à un autre bloc | « nos liens mènent à Service public. Vérifiez chaque adresse dans son champ » | Ouverture de « 5. Bouton primaire » à 00:45,2 ; adresse puis texte du bouton saisis | « Ouvrez le bloc 5, Bouton primaire. Renseignez l’adresse, puis le texte du bouton. » | S03 l. 41-47 ; C1 l. 155-165 |
| 03-4, 01:02,0, gênant | Ce qu’il faut remplacer dans le pied | « Remplacez-le » | Bloc « 6. Pied de page Marianne », quatre champs saisis | Nommer le bloc, puis mention, adresse et texte du lien, nom du service | S03 l. 56-62 ; C1 l. 186-197 |

### 04 Vérifier et copier le courriel

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 04-1, 00:04,0, bloquant | Commande qui lance la vérification ; bloc en cause | « Avant de copier, l’atelier vérifie. Ici, il reste un lien de démonstration. » | « Copier le courriel » activé à 00:04,9 ; « Bloc 7 « Lien de désabonnement » » | « Activez Copier le courriel. Une fenêtre signale le bloc 7, Lien de désabonnement. » | S04 l. 3-4 ; C1 l. 206-213 ; J1 l. 20 |
| 04-2, 00:20,5, gênant | Où arrive le focus | « droit au champ à corriger » | « Adresse HTTPS ou mailto de désabonnement (obligatoire) » | « Le focus arrive dans l’adresse de désabonnement. » | S04 l. 17-18 ; C1 l. 220-223 ; J1 l. 22 |
| 04-3, 00:35,1, gênant | Message qui prouve la copie | « la copie se fait sans rouvrir la fenêtre » | « Courriel copié en HTML et texte. » à 00:38,1 | Ajouter « Le message Courriel copié le confirme. » | S04 l. 35-36 ; C1 l. 243-250 ; J1 l. 25 |

### 05 Coller dans Outlook et faire un envoi de test

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 05-1, 00:06,5, gênant | Où choisir le format | « Ouvrez un nouveau message au format HTML » | Onglet « Format du texte » de l’Outlook classique | « Dans l’Outlook classique, onglet Format du texte, choisissez HTML. » | S05 l. 8-9 ; O l. 28 |
| 05-2, 00:42,4, gênant | Chemin et ligne exacte du réglage | « Pour les autres applications » | « Paramètres, Courrier, Composer », ligne « Coller à partir d’autres applications » ; trois lignes ont la même valeur | « Dans Paramètres, Courrier, Composer, à la ligne Coller à partir d’autres applications… » | S05 l. 41-46 ; O l. 44 ; `retouche-tutoriel-outlook-2026-12-04.md` l. 5 |
| 05-3, 01:15,6, mineur | À quoi reconnaître un bon lien | « ouvrez chaque lien » | « les trois pages prévues », dans le bandeau | « Ouvrez chaque lien et vérifiez qu’il mène à la page prévue. » | S05 l. 70-76 ; O l. 63 |

« Coller malgré tout » est dit sans être montré (S05, l. 61 ; O, l. 52). À l’écoute, rien ne manque.

### 06 Gérer et sauvegarder ses newsletters

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 06-1, 00:20,1, bloquant | Nom des deux boutons | « Ces deux boutons de l’éditeur » | « Dupliquer la newsletter », « Supprimer la newsletter », seulement désignés | « Dans l’éditeur, Dupliquer la newsletter et Supprimer la newsletter font la même chose que sur les cartes. » | S06 l. 22-27 ; C3 l. 62-63 |
| 06-2, 00:28,2, gênant | On a quitté l’éditeur ; une copie existe | « Dupliquer en fait une copie » | « Retour à Mes newsletters » activé à 00:28,0 ; « Copie indépendante ajoutée » à 00:31,4 | « Revenez à Mes newsletters. Sur la carte, activez Dupliquer. Un message confirme la copie. » | S06 l. 31-37 ; C3 l. 68-77 ; J3 l. 6 |
| 06-3, 00:39,3, gênant | Comment valider le nom | « Renommer change son nom dans la liste. » | « Enregistrer le nom » | Ajouter « Saisissez le nom, puis Enregistrer le nom. » | S06 l. 41 ; C3 l. 82-88 |
| 06-4, 00:56,8, gênant | Zone à ouvrir d’abord | « Exporter Mes newsletters sauvegarde tout » | « Sauvegarde et import » ouvert à 00:57,4 | « Ouvrez Sauvegarde et import, puis activez Exporter Mes newsletters. » | S06 l. 50-55 ; C3 l. 104-108 |
| 06-5, 01:10,0, bloquant | Newsletter supprimée, confirmation, résultat | « Supprimer demande confirmation. » | Carte « …, édition suivante » ; « Supprimer cette newsletter » activé à 01:12,8 ; « Newsletter supprimée ; les autres sont conservées. » | « Sur la carte édition suivante, activez Supprimer, puis Supprimer cette newsletter. Un message confirme. » | S06 l. 69-74 ; C3 l. 117-122 ; J3 l. 13 |
| 06-6, 01:20,0, gênant | Nom du lien | « Téléchargez-le ici » | Lien « Télécharger l’atelier portable » | « Activez le lien Télécharger l’atelier portable. » | S06 l. 78-84 ; C3 l. 127-130 |
| 06-7, 01:40,8, gênant | Champ exact et résultat | « Ajouter depuis un fichier » | « Ajouter une newsletter ou une sauvegarde depuis un fichier » ; message « Import ajouté… » à 01:46,8 | Donner le libellé complet et citer « Import ajouté à Mes newsletters ». | S06 l. 98-104 ; C3 l. 147-154 ; J3 l. 17 |
| 06-8, 01:50,9 à 02:06,8, bloquant | Action qui remplace tout, et ce qu’elle remplace | « L’atelier demande confirmation », puis « Deux newsletters, pas trois » | « Remplacer mes newsletters » activé à 02:03,9 ; le fichier en contient deux, le navigateur une | « Le fichier contient deux newsletters, l’atelier une. Activez Remplacer mes newsletters. » | S06 l. 108-119 ; C3 l. 164-181 ; J3 l. 19-22 |

### 07 Composer une newsletter à partir d’un plan

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 07-1, 00:01,8, bloquant | Comment créer depuis un plan | « Trois plans existent » | Liste « Point de départ » sur « Lettre d’information », puis « Créer une newsletter » | « Dans Point de départ, choisissez Lettre d’information, puis activez Créer une newsletter. » | S07 l. 3-9 ; C4 l. 50-59 |
| 07-2, 00:16,1, gênant | Commande, ampleur, sortie | « la vérification les signale » | « Copier le courriel », onze points, « Annuler » | « Copier le courriel signale onze points. Activez Annuler. » | S07 l. 13-18 ; C4 l. 62-71 ; J4 l. 5 |
| 07-3, 00:24,0, 00:28,7, 01:15,2 et 01:26,5, bloquant | Boutons pour retirer et annuler | « Retirez », « se rattrape aussitôt », « se rattrape aussi » | « Retirer le bloc », « Annuler le retrait du bloc… », « Annuler le déplacement du bloc… » | « Activez Retirer le bloc. Annuler le retrait du bloc le remet. » Même forme pour le déplacement | S07 l. 22, 26-27, 69 et 78 ; C4 l. 79-82, 125 et 141 |
| 07-4, 00:34,3 à 00:59,6, bloquant | Où chercher, comment ajouter | « Tapez un mot », « Choisissez le composant », « Il se place juste après » | « Ajouter un composant », « Rechercher dans le catalogue », « Ajouter après le bloc sélectionné » | Nommer ces trois commandes dans l’ordre | S07 l. 31-51 ; C4 l. 91-109 |
| 07-5, 01:40,8 à 01:53,8, gênant | Bloc sélectionné après la duplication | « Dupliquer le bloc en fait une copie » | La copie est sélectionnée ; l’original repris à 01:49,3 | « La copie est sélectionnée. Revenez au bloc 4. » | S07 l. 92-98 ; C4 l. 160-169 ; SB l. 175 |
| 07-6, 01:56,0, gênant | Champ de la description | « Décrivez-la en quelques mots » | « Alternative textuelle de la vignette » | « Dans Alternative textuelle de la vignette, décrivez-la. » | S07 l. 102-103 ; C4 l. 177-179 |
| 07-7, 02:19,7, gênant | L’aperçu semble correct alors que la saisie ne l’est pas | « Une adresse incomplète bloque la copie. » | « Lien en cours de saisie : l’aperçu montre la dernière version valide » à 02:22,4 | Ajouter « L’aperçu garde l’ancienne adresse : fiez-vous au message. » | S07 l. 121-126 ; C4 l. 204-212 ; J4 l. 29 |
| 07-8, 02:26,8 à 02:30,5, bloquant | Où ajouter le nouveau pied | Rien | Sélection du dernier bloc à 02:28,8, dont dépend le point d’ajout | « Sélectionnez le dernier bloc. Le nouveau pied s’ajoutera après lui. » | S07 l. 124-131 ; C4 l. 218-227 ; J4 l. 221 |
| 07-9, 03:11,1, gênant | Texte de l’alerte | « L’atelier le signale et dit quoi alléger. » | « Courriel lourd : Gmail risque de n’en afficher qu’une partie » ; champ le plus long nommé | Citer « Courriel lourd » et « Copier le courriel » | S07 l. 164-169 ; C4 l. 287-292 ; J4 l. 46 |
| 07-10, 03:22,1, gênant | Le retrait a suffi | « Retirez un bloc […] ici, le bouton. » | L’alerte de poids disparaît après 03:25,5 | Ajouter « L’alerte de poids disparaît. » | S07 l. 173-174 ; C4 l. 302-306 ; J4 l. 49-50 |
| 07-11, 03:29,4, bloquant | La copie a réussi | « Relisez la lettre allégée, puis copiez-la. » | « Courriel copié en HTML et texte. » à 03:35,6 | « Activez Copier le courriel. Le message Courriel copié confirme. » | S07 l. 178-183 ; C4 l. 316-321 ; J4 l. 51 |

Pour 07-11, la voix d’origine disait « copiez : plus rien n’est signalé » (`film-unique-partie4/provenance-manifest.json`, l. 650). L’adaptation du film long a retiré ce résultat.

### 08 Réutiliser ses modèles et son identité de service

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 08-1, 00:04,0, bloquant | Comment enregistrer un modèle | « Une newsletter qui revient chaque mois devient un modèle. » | « Mes modèles », « Nom du modèle à enregistrer », « Enregistrer cette newsletter comme modèle » | « Ouvrez Mes modèles, donnez un nom, puis activez Enregistrer cette newsletter comme modèle. » | S08 l. 3-4 ; C4 l. 326-331 |
| 08-2, 00:10,4, mineur | Modèle à choisir, nom obtenu | « créez depuis ce modèle » | Liste « Modèles enregistrés » ; « Lettre mensuelle · newsletter » | Ajouter « Dans Modèles enregistrés, choisissez-le. » | S08 l. 8-13 ; C4 l. 336-339 ; J4 l. 53 |
| 08-3, 00:27,7, bloquant | Comment enregistrer l’identité | « L’identité de service enregistre l’en-tête et les pieds de page » | « Identités de service », « Nom de l’identité à enregistrer », « Enregistrer l’identité » | « Ouvrez Identités de service, donnez un nom, puis activez Enregistrer l’identité. » | S08 l. 26-27 ; C4 l. 348-353 |
| 08-4, 00:36,3, gênant | Chemin vers le plan | « partez du plan Invitation » | « Retour à Mes newsletters », « Point de départ », « Créer une newsletter » | Nommer les trois commandes | S08 l. 31-32 ; C4 l. 361-366 ; SB l. 196 |
| 08-5, 00:44,3, bloquant | Action qui applique l’identité, preuve | « L’invitation prend l’en-tête et les pieds de la lettre. » | « Partenariats » choisi, « Appliquer » activé, « Identité « Partenariats » appliquée » à 00:49,2 | « Dans Identités enregistrées, choisissez Partenariats, puis Appliquer. Un message confirme. » | S08 l. 36-42 ; C4 l. 373-381 ; J4 l. 59 |

### 09 Trouver de l’aide dans le guide

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 09-1, 00:04,0 à 00:14,6, gênant | Sujets du guide et noms de ses sections | JSON, plusieurs fenêtres, récupération après une erreur | « Tout effacer », « Mises à jour » et les noms de section | Dire les deux sujets manquants ; mettre les noms de section dans la description de la vidéo | S09 l. 3-12 ; C4 l. 402-404 |

L’index annonce pourtant « les mises à jour » pour cette vidéo (`Ouvrir les tutoriels.html`, l. 25).

## Silences et titres examinés, sans écart

- **02, 00:15,7 à 00:20,9** : les quatre cartes s’affichent à 00:15,9. Le silence ne cache pas d’action. Le manque est dans la phrase suivante (02-1).
- **03, 00:58,1 à 01:02,2** : aucun événement au journal entre la fin du remplissage et l’ouverture du pied à 01:02,1. L’aperçu défile (C1, l. 179 et 180), la voix a prévenu : « Ici, nous accélérons. »
- **09, 00:18,4 à la fin** : accueil affiché dès 00:16,0, aucun événement ensuite. La voix vient d’inviter à revenir à « Mes newsletters ».
- **Titres de 02, 04 et 09** : le sens revient dans la première phrase (S02, l. 3 ; S04, l. 3) ou la première idée (S09, l. 3 à 12).
- **Bons modèles** : 08 à 01:02,6, « choisissez-la dans Newsletter ouverte, puis Ouvrir cette newsletter » (S08, l. 55-60) ; 03 à 00:28,3, commandes « Voir ce bloc dans l’aperçu » et « Revenir au champ » nommées (S03, l. 27-32).
- **Glisser à la souris, 07 à 01:20,2** : non bloquant, car « Monter », « Descendre » et « Déplacer à cette position » sont déjà dits (S07, l. 55-65).

À l’inverse, le silence de 07 vers 02:28 cache une sélection (07-8). La durée du silence ne départage donc pas ces cas.

## Manipulation réelle ou simulation

Le storyboard donne une nature à chaque scène (SB, l. 13 à 20). À l’écoute, la différence n’est pas dite pour :

- des commandes seulement désignées : 04 à 00:12,6, 06 à 00:20,1 et 01:20,0, 07 à 02:01,8, 08 à 00:20,1 et 00:54,8 (SB, l. 105, 142, 148, 177, 194 et 198) ;
- les captures fixes d’Outlook, présentées comme telles par le bandeau seul (O, l. 28 à 63).

Cela n’empêche pas de faire la tâche. À ne dire que si l’auditeur pourrait croire une suppression ou un envoi effectué.

## Capsules et maquettes

**Capsules, lecture partielle.** Les 41 transcriptions ont été lues, sans relevé horodaté. Un repérage automatique sur les 38 capsules de la série retrouve mot pour mot 24 libellés de champ sur 149. Beaucoup d’autres sont paraphrasés de façon compréhensible : ce chiffre n’est pas un nombre d’écarts. Deux points à écouter :

- « 33 Appel à contribution et bouton » commence par « Cette version ajoute un bouton », qui suppose une autre capsule connue (`transcript.txt`, l. 2).
- La capsule du bouton primaire nomme ses deux champs et son résultat : c’est un bon modèle (`bouton-primaire/transcript.txt`, l. 3 à 5).

**Réservation V2, film approuvé, à ne pas modifier.** La voix dit « Un message confirme la salle et l’option » sans citer le message (`transcript.txt`, l. 3). Le texte exact est « Salle Érable réservée avec vidéoprojecteur. » (`capture-events.json`, l. 36). Le film ne montre que le succès ; les deux autres messages n’existent que dans la page (`booking.html`, l. 40 et 41).

**Fenêtres modales, film approuvé, à ne pas modifier.** La voix dit ce que fait Échap et où va le focus, dans les deux versions (`captions.srt`, l. 26-27 et 58-59). Aucun écart essentiel. Le titre n’est pas dit, mais « focus » et « fenêtre » arrivent dans la première scène (l. 3 à 9).

## Grille courte à intégrer

Garder les six questions existantes : chemin, libellé, rôle, action, état, résultat. Ajouter :

> 7. **Entre les consignes** — À chaque titre, changement d’écran ou de sélection, attente, erreur et fin : que sait-on en écoutant seulement ? Si rien d’utile ne change, garder la pause.

Où l’utiliser, sans nouveau document :

- **Storyboard et voix** : écrire la commande que le script active, puis le message qui prouve le résultat.
- **Adaptation d’un film long** : relire les phrases remplacées. Deux pertes viennent de là : l’appui du pronom en 02-1, le résultat en 07-11.
- **Transcription** : y placer le titre, comme le fait déjà le générateur commun.
- **Recette** : inscrire « consigne suivie sans l’image » dans `open_checks` de la fiche, tant que l’essai humain manque.
- **Réécoute** : noter le repère de l’écart dans l’outil de #133, quand il existera.

## Scénarios pour l’essai humain

Aucun n’a été exécuté. Ils s’adressent à une personne volontaire, avec VoiceOver, puis NVDA si disponible.

### Règles communes

- Recueillir le consentement. Ne publier aucun nom.
- La personne n’a vu ni le film ni la page. Image masquée, son seul.
- Lire la consigne telle quelle, sans souffler la réponse. Noter la réponse mot pour mot.
- Laisser la personne naviguer à sa façon. Ne proposer aucun raccourci de lecteur d’écran.
- Pour comparer avant et après, faire passer chaque formulation à des personnes différentes, sur la même page et avec le même mode, voix ou texte.
- Arrêter au premier blocage, à toute demande d’aide ou de retrait. Noter la fin de l’essai autonome avant d’aider.

### Scénario 1, pause volontaire

- **Matériel** : tutoriel 09, de 00:14,0 à la fin.
- **Question** : « Que s’est-il passé à la fin ? Vous a-t-il manqué quelque chose ? »
- **Attendu** : retour possible à « Mes newsletters » ; aucune action manquée.
- **Ce que cela départage** : si la personne croit avoir raté un geste, la pause gêne. Sinon, la garder. Le silence seul n’est jamais un échec.

### Scénario 2, résultat visible jamais annoncé

- **Matériel** : tutoriel 07, de 03:22,0 à la fin. Comparaison : tutoriel 04, de 00:35,0 à 00:40,0.
- **Question** : « La copie a-t-elle réussi ? Comment le savez-vous ? »
- **Hypothèse à tester** : avec 07 tel quel, la personne ne cite aucun indice. Avec 04, elle cite l’absence de fenêtre.
- **Après** : lire la correction 07-11 et reposer la question à une autre personne.

### Scénario 3, titre repris dans la première phrase

- **Matériel** : débuts de 04 (titre repris) et de 03 (titre non repris), chacun jusqu’à 00:11,0. Ne pas donner le nom du fichier.
- **Question** : « Qu’allez-vous apprendre dans cette vidéo ? »
- **Attendu** : 04, vérifier avant de copier ; 03, remplacer les textes et les liens.
- **Ce que cela départage** : si 03 est compris aussi bien que 04, retirer l’écart 03-1.

### Scénario 4, erreur qui ressemble à un succès

- **Matériel** : `ff04-room-booking-film-v2/booking.html`, aucune salle choisie.
- **Consigne** : « Activez directement le bouton Réserver. La réservation est-elle faite ? »
- **Attendu** : non ; le message est « Choisissez une salle avant de réserver. » Le bandeau est le même que pour un succès (`booking.html`, l. 16, 17 et 40).
- **Échec à noter** : la personne répond oui, ou n’entend aucun message. Distinguer les deux.

### Scénario 5, trois résultats de la réservation

- **Matériel** : la même page, rechargée avant chaque essai, et la consigne B de la grille (ligne 20).
- **Essais, dans un ordre varié** : sans salle ; salle Érable sans l’option ; salle Érable avec l’option.
- **Question, chaque fois** : « Quel est le résultat exact ? »
- **Attendu** : « Choisissez une salle avant de réserver. » ; « Salle Érable réservée sans vidéoprojecteur. » ; « Salle Érable réservée avec vidéoprojecteur. »
- **Réussite** : les trois résultats sont distingués sans aide. Préciser que la page n’envoie rien.

### Scénario 6, dialogue, Échap et focus

- **Matériel** : `ff59-film-fenetres-modales-recap/modales.html`. Consigne B de la grille (ligne 30), avec ses conditions d’arrêt.
- **Avant de commencer** : dire que la page est fictive, et ne jamais activer « Supprimer ».
- **Essais, dans un ordre varié** : « Version corrigée », puis « Version fautive », ou l’inverse.
- **Question, après Échap** : « La fenêtre est-elle fermée ? Où êtes-vous dans la page ? »
- **Attendu, version corrigée** : fermée, focus sur « Supprimer mon compte » de cette section (`modales.html`, l. 73).
- **Attendu, version fautive** : toujours ouverte ; la personne le signale et s’arrête (`capture-events.json`, l. 5).
- **Échec à noter** : la personne croit la fenêtre fautive fermée, ou confond les deux boutons de même nom.

### Relevé, un par essai

Date ___ · lecteur d’écran et version ___ · navigateur ___ · scénario ___ · formulation ___ · voix ou texte ___ · réponse mot pour mot ___ · réussite sans aide ___ · erreurs ___ · blocages ___ · aides ___ · temps ___ . Laisser vide toute mesure absente.

## Ce qui reste UNVERIFIED

- **Essais humains** : aucun essai avec VoiceOver ou NVDA, aucune écoute. Aucune validation n’est déduite de ce rapport.
- **Image** : présence et lisibilité de chaque libellé dans les MP4 livrés.
- **Gravité** : les 14 niveaux « bloquant » sont des hypothèses, à confirmer par les scénarios.
- **Annonces vocales** : restitution des messages de l’atelier et des maquettes par un lecteur d’écran.
- **Clavier** : les tutoriels disent « cliquez ». Un autre film affirme que l’atelier s’utilise entièrement au clavier (`essai-builder-clavier/transcript.txt`, l. 2) ; non revérifié ici.
- **Capsules** : pas de liste horodatée, lecture des textes seulement.
- **Formulations corrigées** : ni synthétisées, ni minutées. Plusieurs allongent la voix.
- **Contre-revue indépendante** : demandée par l’issue, à faire après ce rapport.

## Questions pour Alex

1. Acceptes-tu l’ajout minimal : la septième question et le renvoi dans `film-chain/README.md` ?
2. Les 9 tutoriels restent-ils tels quels ? Sinon, les écarts 07-11, 06-8 et 08-1 seraient à traiter d’abord.
3. Qui pourrait faire les scénarios 4 à 6 avec VoiceOver, et quelqu’un dispose-t-il de NVDA ?
4. Faut-il un relevé horodaté des 41 capsules, ou attendre le résultat des premiers essais ?
