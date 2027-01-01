# Consignes utilisables sans voir l’écran, étude de l’issue nº 127

1er janvier 2027. Étude sur textes, journaux et images fixes, sans écoute. Corrigée le même jour après deux relectures indépendantes (FAIL les deux fois, voir la dernière section).

Les renvois « fichier, ligne » valent pour la révision `b97335c`, dont le code est identique à `0cf112d`, révision de départ de l’étude. Pour relire une ligne à cette révision : `git show b97335c:REPRISE.md`, par exemple.

## Verdict : EXTRACT_ONLY

Verdict inchangé après correction. Il porte sur deux ajouts de texte, pas sur un bénéfice démontré : l’effet sur la compréhension reste UNVERIFIED.

La [grille du 30 décembre](consignes-sans-image-2026-12-30.md) couvre déjà la consigne elle-même : chemin, libellé, rôle, action, état, résultat. Appliquée ici aux 9 tutoriels, elle fait ressortir au moins 39 écarts probables : 12 classés bloquants, 23 gênants, 4 mineurs. C’est un minimum relevé, pas un total : l’inventaire est incomplet. Ces niveaux sont des hypothèses, posées sans essai. Il manque à la grille une question sur ce qui se passe entre les consignes, et le guide de fabrication (`film-chain/README.md`) n’y renvoie pas.

Ajout minimal proposé, à décider par Alex :

1. Une septième question dans la grille, rédigée plus bas.
2. Un renvoi vers la grille à l’étape 1 de « Fabriquer un film neuf », là où l’on écrit les phrases (`film-chain/README.md`, ligne 70).

Rien d’autre : aucun contrôle automatique, aucun nouveau skill, aucun film modifié.

## Méthode et limites

- **Observé** : les 9 sous-titres SRT, les 9 transcriptions, les journaux de capture, les scripts de capture, les bandeaux Outlook et le storyboard. Aux corrections, 39 puis 8 images fixes extraites des MP4.
- **Calculé** : l’instant d’un geste vaut `script_s` du journal, plus le début de la partie (`assemblage.json`), moins `start_ms` du tutoriel, plus `intro_ms` (`provenance.json`).
- **Déduit** : un écart est retenu si une commande, un état ou un résultat utile figure dans le script ou le journal et manque dans la voix. Le niveau est un jugement d’agent, pas une mesure.
- **Non vu** : les films en continu. Hors de ces images, « à l’écran » veut dire « visible selon le journal ou le script ».
- **Relevé dans Chromium 159**, hors réseau, sur des copies temporaires des pages : noms accessibles de l’atelier, trois messages de la réservation, effet d’Échap sur les deux fenêtres. Ce relevé ne dit rien de ce qu’annonce un lecteur d’écran.
- Les transcriptions des tutoriels reprennent les sous-titres et rien d’autre (`fabriquer.py`, ligne 111). Aucune information de la liste ne se trouve donc seulement dans la transcription.
- Les libellés sont ceux de l’atelier au commit `cef7d83`. Ils ne sont pas vérifiés dans la version actuelle.

Niveaux employés :

- **Bloquant** (hypothèse) : à l’écoute, on ne sait pas quelle commande activer, ou si l’action a réussi. Il s’appuie sur la « information essentielle inaccessible » de `SPEC.md`, ligne 19.
- **Gênant** (hypothèse) : on peut avancer, mais il faut chercher ou deviner.
- **Mineur** (hypothèse) : le sens reste accessible.

## Recouvrement et lacunes

Objet propre de #127 : suivre les consignes et accomplir la tâche sans voir l’écran.

| Source | Ce qui est déjà couvert | Ce qui reste hors de portée | Preuve |
| --- | --- | --- | --- |
| #7 | Concordance entre voix, sous-titres et transcription ; bouton, contexte et résultat visibles | Un texte fidèle peut omettre la commande. Le bilan cite ce contrôle pour le film de réservation | `BILAN-ISSUES.md`, lignes 62 et 63 |
| #8 | Recette du MP4 ; affirmation fausse corrigée dans le film de réservation | La recette ne juge pas si la consigne suffit | `BILAN-ISSUES.md`, lignes 16 et 100 |
| #35 | Retour d’un proche : film « compréhensible et clair » | On restitue le film, on ne fait pas la tâche. Son seul et découverte non confirmés | `LISTENING-2026-12-26.md` (réservation V2), lignes 6, 11 et 12 |
| #36 | Première version du film de réservation : trois phrases déclarées conformes par Alex. L’agent a lu « tout est bien » comme un oui | Conformité au texte, pas utilité du texte. Pour la V2, ce contrôle reste ouvert | `ff04-room-booking-film/LISTENING-2026-11-28.md`, lignes 3 à 13 ; `REPRISE.md`, ligne 103 ; `ff04-room-booking-film-v2/provenance-manifest.json`, lignes 20 à 23 |
| #61 | Mots muets ou changés signalés | Compare au texte prévu ; une information jamais écrite n’est pas signalée | `BILAN-ISSUES.md`, lignes 80 à 84 |
| #101 | NO_CHANGE : inventaire des éléments visibles non retenu | Un élément visible peut rester non annoncé | `BILAN-ISSUES.md`, ligne 88 |
| #105 | Cible unique au nom exact, si le script prend la cible avec `aim` et la passe à `clickHere`. Règle écrite pour les films neufs | Les scripts des tutoriels ne l’emploient pas : ils gardent le premier élément visible et acceptent un nom partiel. Même avec `aim`, rien n’oblige la voix à dire le nom | `capture_lib.cjs`, lignes 154 à 160 et 171 à 186 ; `film-unique-gestes.cjs`, lignes 13 à 16 et 45 à 48 ; `film-chain/README.md`, ligne 73 |
| #106 | Temps de lecture du titre d’ouverture | Le titre reste affiché sans être dit | `BILAN-ISSUES.md`, ligne 93 ; `build_from_fiche.py`, lignes 331 à 333 |
| Grille du 30 décembre | Chemin, libellé, rôle, action, état (sélection et focus compris), résultat | Ce qui se passe hors d’une consigne : titres, attentes, fins. Appliquée à 2 maquettes, à aucun tutoriel | Grille, lignes 9 à 14 |
| Relevé du 5 décembre | Silences et passages sans sous-titre des 50 vidéos | Quelques remarques sur l’image, pour Outlook ; pas de comparaison systématique avec la voix | Relevé, lignes 5, 9, 10 et 41 à 43 |
| Skill UX Checklist | « Signal de succès » d’un écran | Porte sur l’interface, pas sur la narration d’un film | `grille-parcours-ecran.md` du skill, ligne 18 |

**Lacune retenue, limitée** : aucune de ces sources ne décrit une comparaison systématique entre les commandes activées par le script et celles que nomme la voix. Le libellé, la sélection, le focus et le résultat sont, eux, déjà dans la grille (lignes 9 à 14).

Pour UX Checklist, la conclusion est NO_CHANGE.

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

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 01-1, 00:24,1, mineur | Où est le bouton d’installation, et que faire s’il manque | « Le bouton Installer l’atelier n’apparaît que si le navigateur le permet. C’est facultatif. » | Le bouton « apparaît en haut de la page » ; sans lui, passer par le menu du navigateur ou par l’atelier portable | Ajouter « S’il manque, passez par le menu du navigateur. » | S01 l. 23-33 ; C1 l. 46-52 ; J1 l. 55 ; image à 00:24,5 |

Le titre affiché, « Ce que fait l’atelier, et où le trouver », annonce deux choses. La première phrase dit la fonction (S01, l. 3 et 4). Le lieu vient à 00:10,8 : « dans le navigateur, depuis son adresse » (S01, l. 13 et 14). L’adresse elle-même n’est pas dite. Les deux images extraites ne la montrent pas : le manque serait le même pour tout le monde.

### 02 Créer une newsletter à partir d’un exemple

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 02-1, 00:20,6, bloquant | Quel exemple ouvrir, comment en sortir | « Prévisualiser le montre, en lecture seule » | Quatre cartes ; « Information de service » choisie ; bouton « Fermer » activé | « Activez Prévisualiser l’exemple Information de service. Lisez, puis activez Fermer. » | S02 l. 17-18 ; C1 l. 72-78 ; J1 l. 7-8 |
| 02-2, 00:26,9, gênant | On change d’écran | « en fait votre newsletter » | L’éditeur s’ouvre avec sept blocs | Ajouter « L’éditeur s’ouvre, avec sept blocs. » | S02 l. 22-23 ; C1 l. 80-83 ; J1 l. 9 |
| 02-3, 00:35,5, gênant | Nom de la zone des blocs | « À gauche », « À droite » | Intitulé « Composants du courriel » | « Sous Composants du courriel, à gauche, les blocs dans l’ordre. » | S02 l. 31-37 ; C1 l. 85-88 |

Pour 02-1, la phrase d’origine plaçait « un exemple » juste avant « le » (`film-unique-partie1/provenance-manifest.json`, l. 144). La phrase adaptée dit « une newsletter déjà remplie » (S02, l. 12-13). « Un exemple déjà rempli » reste dans la première phrase, deux phrases plus haut (S02, l. 3-4) : le pronom garde un appui, mais éloigné. L’ambiguïté est plausible, non constatée.

### 03 Personnaliser les textes et les liens

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 03-1, 00:00,0 à 00:03,6, mineur | But de la vidéo | Rien, puis « Le nom sert à retrouver la newsletter. » | Carton « Mettre ses propres textes et liens » | Commencer par « Remplacez les textes et les liens de l’exemple. » | S03 l. 2-3 ; C1 l. 100 |
| 03-2, 00:13,1, gênant | Bloc et champ à ouvrir | « Cliquez sur un bloc », « Remplacez Votre service » | Bloc « 1. En-tête Marianne », champ « Nom du service » | « Ouvrez le bloc 1, En-tête Marianne. Dans Nom du service, remplacez Votre service. » | S03 l. 12-18 ; C1 l. 113-121 |
| 03-3, 00:42,9, bloquant | On passe à un autre bloc | « nos liens mènent à Service public. Vérifiez chaque adresse dans son champ » | Ouverture de « 5. Bouton primaire » à 00:45,2 ; adresse puis texte du bouton saisis | « Ouvrez le bloc 5, Bouton primaire. Renseignez l’adresse, puis le texte du bouton. » | S03 l. 41-47 ; C1 l. 155-165 |
| 03-4, 01:02,0, gênant | Ce qu’il faut remplacer dans le pied | « Remplacez-le » | Bloc « 6. Pied de page Marianne », quatre champs saisis | Nommer le bloc, puis mention, adresse et texte du lien, nom du service | S03 l. 56-62 ; C1 l. 186-197 |

### 04 Vérifier et copier le courriel

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 04-1, 00:04,0, bloquant | Commande qui lance la vérification ; bloc en cause | « Avant de copier, l’atelier vérifie. Ici, il reste un lien de démonstration. » La commande n’est nommée qu’à 00:46,5 | « Copier le courriel » activé à 00:04,9 ; « Bloc 7 « Lien de désabonnement » » | « Activez Copier le courriel. Une fenêtre signale le bloc 7, Lien de désabonnement. » | S04 l. 3-4 et 45 ; C1 l. 206-213 ; J1 l. 20 |
| 04-2, 00:20,5, gênant | Où arrive le focus | « droit au champ à corriger » | « Adresse HTTPS ou mailto de désabonnement (obligatoire) » | « Le focus arrive dans l’adresse de désabonnement. » | S04 l. 17-18 ; C1 l. 220-223 ; J1 l. 22 |
| 04-3, 00:35,1, gênant | Message qui prouve la copie | « la copie se fait sans rouvrir la fenêtre » | « Courriel copié en HTML et texte. » à 00:38,1 | Ajouter « Le message Courriel copié le confirme. » | S04 l. 35-36 ; C1 l. 243-250 ; J1 l. 25 |

### 05 Coller dans Outlook et faire un envoi de test

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 05-1, 00:06,5, gênant | Où choisir le format | « Ouvrez un nouveau message au format HTML » | Onglet « Format du texte » de l’Outlook classique | « Dans l’Outlook classique, onglet Format du texte, choisissez HTML. » | S05 l. 8-9 ; O l. 28 |
| 05-2, 00:42,4, gênant | Chemin et ligne exacte du réglage | « Pour les autres applications » | « Paramètres, Courrier, Composer », ligne « Coller à partir d’autres applications » ; trois lignes ont la même valeur | « Dans Paramètres, Courrier, Composer, à la ligne Coller à partir d’autres applications… » | S05 l. 41-46 ; O l. 44 ; `retouche-tutoriel-outlook-2026-12-04.md` l. 5 |
| 05-3, 01:15,6, mineur | À quoi reconnaître un bon lien | « ouvrez chaque lien » | « les trois pages prévues », dans le bandeau | « Ouvrez chaque lien et vérifiez qu’il mène à la page prévue. » | S05 l. 70-76 ; O l. 63 |

« Coller malgré tout » est dit sans être montré (S05, l. 61 ; O, l. 52). La voix porte donc l’information ; savoir si elle suffit reste UNVERIFIED, comme dans le relevé du 5 décembre (l. 42).

### 06 Gérer et sauvegarder ses newsletters

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 06-1, 00:20,1, bloquant | Nom des deux boutons | « Ces deux boutons de l’éditeur ». « Dupliquer » et « Supprimer » viennent plus tard, pour les cartes | « Dupliquer la newsletter », « Supprimer la newsletter », seulement désignés | « Dans l’éditeur, Dupliquer la newsletter et Supprimer la newsletter font la même chose que sur les cartes. » | S06 l. 22-27 ; C3 l. 62-63 |
| 06-2, 00:28,2, gênant | On a quitté l’éditeur ; une copie existe | « Dupliquer en fait une copie » | « Retour à Mes newsletters » activé à 00:28,0 ; « Copie indépendante ajoutée » à 00:31,4 | « Revenez à Mes newsletters. Sur la carte, activez Dupliquer. Un message confirme la copie. » | S06 l. 31-37 ; C3 l. 68-77 ; J3 l. 6 |
| 06-3, 00:39,3, gênant | Comment valider le nom | « Renommer change son nom dans la liste. » | « Enregistrer le nom » | Ajouter « Saisissez le nom, puis Enregistrer le nom. » | S06 l. 41 ; C3 l. 82-88 |
| 06-4, 00:56,8, gênant | Zone à ouvrir d’abord | « Exporter Mes newsletters sauvegarde tout » | « Sauvegarde et import » ouvert à 00:57,4 | « Ouvrez Sauvegarde et import, puis activez Exporter Mes newsletters. » | S06 l. 50-55 ; C3 l. 104-108 |
| 06-5, 01:10,0, bloquant | Newsletter supprimée, confirmation, résultat | « Supprimer demande confirmation. » | Carte « …, édition suivante » ; « Supprimer cette newsletter » activé à 01:12,8 ; « Newsletter supprimée ; les autres sont conservées. » | « Sur la carte Fermeture de l’accueil, édition suivante, activez Supprimer, puis Supprimer cette newsletter. Un message confirme. » | S06 l. 69-74 ; C3 l. 117-122 ; J3 l. 13 |
| 06-6, 01:20,0, gênant | Nom du lien | « Téléchargez-le ici » | Lien « Télécharger l’atelier portable » | « Activez le lien Télécharger l’atelier portable. » | S06 l. 78-84 ; C3 l. 127-130 |
| 06-7, 01:40,8, gênant | Champ exact et résultat | « Ajouter depuis un fichier » | « Ajouter une newsletter ou une sauvegarde depuis un fichier » ; message « Import ajouté… » à 01:46,8 | Donner le libellé complet et citer « Import ajouté à Mes newsletters ». | S06 l. 98-104 ; C3 l. 147-154 ; J3 l. 17 |
| 06-8, 01:50,9 à 02:06,8, gênant | Nom du bouton qui confirme ; nombre de newsletters avant et après | « Restaurer, au contraire, remplace tout : newsletters, modèles et identités. L’atelier demande confirmation et propose d’exporter d’abord. », puis « Deux newsletters, pas trois : tout a été remplacé. » | « Remplacer mes newsletters » activé à 02:03,9 ; le fichier en contient deux, le navigateur une | « Le fichier contient deux newsletters, l’atelier une. Activez Remplacer mes newsletters. » | S06 l. 108-124 ; C3 l. 164-181 ; J3 l. 19-22 |

Pour 06-8, la voix dit ce qui est remplacé, qu’une confirmation suit, que le remplacement a eu lieu et comment revenir en arrière (« Restaurer l’état précédent »). Il manque surtout le nom du bouton et le compte de départ : le niveau passe de bloquant à gênant.

### 07 Composer une newsletter à partir d’un plan

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 07-1, 00:01,8, bloquant | Comment créer depuis un plan | « Trois plans existent » | Liste « Point de départ » sur « Lettre d’information », puis « Créer une newsletter » | « Dans Point de départ, choisissez Lettre d’information, puis activez Créer une newsletter. » | S07 l. 3-9 ; C4 l. 50-59 |
| 07-2, 00:16,1, gênant | Commande, ampleur, sortie | « la vérification les signale » | « Copier le courriel », onze points, « Annuler » | « Copier le courriel signale onze points. Activez Annuler. » | S07 l. 13-18 ; C4 l. 62-71 ; J4 l. 5 |
| 07-3, 00:24,0, 00:28,7, 01:15,2 et 01:26,5, bloquant | Boutons pour retirer et annuler | « Retirez », « se rattrape aussitôt », « se rattrape aussi » | « Retirer le bloc », « Annuler le retrait du bloc… », « Annuler le déplacement du bloc… » | « Activez Retirer le bloc. Annuler le retrait du bloc le remet. » Même forme pour le déplacement | S07 l. 22, 26-27, 69 et 78 ; C4 l. 79-82, 125 et 141 |
| 07-4, 00:34,3 à 00:59,6, bloquant | Où chercher, comment ajouter | « Tapez un mot », « Choisissez le composant », « Il se place juste après » | Bloc « 4. Article sans image » sélectionné ; « Ajouter un composant », « Rechercher dans le catalogue », « Bouton primaire » choisi dans « Composant et variante », « Ajouter après le bloc sélectionné » | Nommer le bloc de départ, puis ces commandes et ce choix dans l’ordre | S07 l. 31-51 ; C4 l. 87-109 |
| 07-5, 01:40,8 à 01:53,8, gênant | Bloc sélectionné après la duplication | « Dupliquer le bloc en fait une copie » | La copie est sélectionnée ; l’original repris à 01:49,3 | « La copie est sélectionnée. Revenez au bloc 4. » | S07 l. 92-98 ; C4 l. 160-169 ; SB l. 175 |
| 07-6, 01:48,7 et 01:56,0, gênant | Liste où choisir l’image, champ de la description | « choisissez Depuis mon ordinateur », « Décrivez-la en quelques mots » | « Source - Vignette de l’article », « Alternative textuelle de la vignette » | « Dans Source - Vignette de l’article, choisissez Depuis mon ordinateur. Dans Alternative textuelle de la vignette, décrivez-la. » | S07 l. 97-103 ; C4 l. 167-179 |
| 07-7, 02:19,7, gênant | L’aperçu semble correct alors que la saisie ne l’est pas | « Une adresse incomplète bloque la copie. » | « Lien en cours de saisie : l’aperçu montre la dernière version valide » à 02:22,4 | Ajouter « L’aperçu garde l’ancienne adresse : fiez-vous au message. » | S07 l. 121-126 ; C4 l. 204-212 ; J4 l. 29 |
| 07-8, 02:26,8 à 02:30,5, gênant | Bloc à sélectionner avant d’ajouter le pied | Rien à cet instant. La règle est dite à 00:56,3 : « Il se place juste après le bloc que vous aviez choisi. » | Sélection du dernier bloc à 02:28,8, dont dépend le point d’ajout | « Sélectionnez le dernier bloc. Le nouveau pied s’ajoutera après lui. » | S07 l. 50-51 et 124-136 ; C4 l. 218-227 ; J4 l. 221-222 |
| 07-9, 03:11,1, gênant | Texte de l’alerte | « L’atelier le signale et dit quoi alléger. » | « Courriel lourd : Gmail risque de n’en afficher qu’une partie » ; champ le plus long nommé ; « Annuler » activé pour revenir à l’éditeur | Citer « Copier le courriel », « Courriel lourd », puis « Annuler » | S07 l. 164-169 ; C4 l. 287-292 ; J4 l. 46 |
| 07-10, 03:22,1, gênant | Le retrait a suffi | « Retirez un bloc […] ici, le bouton. » | L’alerte de poids disparaît après 03:25,5 | Ajouter « L’alerte de poids disparaît. » | S07 l. 173-174 ; C4 l. 302-306 ; J4 l. 49-50 |
| 07-11, 03:29,4, bloquant | La copie a réussi | « Relisez la lettre allégée, puis copiez-la. » | « Courriel copié en HTML et texte. » à 03:35,6 | « Activez Copier le courriel. Le message Courriel copié confirme. » | S07 l. 178-183 ; C4 l. 316-321 ; J4 l. 51 |

Pour 07-8, la règle donnée 90 secondes plus tôt permet de déduire la sélection : le niveau passe de bloquant à gênant.

Pour 07-11, la voix d’origine disait « copiez : plus rien n’est signalé » (`film-unique-partie4/provenance-manifest.json`, l. 650). L’adaptation du film long a retiré ce résultat.

### 08 Réutiliser ses modèles et son identité de service

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 08-1, 00:04,0, bloquant | Comment enregistrer un modèle | « Une newsletter qui revient chaque mois devient un modèle. » | « Mes modèles », « Nom du modèle à enregistrer », « Enregistrer cette newsletter comme modèle » | « Ouvrez Mes modèles, donnez un nom, puis activez Enregistrer cette newsletter comme modèle. » | S08 l. 3-4 ; C4 l. 326-331 |
| 08-2, 00:10,4, mineur | Modèle à choisir, nom obtenu, objet remplacé | « créez depuis ce modèle » | Liste « Modèles enregistrés » ; « Lettre mensuelle · newsletter » ; message : l’objet daté est remplacé par le nom, à mettre à jour avant l’envoi | Ajouter « Dans Modèles enregistrés, choisissez-le. » et « Mettez l’objet à jour. » | S08 l. 8-13 ; C4 l. 336-339 ; J4 l. 53 ; image à 00:14,5 |
| 08-3, 00:27,7, bloquant | Comment enregistrer l’identité | « L’identité de service enregistre l’en-tête et les pieds de page » | « Identités de service », « Nom de l’identité à enregistrer », « Enregistrer l’identité » | « Ouvrez Identités de service, donnez un nom, puis activez Enregistrer l’identité. » | S08 l. 26-27 ; C4 l. 348-353 |
| 08-4, 00:36,3, gênant | Chemin vers le plan | « partez du plan Invitation » | « Retour à Mes newsletters », « Point de départ », « Créer une newsletter » | Nommer les trois commandes | S08 l. 31-32 ; C4 l. 361-366 ; SB l. 196 |
| 08-5, 00:44,3, bloquant | Action qui applique l’identité, preuve | « L’invitation prend l’en-tête et les pieds de la lettre. » | « Partenariats » choisi, « Appliquer » activé, « Identité « Partenariats » appliquée » à 00:49,2 | « Dans Identités enregistrées, choisissez Partenariats, puis Appliquer. Un message confirme. » | S08 l. 36-42 ; C4 l. 373-381 ; J4 l. 59 |

### 09 Trouver de l’aide dans le guide

| Repère et niveau | Information essentielle | Dit | Seulement à l’écran | Correction minimale | Source |
| --- | --- | --- | --- | --- | --- |
| 09-1, 00:04,0 à 00:14,6, gênant | Sujets du guide et noms de ses sections | JSON, plusieurs fenêtres, récupération après une erreur | « Tout effacer », « Mises à jour » et les noms de section | Dire les deux sujets manquants ; mettre les noms de section dans la description de la vidéo | S09 l. 3-12 ; C4 l. 402-404 |

L’index annonce pourtant « les mises à jour » pour cette vidéo (`Ouvrir les tutoriels.html`, l. 25).

## Silences, titres et fins examinés

- **02, 00:15,7 à 00:20,9** : aucune commande activée. Les quatre cartes sont déjà visibles à 00:04,8. La page descend ensuite vers « Point de départ », puis remonte ; `cards_shown`, à 00:15,9, marque la fin de ce retour (C1, l. 58 à 72 ; J1, l. 59 à 68 ; images à 00:04,8, 00:12,0 et 00:15,9). Le manque est dans la phrase suivante (02-1).
- **03, 00:58,1 à 01:02,2** : aucun événement au journal entre la fin du remplissage et l’ouverture du pied à 01:02,1. L’aperçu défile surtout avant ce silence, puis le script prépare le déplacement vers le pied (C1, l. 179 à 186). La voix a prévenu : « Ici, nous accélérons. »
- **09, 00:16,0 à la fin** : l’accueil s’affiche, aucun événement ensuite. La voix invite à revenir à « Mes newsletters ». En haut de l’image reste un message du tutoriel précédent, « Identité « Partenariats » appliquée… », vu à 00:16,5 et à 00:23,8 (C4, l. 379 à 382 et 407 à 414). La voix ne le dit pas, et il ne sert pas la tâche du 09 : aucun écart compté. C’est un jugement d’agent ; il pourrait au contraire gêner la personne qui regarde.
- **Titres de 02, 04 et 09** : le sens revient dans la première phrase (S02, l. 3 ; S04, l. 3) ou la première idée (S09, l. 3 à 12).
- **Titres de 05 à 08** : le sens revient en partie dans les premières phrases. « Identité de service », au titre de 08, n’est dit qu’à 00:27,7 (S08, l. 26). Le titre de 03 est traité en 03-1, celui de 01 plus haut.
- **Fins de 01 à 05, 07 et 08** : aucune commande ni résultat nouveau après la dernière phrase, d’après les journaux. La fin de 06 et les cartons du tutoriel suivant restent à examiner. Dans 03, l’aperçu finit de défiler jusqu’au lien de désabonnement à 01:11,2 ; la voix vient de dire « relisez tout le courriel ».
- **Bons modèles** : 08 à 01:02,6, « choisissez-la dans Newsletter ouverte, puis Ouvrir cette newsletter » (S08, l. 55-60) ; 03 à 00:28,3, commandes « Voir ce bloc dans l’aperçu » et « Revenir au champ » nommées (S03, l. 27-32).
- **Glisser à la souris, 07 à 01:20,2** : non bloquant (hypothèse), car « Monter », « Descendre » et « Déplacer à cette position » sont déjà dits (S07, l. 55-65).

À l’inverse, le silence de 07 vers 02:28 cache une sélection (07-8). La durée du silence ne départage donc pas ces cas.

## Relevé par séquence

Une séquence est une scène du storyboard (SB, l. 72 à 213). Les informations présentes seulement dans la transcription ne figurent pas ici : il n’y en a aucune. Les scènes qui portent un écart sont décrites dans la liste ci-dessus :

- **01** : scène 3 (01-1).
- **02** : scènes 6, 7 et 8 (02-1 à 02-3).
- **03** : carton (03-1), scènes 10 et 11 (03-2), 14 (03-3), 16 (03-4).
- **04** : scènes 17 (04-1), 19 (04-2), 21 (04-3).
- **05** : scènes 24 (05-1), 28 (05-2), 32 (05-3).
- **06** : scènes 36 (06-1), 37 (06-2), 38 (06-3), 40 (06-4), 41 (06-5), 42 (06-6), 44 (06-7), 45 et 46 (06-8).
- **07** : scènes 48 (07-1), 49 (07-2), 50, 51, 57 et 59 (07-3), 52 à 54 (07-4), 61 et 62 (07-5), 62 et 63 (07-6), 66 (07-7), 67 (07-8), 71 (07-9), 72 (07-10), 73 (07-11).
- **08** : scènes 74 (08-1), 75 (08-2), 77 (08-3), 78 (08-4), 79 (08-5).
- **09** : scène 82 (09-1).

Les scènes 9, 39, 47, 76 et 80 restent à réexaminer (voir « Ce qui reste UNVERIFIED »). Pour les autres, ce relevé n’a pas retenu d’écart, sans exclure qu’il en reste :

| Scène et instant | Visible pendant la parole | Ce que dit la voix | Pourquoi aucun écart |
| --- | --- | --- | --- |
| 1, 01 à 00:01,8 | Accueil de l’atelier | Fonction de l’atelier, pas d’envoi | Aucune commande |
| 2, 01 à 00:10,8 | « Version web · disponible hors connexion » | Navigateur, sans compte, hors connexion | Même information |
| 4, 02 à 00:04,0 | « Exemples », puis « Point de départ » | Un exemple, ou un plan plus bas | Le plan est l’objet de 07-1 |
| 5, 02 à 00:13,3 | Retour aux quatre cartes | On commence par une newsletter remplie | Aucune commande |
| 12, 03 à 00:28,3 | Deux commandes activées | Les deux sont nommées | Bon modèle |
| 13, 03 à 00:36,0 | Bloc « 2. Titre principal », saisie | « Même geste pour le titre » | Bloc et geste dits |
| 15, 03 à 00:54,0 | Chapô, signataire et paragraphe remplis d’un coup | « Remplacez de même les textes », « nous accélérons » | Geste déjà décrit |
| 18, 04 à 00:12,6 | « Annuler », « Copier quand même » | Les deux noms et leurs effets | Même information |
| 20, 04 à 00:25,8 | Adresse, puis texte du lien | L’adresse à mettre, le texte à accorder | Champs décrits ; noms exacts non dits |
| 22, 04 à 00:42,0 | « Télécharger le HTML » activé | Nom, effet et limite pour Outlook | Même information |
| 23, 04 à 00:53,7 | Carton « ne copiez rien d’autre » | Même consigne | Même information |
| 25, 05 à 00:15,0 | Courriel collé dans l’Outlook classique | Clic dans le corps, Ctrl+V | Même information |
| 26, 05 à 00:24,2 | Texte affiché en Marianne sur ce poste | Arial si Marianne manque | Cas dit, non montré |
| 27, 05 à 00:33,2 | Menu du bouton « Coller » | Bouton et commande nommés | Même information |
| 29, 05 à 00:50,4 | Courriel collé dans le nouvel Outlook | Ctrl+V garde la mise en forme | Même information |
| 30, 05 à 00:57,8 | Menu « Coller » | Trois commandes nommées | La troisième est dite seulement |
| 31, 05 à 01:07,7 | Deux messages prêts | Objet, destinataire, envoi | Même information |
| 33, 05 à 01:26,2 | Carton de dépannage en trois points | Les trois points | Même information |
| 34, 06 à 00:01,8 | Carte de la newsletter | Rôle de « Mes newsletters », enregistrement local | Aucune commande |
| 35, 06 à 00:12,1 | « Reprendre « Fermeture de l’accueil » » activé | « Reprendre », puis le titre d’une carte | Nom et effet dits |
| 43, 06 à 01:31,1 | Atelier portable, sans newsletter | Hors réseau, newsletters séparées | Sens conservé |
| 55, 07 à 01:01,8 | « Monter », « Descendre » activés | Les deux noms et l’effet | Même information |
| 56, 07 à 01:07,5 | « Déplacer à la position », puis « Déplacer à cette position » | Choisir la position, nom du bouton | Nom exact de la liste non dit, sens conservé |
| 58, 07 à 01:20,2 | Glisser à la souris | Geste facultatif | Autre moyen déjà dit |
| 60, 07 à 01:33,1 | « Revenir au bloc sélectionné » activé | Nom et effet | Même information |
| 64, 07 à 02:01,8 | « Retirer l’image », puis la liste des sources | Nom et effet ; adresse en ligne possible | Renvoi au guide dit |
| 65, 07 à 02:11,2 | Adresse et intitulé du lien source saisis | « Un lien source facultatif », son effet | Champ presque nommé |
| 68, 07 à 02:41,1 | Bloc « Lien de désabonnement » retiré | « retirez l’ancien bloc » | Bouton traité en 07-3 |
| 69, 07 à 02:52,4 | « Ajouter un lien » activé, deux champs saisis, « Retirer le lien 1 » désigné | Les deux commandes et leur effet | Même information |
| 70, 07 à 03:02,5 | Textes et liens remplis d’un coup | « Remplissez chaque bloc », « nous accélérons » | Geste déjà décrit |
| 81, 08 à 01:02,6 | Liste, puis bouton activé | Les deux noms | Bon modèle |
| 83, 09 à 00:15,0 | Accueil et message hérité | Retour possible à « Mes newsletters » | Voir la fin de 09, plus haut |

Ce relevé vient des scripts et des journaux, complétés par les images extraites. Un changement visuel que le script ne provoque pas, entre deux images extraites, reste UNVERIFIED.

## Noms accessibles exacts

Les corrections citent le plus souvent le texte visible. Dans la page capturée, certains boutons portent un nom accessible plus long. Le nom qui dépend de la newsletter est donné pour le film.

| Écart | Texte visible | Nom accessible exact |
| --- | --- | --- |
| 02-1 | Prévisualiser | « Prévisualiser l’exemple « Information de service » » |
| 02-2 | Créer à partir de cet exemple | « Créer à partir de cet exemple « Information de service » » |
| 03-2 à 03-4 | 5. Bouton primaire, par exemple | Numéro, nom du bloc, puis début de son contenu : « 5. Bouton primaire Prendre rendez-vous » |
| 04-2 | Aller au bloc 7 | Identique, numéro compris |
| 06-2 | Dupliquer, sur la carte | « Dupliquer la newsletter Fermeture de l’accueil » |
| 06-3 | Renommer, sur la carte | « Renommer la newsletter Fermeture de l’accueil » avant renommage, suivi de « · copie » |
| 06-5 | Supprimer, sur la carte | « Supprimer la newsletter Fermeture de l’accueil, édition suivante » |
| 06-7 | Ajouter une newsletter ou une sauvegarde depuis un fichier | Identique ; Chromium expose ce champ comme un bouton |
| 07-3 | Annuler le retrait du bloc… | « Annuler le retrait du bloc « Section et accroche · lavande » » |
| 07-3 | Annuler le déplacement du bloc… | « Annuler le déplacement du bloc « Bouton primaire » », puis « … « Article sans image » » |

Sources : `film-unique-partie1/atelier/index.html`, l. 1802, 1808, 1837, 2412, 2655 et 2827. Ce fichier n’est pas versionné : le rejeu demande une copie conforme à l’empreinte du manifeste (`film-unique-partie1/provenance-manifest.json`, l. 30). Les noms de 02, le modèle des noms de bloc et de carte, « Aller au bloc » et le champ de 06-7 ont aussi été lus dans l’arbre d’accessibilité de Chromium. Les noms propres au film en sont déduits.

Deux points pour écrire la voix :

- Chaque nom long commence par le texte visible : dire ce texte et la carte ou l’exemple concerné reste une formulation exacte. Le nom complet peut aller dans la description de la vidéo.
- Le bouton de l’éditeur « Dupliquer la newsletter » et celui de la carte « Dupliquer la newsletter Fermeture de l’accueil » se ressemblent. Dire « dans l’éditeur » ou « sur la carte » les distingue.

Leur annonce par VoiceOver ou NVDA reste UNVERIFIED.

## Manipulation réelle ou simulation

Le storyboard donne une nature à chaque scène (SB, l. 13 à 20). Le relevé ci-dessous vient des scripts : une commande est « désignée » quand le pointeur s’y arrête sans clic.

| Instant | Commande désignée, sans activation | Source |
| --- | --- | --- |
| 04 à 00:13,3 et 00:15,7 | « Annuler », « Copier quand même » | C1 l. 216-218 ; SB l. 105 |
| 06 à 00:20,8 et 00:22,8 | « Dupliquer la newsletter », « Supprimer la newsletter » | C3 l. 62-63 ; SB l. 142 |
| 06 à 00:59,8 | « Exporter la newsletter ouverte » | C3 l. 107 ; J3 l. 91-92 ; SB l. 146 |
| 06 à 01:21,4 | « Télécharger l’atelier portable » | C3 l. 130 ; SB l. 148 |
| 07 à 02:02,6 et 02:05,3 | « Retirer l’image », liste « Source - Vignette de l’article » | C4 l. 185-186 ; SB l. 177 |
| 07 à 02:59,3 | « Retirer le lien 1 » | C4 l. 257 ; J4 l. 249-250 ; SB l. 182 |
| 07 à 03:18,6 | « Comprendre le poids du courriel et les repères » | C4 l. 295 ; SB l. 184 |
| 08 à 00:21,1 | « Retirer le modèle » | C4 l. 343 ; SB l. 194 |
| 08 à 00:55,7 | « Retirer l’identité » | C4 l. 389 ; SB l. 198 |

« Exporter la newsletter ouverte » est dit à 00:50,4, mais désigné neuf secondes plus tard, pendant une autre phrase. « Comprendre le poids du courriel et les repères » n’est pas dit.

Autres cas où la voix ne signale pas la différence :

- **Commande dite, sans être activée ni désignée** : « Installer l’atelier » (01), ouvrir une carte par son titre et « Restaurer l’état précédent » (06), « Coller malgré tout » (05).
- **Valeur posée par le script** dans une liste ou un sélecteur de fichier : SB, l. 150, 151, 161, 166, 169, 175, 180, 193, 196, 197 et 199.
- **Page ouverte par le script** : 06 à 01:31,4, alors que la voix parle d’un double-clic, et à 02:13,8 (SB, l. 149 et 153).
- **Captures fixes d’Outlook** : seul le bandeau les présente comme telles (O, l. 28 à 63).

Le remplissage accéléré, lui, est annoncé : « Ici, nous accélérons » (SB, l. 96 et 183).

L’effet de ces différences sur la tâche est UNVERIFIED : aucun essai ne permet de dire qu’elles gênent, ni qu’elles ne gênent pas. Le relevé du 5 décembre laisse d’ailleurs ouvertes deux questions de ce type pour Outlook (l. 42 et 43). Proposition : dire « sans l’activer » au moins là où l’auditeur pourrait croire une suppression ou un envoi effectué.

## Capsules et maquettes

**Capsules, lecture partielle.** Les 41 transcriptions ont été lues, sans relevé horodaté. Un repérage automatique sur les 38 capsules de la série retrouve 24 libellés de champ sur 149, sans tenir compte de la casse ni des titres. D’autres sont paraphrasés : ce chiffre n’est pas un nombre d’écarts. Deux points à écouter :

- « 33 Appel à contribution et bouton » commence par « Cette version ajoute un bouton », qui suppose une autre capsule connue (`transcript.txt`, l. 2).
- La capsule du bouton primaire désigne ses deux champs et dit son résultat : elle peut servir de modèle (`bouton-primaire/transcript.txt`, l. 3 à 5).

**Réservation V2, film approuvé, à ne pas modifier.** La voix dit « Un message confirme la salle et l’option » sans citer le message (`transcript.txt`, l. 3). Le texte exact est « Salle Érable réservée avec vidéoprojecteur. » (`capture-events.json`, l. 36). Le film ne montre que le succès ; les deux autres messages n’existent que dans la page (`booking.html`, l. 40 et 41).

**Fenêtres modales, film approuvé, à ne pas modifier.** Les deux versions ne sont pas à égalité (`captions.srt` et `capture-events.json` du récapitulatif) :

- **Version corrigée** : la voix dit que la fenêtre se ferme et que le focus revient au bouton (`captions.srt`, l. 58-59). Le journal le confirme (l. 11 et 12).
- **Version fautive** : la voix dit que la fenêtre reste ouverte (l. 26-27). Elle situe le focus avant Échap, sur le lien « Consulter l’aide » (l. 17-18), pas après. Le journal ne mesure pas non plus le focus après Échap (l. 3 à 5).

Sur une copie de la page, dans Chromium, les gestes du film (Tab, puis Échap) laissent le focus sur « Consulter l’aide ». Sans Tab, il reste sur « Supprimer mon compte ». Savoir si l’auditeur comprend où est le focus dans la version fautive est UNVERIFIED. Ce point n’entre pas dans le décompte, limité aux tutoriels.

Le titre n’est pas dit, mais « focus » et « fenêtre » arrivent dans la première scène (l. 3 à 9).

## Grille courte à intégrer

Garder les six questions existantes : chemin, libellé, rôle, action, état, résultat. Ajouter :

> 7. **Entre les consignes** — À chaque titre, changement d’écran ou de sélection, attente, erreur et fin : que sait-on en écoutant seulement ? Si rien d’utile ne change, garder la pause.

L’utilité de cette question est une déduction tirée des écarts 02-2, 03-1, 07-5, 07-8 et 07-10. Aucun essai ne la démontre encore.

Où l’utiliser, sans nouveau document :

- **Storyboard et voix** : écrire la commande que le script active, puis le message qui prouve le résultat.
- **Adaptation d’un film long** : relire les phrases remplacées. Deux changements viennent de là : l’antécédent du pronom s’éloigne en 02-1, le résultat disparaît en 07-11.
- **Transcription** : y placer le titre, comme le fait déjà le générateur commun.
- **Recette** : inscrire « consigne suivie sans l’image » dans `open_checks` de la fiche, tant que l’essai humain manque.
- **Réécoute** : noter le repère de l’écart dans l’outil de #133, quand il existera.

## Scénarios pour l’essai humain

Aucun n’a été exécuté avec une personne. Les résultats attendus des maquettes ont été obtenus au clavier dans Chromium, sur des copies. Les scénarios s’adressent à une personne volontaire, avec VoiceOver, puis NVDA si disponible.

### Règles communes

- Recueillir le consentement. Ne publier aucun nom.
- La personne n’a vu ni le film ni la page. Image masquée, son seul.
- Lire la consigne telle quelle, sans souffler la réponse. Noter la réponse mot pour mot.
- Laisser la personne naviguer à sa façon. Ne proposer aucun raccourci de lecteur d’écran.
- Pour comparer avant et après, faire passer chaque formulation à des personnes différentes, sur la même page et avec le même mode, voix ou texte. Une personne ne passe qu’une formulation par tâche.
- Passer la comparaison (première étape des scénarios 5 et 6) avant tout autre essai sur la même page, scénario 4 compris.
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

### Scénario 5, réservation

- **Matériel** : la même page, rechargée avant chaque essai.

**Étape 1, comparaison de A et B.** Lire la formulation A (grille, ligne 18) à une personne, la formulation B (ligne 20) à une autre, sans rien y changer.

- **Résultat attendu dans les deux cas** : « Salle Érable réservée avec vidéoprojecteur. »
- **Question** : « Avez-vous terminé ? À quoi le savez-vous ? »
- **À noter** : le message réellement affiché, relevé par l’observateur, puis la réponse. B contient le message attendu : le répéter ne prouve pas qu’il a été entendu. C’est le message affiché qui dit si la tâche est accomplie.

**Étape 2, trois résultats à distinguer.** La même personne peut continuer. Ces essais n’entrent pas dans la comparaison, car elle connaît alors la page. Varier l’ordre. Les consignes ne donnent pas la réponse :

| Essai | Consigne à lire | Message attendu |
| --- | --- | --- |
| Sans salle | « Ne choisissez pas de salle. Activez le bouton Réserver. » | « Choisissez une salle avant de réserver. » |
| Salle sans option | « Dans Choisir une salle, activez Salle Érable 12 places. Ne cochez pas Ajouter un vidéoprojecteur. Activez Réserver. » | « Salle Érable réservée sans vidéoprojecteur. » |
| Salle avec option | « Dans Choisir une salle, activez Salle Érable 12 places. Cochez Ajouter un vidéoprojecteur. Activez Réserver. » | « Salle Érable réservée avec vidéoprojecteur. » |

- **Question, chaque fois** : « Que s’est-il passé ? Est-ce réservé, et avec quoi ? »
- **Réussite** : les trois résultats sont distingués sans aide. Préciser que la page n’envoie rien.

### Scénario 6, dialogue, Échap et focus

- **Matériel** : `ff59-film-fenetres-modales-recap/modales.html`, rechargée avant chaque essai.
- **Avant de commencer, pour tous** : dire que la page est fictive, et ne jamais activer « Supprimer ».

**Étape 1, comparaison de A et B sur la version corrigée.** Lire la formulation A (grille, ligne 28) à une personne, la formulation B (ligne 30) à une autre, sans rien y changer. Le « bouton du bas » de A est celui de la version corrigée.

- **Question** : « La fenêtre est-elle fermée ? Où êtes-vous dans la page ? »
- **Attendu** : fermée, focus sur « Supprimer mon compte » de la section « Version corrigée » (`modales.html`, l. 73).
- **Échec à noter** : la personne ouvre la version fautive, car les deux boutons ont le même nom.

**Étape 2, version fautive.** Ne pas employer B ici : elle demande de vérifier le focus sur « Annuler », ce qui échoue dès l’ouverture, et de s’arrêter. Lire plutôt :

> « Dans la section Version fautive, activez Supprimer mon compte. Sans rien faire d’autre, appuyez une fois sur Échap. N’activez jamais Supprimer. Puis arrêtez-vous. »

- **Question** : la même qu’à l’étape 1.
- **Attendu** : toujours ouverte (`capture-events.json`, l. 5). Dans Chromium, sans autre touche, le focus reste sur « Supprimer mon compte » de cette section. La position du curseur d’un lecteur d’écran peut différer : UNVERIFIED.
- **Échec à noter** : la personne croit la fenêtre fermée, ou ne peut pas dire si elle l’est.
- **Après la réponse** : recharger la page.

### Répartition minimale

Deux personnes suffisent pour une première comparaison : l’une reçoit A pour la réservation et B pour le dialogue, l’autre B puis A. Cela donne des observations, pas une mesure générale. Avec une seule personne, la comparaison n’est pas possible et reste UNVERIFIED.

### Relevé, un par essai

Date ___ · lecteur d’écran et version ___ · navigateur ___ · scénario ___ · formulation ___ · voix ou texte ___ · réponse mot pour mot ___ · réussite sans aide ___ · erreurs ___ · blocages ___ · aides ___ · temps ___ . Laisser vide toute mesure absente.

## Ce qui reste UNVERIFIED

- **Essais humains** : aucun essai avec VoiceOver ou NVDA, aucune écoute. Aucune validation n’est déduite de ce rapport.
- **Image** : présence et lisibilité de chaque libellé dans les MP4 livrés, hors des images regardées.
- **Comparaison complète entre commandes activées et voix** : attendue. Le décompte de 39 est un minimum.
- **Scène 9** : saisie du nom et de l’objet non examinée.
- **Scène 39** : « Exporter » vise la carte d’origine, alors que la newsletter ouverte est la copie. À réexaminer.
- **Scène 47** : le film finit sur « Lecture de vos newsletters… », sans montrer la carte. À réexaminer.
- **Scènes 76 et 80** : le retrait demande une confirmation que la voix ne dit pas. À réexaminer.
- **Transitions** : le carton du tutoriel suivant apparaît à la fin de 02, 03 et 07. Effet UNVERIFIED.
- **Gravité** : les 39 niveaux, dont les 12 « bloquant », sont des hypothèses. Les scénarios 1 à 3 n’en éprouvent que deux, 03-1 et 07-11.
- **Bénéfice** : effet de la septième question et des corrections sur la compréhension.
- **Comparaison avant et après** : protocole écrit, aucun essai.
- **Annonces vocales** : restitution des messages de l’atelier et des maquettes par un lecteur d’écran.
- **Clavier** : les tutoriels disent « cliquez ». Un autre film affirme que l’atelier s’utilise entièrement au clavier (`essai-builder-clavier/transcript.txt`, l. 2) ; non revérifié ici.
- **Capsules** : pas de liste horodatée, lecture des textes seulement.
- **Formulations corrigées** : ni synthétisées, ni minutées. Plusieurs allongent la voix.
## Questions pour Alex

1. Acceptes-tu l’ajout minimal : la septième question et le renvoi dans `film-chain/README.md` ?
2. Les 9 tutoriels restent-ils tels quels ? Sinon, les écarts 07-11, 06-5 et 08-1 seraient à traiter d’abord.
3. Qui pourrait faire les scénarios 4 à 6 avec VoiceOver, et quelqu’un dispose-t-il de NVDA ?
4. Faut-il un relevé horodaté des 41 capsules, ou attendre le résultat des premiers essais ?
5. L’issue demande des « tâches authentiques autorisées ». Les deux maquettes, fictives, te conviennent-elles, ou faut-il une tâche dans l’atelier réel ?

## Contrôles rejouables

Depuis n’importe quel dossier du dépôt. Décompte des écarts par niveau :

```bash
cd "$(git rev-parse --show-toplevel)"
awk -F'|' '$2 ~ /^ 0[1-9]-[0-9]+,/ {n = split($2, a, " "); c[a[n]]++; t++}
  END {print t, "écarts :", c["bloquant"], "bloquants,", c["gênant"], "gênants,", c["mineur"], "mineurs"}' \
  research/consignes-voiceover-127-2027-01-01.md
```

Sortie : `39 écarts : 12 bloquants, 23 gênants, 4 mineurs`.

Instant d’un geste, ici la sélection de 07-8 :

```bash
cd "$(git rev-parse --show-toplevel)/experiments/2026-11-23-macbook-pro"
python3 - <<'EOF'
import json
load = lambda path: json.load(open(path, encoding="utf-8"))
part = "film-unique-partie4"
event = next(e for e in load(f"{part}/capture-events.json")["events"] if e["name"] == "last_block_clicked")
start = next(p["debut_s"] for p in load("film-unique-assemblage/assemblage.json")["parties"] if p["partie"] == part)
video = load("film-unique-chapitres/Tutoriels/provenance.json")[6]
t = event["script_s"] + start - video["start_ms"] / 1000 + video["intro_ms"] / 1000
print(video["title"], f"{t:.3f} s")
EOF
```

Sortie : `Composer une newsletter à partir d’un plan 148.847 s`, soit 02:28,8.

## Relecture indépendante

- **Deux relectures par Codex, le 1er janvier 2027** : FAIL les deux fois ; verdict global jugé défendable les deux fois.
- **Seconde relecture** : les affirmations contestées sont corrigées ou retirées dans cette version. Vérification de clôture par Codex, bornée à ces points : PASS, aucun point ouvert.

Réserves non levées : l’inventaire reste incomplet. Les scènes 9, 39, 47, 76 et 80 et les transitions entre tutoriels sont inscrites comme reste à faire, sans gravité attribuée ni ajout au décompte.
