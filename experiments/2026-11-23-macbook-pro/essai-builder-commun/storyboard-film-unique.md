# Storyboard du film unique : créer sa newsletter, de l'ouverture à l'envoi de test

Version 5 du 30 novembre 2026, à valider avant tout tournage. Elle corrige les constats de l'audit logique ShipGuard (`visual-tests/_results/logic-report.md`, 7 violations, 4 risques) et s'appuie sur une répétition complète du parcours dans l'atelier réel (section « Répétition »). Constat préalable : [film-unique-cadrage.md](film-unique-cadrage.md).

## Principes

- **Toutes les fonctionnalités, du plus utile au plus rare.** Les chapitres 1 à 5 mènent au premier test envoyé, vers 6 minutes. Les chapitres 6 à 8 couvrent chacun une famille de fonctions : gérer et sauvegarder, composer sans exemple, réutiliser. Le chapitre 9 nomme les fonctions de secours et renvoie au guide écrit.
- **Deux newsletters, annoncées.** Chapitres 1 à 6 : un service annonce la fermeture exceptionnelle de son accueil, à partir de l'exemple « Information de service ». Chapitres 7 et 8 : une lettre aux partenaires composée sans exemple. Chaque passage d'une newsletter ou d'une version de l'atelier à l'autre est une scène.
- **Une idée par scène.** Un geste, son résultat, une phrase de voix de 25 mots au plus. Les intitulés de l'écran sont dits mot pour mot.
- **L'utilisateur au centre.** La voix dit « vous ». Chaque chapitre s'ouvre par un carton qui dit ce que l'on saura faire ; les chapitres sont des repères navigables du film.
- **Honnêteté de l'image.** Chaque scène porte une seule de ces natures :
  - *filmé* : geste réel dans l'atelier, résultat observé par la capture ;
  - *filmé, valeur posée* : le pointeur va sur une liste native ou un sélecteur de fichier, le script pose la valeur, le résultat est observé ;
  - *filmé, accéléré* : le script remplit plusieurs champs d'un coup, la voix le dit, le résultat est observé ;
  - *filmé, ouvert par le script* : le script ouvre un fichier ou une page à la place du double-clic ou de la saisie d'adresse, l'atelier ouvert est observé ;
  - *montré* : le pointeur désigne une commande sans l'exécuter, la voix dit son effet, source citée ;
  - *capture fixe* : image faite dans la VM Windows, présentée comme telle par un bandeau qui porte sa date et ses versions ;
  - *dit* : carton et voix, rien à l'image ne le prouve.

## Le courriel du film

Valeurs établies par la répétition : avec les onze champs ci-dessous remplacés et le lien de désabonnement laissé intact, « Vérifier avant de copier » signale exactement un point ; après sa correction, la copie se fait sans fenêtre. Chaque lien mène à une page publique réelle qui correspond à son texte (réponse HTTP 200 vérifiée le 30 novembre 2026).

- « Objet du courriel » : « Fermeture exceptionnelle de l'accueil le vendredi 11 décembre ».

Les blocs, dans leur ordre :

1. « En-tête Marianne », « Nom du service » : « Service de démonstration (fictif) ».
2. « Titre principal » : « Fermeture exceptionnelle de l'accueil le vendredi 11 décembre ».
3. « Chapô signé » : « Chapô » réécrit pour le 11 décembre, finissant par « Vos démarches en ligne restent disponibles. » ; « Prénom et nom du signataire » : « Camille Martin (personne fictive) » ; « Fonction du signataire » : « Responsable de l'accueil, Service de démonstration (fictif) ».
4. « Paragraphe · blanc », « Texte du paragraphe » : réécrit, réouverture le lundi 14 décembre.
5. « Bouton primaire » : « Adresse HTTPS du bouton » : `https://www.service-public.gouv.fr/` ; « Texte du bouton » : « Faire vos démarches en ligne ».
6. « Pied de page Marianne » : « Mention d'abonnement » réécrite ; « Adresse HTTPS ou mailto de la politique de données personnelles » : `https://www.service-public.gouv.fr/P10001` (page « Données personnelles et sécurité ») ; « Texte du lien vers la politique de données personnelles » : « Lire notre politique de données personnelles » ; « Nom du service » : « Service de démonstration (fictif) ».
7. « Lien de désabonnement » : « Adresse HTTPS ou mailto de désabonnement » laissée à `https://lettre.exemple.invalid/desabonnement` jusqu'à la scène 19, puis `https://www.service-public.gouv.fr/actualites/lettresp/abonnement` ; « Texte du lien de désabonnement » : « gérez votre abonnement. ».

Restent inchangées, et la vérification ne les signale pas : les alternatives « République française » des logos et la phrase « Si vous ne souhaitez plus recevoir ces messages, ».

## Chapitre 1 : ouvrir l'atelier

Carton : « Ce que fait l'atelier, et où le trouver ».

1. *Filmé.* Accueil de l'atelier en ligne. Voix : « L'atelier prépare des newsletters aux couleurs de l'État. Il ne les envoie pas : vous les collez dans votre messagerie. »
2. *Filmé.* Le pointeur désigne « Version web · disponible hors connexion ». Voix : « Il s'ouvre dans le navigateur, depuis son adresse, sans compte. Une fois chargé, il fonctionne même hors connexion. »
3. *Dit.* Carton : « Installer l'atelier ». Voix : « Si votre navigateur le propose, Installer l'atelier l'ajoute à vos applications. C'est facultatif. »

## Chapitre 2 : partir d'un exemple

Carton : « Créer sa newsletter à partir d'un exemple ».

4. *Filmé.* Le pointeur désigne « Point de départ », puis « Exemples ». Voix : « Deux façons de commencer : un plan que vous composez vous-même, ou un exemple déjà rempli. »
5. *Filmé.* Défilement jusqu'à « Exemples », quatre cartes. Voix : « Commençons par un exemple, le plus simple. Le plan viendra au chapitre 7. »
6. *Filmé.* « Prévisualiser » sur « Information de service », la fenêtre « Aperçu en lecture seule » s'ouvre, puis « Fermer ». Voix : « Prévisualiser le montre, en lecture seule, sans rien créer. »
7. *Filmé.* « Créer à partir de cet exemple », l'éditeur s'ouvre avec 7 blocs. Voix : « Créer à partir de cet exemple en fait votre newsletter. L'exemple, lui, ne change jamais. »
8. *Filmé.* Le pointeur désigne « Composants du courriel », puis l'aperçu. Voix : « À gauche, les blocs du courriel, dans l'ordre. À droite, l'aperçu, pour relire au fur et à mesure. »

## Chapitre 3 : remplacer les contenus

Carton : « Mettre ses propres textes et liens ».

9. *Filmé.* « Nom de la newsletter (obligatoire) », puis « Objet du courriel ». Voix : « Le nom sert à retrouver la newsletter. L'objet est un aide-mémoire : vous le recopierez dans votre messagerie. »
10. *Filmé.* Clic sur le bloc 1, « En-tête Marianne » ; ses champs s'ouvrent sous la liste. Voix : « Cliquez sur un bloc : ses champs s'ouvrent juste en dessous. »
11. *Filmé.* « Nom du service » : « Votre service » est remplacé ; l'aperçu change. Voix : « Remplacez Votre service par le nom de votre service. L'aperçu suit pendant que vous tapez. »
12. *Filmé.* Bloc 2, « Titre principal », saisie de la nouvelle date. Voix : « Même geste pour le titre : cliquez sur le bloc, remplacez le texte. »
13. *Filmé.* Bloc 5, « Bouton primaire » : adresse, puis « Faire vos démarches en ligne ». Voix : « Un lien est une adresse complète, en https, qui mène bien à ce que son texte annonce. »
14. *Filmé, accéléré.* Le script remplit les autres champs de « Le courriel du film », sauf le désabonnement ; la caméra parcourt l'aperçu. Voix : « Remplacez de même les autres textes et liens de l'exemple. Ici, nous accélérons. »

## Chapitre 4 : vérifier et copier

Carton : « Laisser l'atelier relire avec vous ».

15. *Filmé.* Défilement de l'aperçu de haut en bas. Voix : « Relisez le courriel en entier. Les liens de l'aperçu ne s'ouvrent pas : vérifiez leur adresse dans les champs. »
16. *Filmé.* « Copier le courriel » ; « Vérifier avant de copier » signale « Bloc 7 « Lien de désabonnement » : lien de démonstration vers lettre.exemple.invalid. ». Voix : « Avant de copier, l'atelier vérifie. Ici, il reste un lien de démonstration. »
17. *Filmé.* Le pointeur désigne « Annuler », puis « Copier quand même ». Voix : « Annuler ne copie rien. Copier quand même copie malgré tout : à éviter pour un vrai envoi. »
18. *Filmé.* « Aller au bloc 7 » : le curseur est dans « Adresse HTTPS ou mailto de désabonnement (obligatoire) ». Voix : « Aller au bloc vous mène droit au champ à corriger. »
19. *Filmé.* Saisie de la bonne adresse, puis de « gérez votre abonnement. ». Voix : « Corrigez l'adresse, et accordez le texte du lien. »
20. *Filmé.* « Copier le courriel » ; aucune fenêtre ; « Courriel copié en HTML et texte. Avant d'envoyer, faites-vous un envoi de test et vérifiez les liens et les images. ». Voix : « Plus rien n'est signalé : la copie se fait sans rouvrir la fenêtre. »
21. *Montré.* Le pointeur désigne « Comprendre le poids du courriel et les repères ». Voix : « Si le courriel devient trop lourd, l'atelier le signale ici et dit quoi alléger. » Source : README, « Bon à savoir » ; `shell.html`, ligne 32.
22. *Filmé.* « Télécharger le HTML » ; le fichier `Information-de-service-2026-11-30.html` est téléchargé. Voix : « Si le navigateur refuse la copie, Télécharger le HTML vous donne le courriel dans un fichier. »
23. *Dit.* Carton : « Entre la copie et le collage, ne copiez rien d'autre ». Voix : « Jusqu'au collage, ne copiez rien d'autre : saisissez destinataire et objet au clavier. »

## Chapitre 5 : coller dans Outlook, puis s'envoyer un test

Carton : « Votre courriel dans Outlook, classique ou nouveau ». Deux repères navigables : « Outlook classique », « Nouvel Outlook ».

Sources de la voix : rédaction enrichie, prise en main, section 5, étape 1 ; collage sans réglage et repli en Arial dans l'Outlook classique, qualification du builder du 28 novembre 2026 (`.claude/skills/newsletter-contribution/references/copy-and-reception.md`, lignes 94 à 106) ; réglage du nouvel Outlook, README, « Bon à savoir » ; texte brut, prise en main, « Quand ça coince ». Les captures de la VM en apportent la preuve à l'image, dans les versions qu'elles nomment.

24. *Capture fixe.* Nouveau message de l'Outlook classique, en HTML. Voix : « Ouvrez un nouveau message en rédaction enrichie, pas en texte brut. »
25. *Capture fixe.* Le courriel collé dans l'Outlook classique. Voix : « Dans l'Outlook classique, cliquez dans le corps et faites Ctrl+V. Aucun réglage n'est nécessaire. »
26. *Capture fixe.* Même capture, agrandie sur le texte. Voix : « Si la police Marianne n'est pas installée sur le poste, le texte s'affiche en Arial : c'est normal. »
27. *Capture fixe.* Nouvel Outlook, fenêtre du réglage du collage. Voix : « Dans le nouvel Outlook, réglez une fois le collage : bouton Coller, puis Définir le collage par défaut. »
28. *Capture fixe.* Même fenêtre, la ligne « Coller à partir d'autres applications » sur « Conserver la mise en forme source ». Voix : « Pour les autres applications, choisissez Conserver la mise en forme source, puis enregistrez. »
29. *Capture fixe.* Nouvel Outlook, courriel collé. Voix : « Désormais, Ctrl+V colle le courriel avec la mise en forme de l'atelier. »
30. *Capture fixe.* Objet saisi, destinataire : sa propre adresse, masquée à l'image. Voix : « Recopiez l'objet, mettez votre propre adresse en destinataire, et envoyez. »
31. *Capture fixe.* Le message reçu. Voix : « Ouvrez le message reçu : vérifiez la mise en page, les images, et ouvrez chaque lien. C'est lui qui fait foi. »
32. *Dit.* Carton de dépannage. Voix : « Couleurs ou images perdues ? Souvent, le message était en texte brut. Passez en rédaction enrichie, copiez de nouveau, puis recollez. »

## Chapitre 6 : gérer et sauvegarder ses newsletters

Carton : « Retrouver, organiser et sauvegarder ses newsletters ».

33. *Filmé.* « Retour à Mes newsletters » ; la newsletter est dans la liste. Voix : « Mes newsletters rassemble votre travail. Il est enregistré tout seul, mais seulement dans ce navigateur, sur ce poste. »
34. *Filmé.* « Dupliquer la newsletter » ; « Information de service · copie » apparaît. Voix : « Dupliquer la newsletter en fait une copie, par exemple pour préparer l'édition suivante. »
35. *Montré.* Le pointeur désigne « Renommer » sur la copie. Voix : « Renommer change son nom dans la liste. » Source : `library.js`, fenêtre « Renommer la newsletter ».
36. *Filmé.* Sur la copie, « Supprimer la newsletter », puis « Supprimer cette newsletter » ; « Newsletter supprimée ; les autres sont conservées. ». Voix : « Supprimer demande confirmation. Les fichiers déjà exportés, eux, restent sur votre poste. »
37. *Filmé.* « Sauvegarde et import », « Exporter la newsletter ouverte » ; un fichier `.courriel.json` est téléchargé. Voix : « Exporter la newsletter ouverte l'enregistre seule dans un fichier, par exemple pour la transmettre. »
38. *Filmé.* « Exporter Mes newsletters » ; `bibliotheque-courriels-2026-11-30.json` est téléchargé. Voix : « Exporter Mes newsletters sauvegarde tout : newsletters, modèles et identités. Faites-le régulièrement, et avant de changer de poste. »
39. *Montré.* Le pointeur désigne « Restaurer une sauvegarde ». Voix : « Restaurer une sauvegarde remplace tout par le contenu du fichier, après confirmation. Pour ajouter sans remplacer, utilisez l'import. »
40. *Filmé, ouvert par le script.* L'atelier portable s'ouvre. Voix : « L'atelier existe aussi en fichier, l'atelier portable : il se range dans vos documents et fonctionne sans réseau. »
41. *Filmé, valeur posée.* Dans le portable, « Ajouter une newsletter ou une sauvegarde depuis un fichier » ; « Import ajouté à Mes newsletters, avec ses images. Les newsletters existantes sont conservées. ». Voix : « Les deux versions ne partagent pas leurs newsletters. Votre fichier exporté les fait passer de l'une à l'autre. »
42. *Filmé, ouvert par le script.* Retour à l'atelier en ligne. Voix : « Revenons à la version en ligne pour la suite. »

## Chapitre 7 : composer sa newsletter sans exemple

Carton : « Partir d'un plan et choisir ses blocs ».

Fait du code (`shell.html`, ligne 8 ; `library-actions.js`, lignes 13 à 15) : il n'existe pas de newsletter entièrement vide. « Point de départ » offre trois plans, qui posent 7 ou 8 blocs du catalogue avec ses valeurs de démonstration. Le plan « Lettre d'information » pose 8 blocs : « En-tête Marianne », « Titre principal », « Section et accroche · lavande », deux « Article sans image », « Mise en avant · lavande », « Pied de page Marianne », « Lien de désabonnement ».

43. *Filmé, valeur posée.* « Point de départ » sur « Lettre d'information », puis « Créer une newsletter » ; 8 blocs. Voix : « Pour une lettre aux partenaires, composez vous-même : choisissez un point de départ, puis Créer une newsletter. »
44. *Filmé.* « Copier le courriel » : la fenêtre liste les valeurs de démonstration, puis « Annuler ». Voix : « L'atelier pose la charpente de ce message. Ses textes sont provisoires : la vérification les signale tant qu'ils restent. »
45. *Filmé.* « Retirer le bloc » sur « Section et accroche · lavande » ; 7 blocs. Voix : « Retirez ce qui ne vous sert pas. »
46. *Filmé.* « Annuler le retrait du bloc » ; 8 blocs. Voix : « Un retrait par erreur se rattrape aussitôt. »
47. *Filmé.* Clic sur le premier « Article sans image », ouverture de « Ajouter un composant ». Voix : « Le catalogue propose cinquante-deux composants : titres, textes, images, boutons, encadrés, chiffres clés, cartes, contacts. »
48. *Filmé.* « bouton » dans « Rechercher dans le catalogue » : « 4 composants sur 52 » ; « Bouton primaire » dans « Composant et variante », liste affichée dans la page ; aperçu. Voix : « Tapez un mot : la liste se réduit. Choisissez le composant et regardez son aperçu. »
49. *Filmé.* « Ajouter après le bloc sélectionné » ; « Bouton primaire » devient le bloc 5. Voix : « Il se place juste après le bloc que vous aviez choisi. »
50. *Filmé.* « Monter », puis « Descendre ». Voix : « Monter et Descendre le déplacent d'un rang. »
51. *Filmé, valeur posée.* « Déplacer à la position » sur 2, puis « Déplacer à cette position ». Voix : « Pour aller plus loin d'un coup, choisissez sa position, puis Déplacer à cette position. »
52. *Filmé.* « Annuler le déplacement du bloc » ; le bouton revient en position 5. Voix : « Un déplacement se rattrape aussi. »
53. *Filmé.* Glisser un bloc par sa poignée vers le haut de la liste. Voix : « À la souris, vous pouvez aussi glisser un bloc par sa poignée. »
54. *Filmé.* « Dupliquer le bloc » sur un article ; trois articles. Voix : « Dupliquer le bloc en fait une copie, par exemple pour un article de plus. »
55. *Filmé, valeur posée.* « Source - Vignette de l'article » sur « Depuis mon ordinateur », puis le fichier ; le bloc devient « Article avec vignette et lien », l'image est dans l'aperçu. Voix : « Pour une image, choisissez Depuis mon ordinateur, puis votre fichier. »
56. *Filmé.* Saisie de « Alternative textuelle de la vignette ». Voix : « Décrivez-la en quelques mots, pour qui ne la voit pas : par exemple, façade de l'accueil. »
57. *Montré.* Le pointeur désigne « Retirer l'image », puis l'option « Depuis une adresse en ligne ». Voix : « Retirer l'image l'enlève. Une image peut aussi venir d'une adresse en ligne : le guide d'utilisation en donne les conditions. »
58. *Filmé.* « Lien source facultatif du bloc » et « Intitulé du lien source » : « Lire le dossier complet » apparaît dans l'aperçu. Voix : « Un lien source facultatif ajoute, sous le bloc, un lien vers le texte complet. »
59. *Filmé.* Saisie de « www.exemple » dans ce champ : message « Lien en cours de saisie… » ; puis « Annuler les champs invalides ». Voix : « Une adresse incomplète bloque la copie. Annuler les champs invalides revient à la dernière version valide. »
60. *Filmé.* Retour à la liste des blocs. Voix : « Remplissez ensuite chaque bloc, puis vérifiez, copiez et collez comme aux chapitres 4 et 5. »

## Chapitre 8 : gagner du temps le mois suivant

Carton : « Modèles et identité de service ».

61. *Filmé.* Sur la lettre, « Mes modèles », « Nom du modèle à enregistrer » : « Lettre mensuelle », « Enregistrer cette newsletter comme modèle » ; il apparaît dans « Modèles enregistrés ». Voix : « Une newsletter qui revient chaque mois devient un modèle. »
62. *Filmé, valeur posée.* « Lettre mensuelle », « Créer depuis ce modèle » ; « Lettre mensuelle · newsletter » s'ajoute à « Newsletter ouverte ». Voix : « Le mois suivant, créez depuis ce modèle : une nouvelle newsletter, avec les mêmes blocs. »
63. *Montré.* Le pointeur désigne « Retirer le modèle ». Voix : « Retirer le modèle le supprime, sans toucher aux newsletters déjà créées avec lui. » Source : guide d'utilisation, « Modèles et sauvegarde ».
64. *Filmé, valeur posée.* « Newsletter ouverte » sur « Information de service » ; la newsletter de l'accueil s'ouvre. Voix : « Passons à la newsletter de l'accueil : choisissez-la dans Newsletter ouverte. »
65. *Filmé.* « Identités de service », « Nom de l'identité à enregistrer » : « Accueil des usagers », « Enregistrer l'identité » ; elle apparaît dans « Identités enregistrées ». Voix : « L'identité de service enregistre votre en-tête et votre pied de page. »
66. *Filmé, valeur posée.* « Newsletter ouverte » sur « Lettre d'information » ; son en-tête affiche encore le nom provisoire du plan. Voix : « Ouvrez la lettre aux partenaires : son en-tête est encore celui du plan. »
67. *Filmé, valeur posée.* « Accueil des usagers », « Appliquer » ; l'en-tête affiche « Service de démonstration (fictif) ». Voix : « Appliquez votre identité : en-tête et pied de page sont remplacés, le reste est conservé. »
68. *Montré.* Le pointeur désigne « Retirer l'identité ». Voix : « Retirer l'identité la supprime, sans toucher aux newsletters où vous l'avez appliquée. »

## Chapitre 9 : pour aller plus loin

Carton : « Le guide d'utilisation couvre le reste ».

69. *Dit.* Carton qui liste, avec la section du guide d'utilisation : « Importer du JSON » (« Importer du JSON générique ») ; liens supplémentaires du pied de page (« Composer ») ; plusieurs fenêtres et « Reprendre la main » (« Plusieurs fenêtres ») ; « Restaurer l'état précédent », « Enregistrer maintenant dans ce navigateur », « Tout effacer » (« Erreurs et récupération », « Gérer Mes newsletters ») ; mises à jour (« Variante web et mises à jour »). Voix : « Pour l'import d'un fichier JSON, les plusieurs fenêtres ou la récupération après une erreur, le guide d'utilisation vous accompagne. »
70. *Filmé.* Accueil de l'atelier. Voix : « Vous savez maintenant créer, vérifier, coller et sauvegarder vos newsletters. À vous de jouer. »

## Répétition du 30 novembre 2026

Parcours joué par Playwright (Chromium, `fr-FR`, 1920 × 1080), dans l'ordre des scènes : version web `app/distribution/web/` du builder à `79533cd` servie en local, puis `app/distribution/portable.html`, puis retour à la version web. Aucune erreur JavaScript. Scripts et sorties hors dépôt, dans le scratchpad de la session : `repetition/parcours-v5.cjs` et sa sortie `parcours-v5.json`, `repetition/sonde-supprimer.cjs`, `repetition/minimal.cjs`.

Établi par exécution, scène par scène : 2 (« Version web · disponible hors connexion ») ; 5 (quatre cartes) ; 6 ; 7 (7 blocs) ; 9 à 14 ; 16 (un seul point signalé) ; 18 (focus dans le champ) ; 20 (copie sans fenêtre, message exact) ; 22 (fichier HTML) ; 33 ; 34 (« Information de service · copie ») ; 36 (fenêtre, message exact) ; 37 et 38 (fichiers) ; 41 (message exact) ; 43 (8 blocs) ; 44 (valeurs de démonstration signalées) ; 45 et 46 (7 puis 8 blocs) ; 48 (« 4 composants sur 52 », « Bouton primaire ») ; 49 à 53 (ordres de la liste après chaque geste) ; 54 (trois articles) ; 55 (« Article avec vignette et lien », image dans l'aperçu) ; 56 ; 58 (intitulé dans l'aperçu) ; 59 (message, retour à la valeur valide) ; 61 et 62 (« Lettre mensuelle · newsletter », nouvelle entrée) ; 64 à 67 (en-tête de la lettre sans puis avec « Service de démonstration (fictif) »).

Constats de la répétition reportés dans le storyboard :

- « Appliquer » une identité sur la lettre n'a ouvert aucune fenêtre de confirmation : la scène 67 n'en annonce pas.
- Le résumé du poids n'apparaît pas pour ce courriel léger : la scène 21 désigne l'aide « Comprendre le poids du courriel et les repères » et reste *montrée*.
- Sur l'accueil de « Mes newsletters », « Supprimer la newsletter » vise la newsletter de la carte : la scène 36 se joue sur la carte de la copie.

Non établi par la répétition :

- Scène 11 : le changement de l'aperçu est vu sur capture ; la lecture du texte de l'aperçu par le script ne l'a pas retrouvé (retours à la ligne dans le nom du service).
- Scènes 35, 39, 57, 63, 68 : commandes *montrées*, non exécutées ; leur existence est vérifiée, leur effet vient du guide ou du code cité.
- Scènes 24 à 31 : Outlook, à faire dans la VM.

## Durée et fabrication

70 scènes, environ 14 minutes ; premier test vers 6 minutes. Mesure réelle après la synthèse de la voix.

La chaîne n'a produit jusqu'ici que des films de moins d'une minute, et rien dans son code ne fixe de limite de durée. Avant le film entier, une planche test : le chapitre 2 seul, rendu puis figé. Si la capture d'un seul tenant échoue, chaque chapitre est capturé à part ; l'assemblage serait alors un développement de la chaîne, à décider.

## Tournage à l'identique du code

Instant T : `main` du builder à `79533cd` (28 novembre 2026, 23 h 11, correctif #259), identique à `origin/main` le 30 novembre 2026 après `git fetch`.

1. **Les ateliers filmés.** Chapitres 1 à 5 et 7 à 9 : copie locale de `app/distribution/web/` à `79533cd`, servie sur la machine de tournage, identique octet pour octet à la publication en ligne le jour du tournage. Chapitre 6 : la même, puis `app/distribution/portable.html` (SHA-256 commençant par `4fe7429b57977453`). Les empreintes sont épinglées dans la fiche.
2. **Le même courriel dans la VM.** La newsletter du film est exportée après la scène 20, importée dans le portable copié dans Windows (empreinte vérifiée), puis copiée par « Copier le courriel ».
3. **Les captures, dans l'ordre des scènes 24 à 31.** Chacune porte dans son bandeau la date, le build de Windows et la version d'Outlook.
4. **Le compte de messagerie** (scènes 30 et 31) est configuré par Alex dans les Outlook de la VM ; aucune connexion ni saisie de mot de passe sans lui. Sans compte, ces deux scènes deviennent *dit*, avec la même voix, et la fiche le note.
5. **Le code ne bouge pas.** Avant le rendu final, `git fetch` du builder : si `main` a avancé dans `app/`, on garde `79533cd` et la fiche le dit, ou on recommence tout sur le nouveau commit. Jamais un mélange.

La VM : `pac-windows`, dans UTM sur le MacBook Pro (réseau, presse-papiers et dossier partagés), en marche le 30 novembre 2026, sans accès à distance (ports 22, 3389, 5985, 5986 et 445 fermés ; `utmctl` refusé depuis SSH). Les gestes dans Windows se font devant l'écran du MacBook.

Les deux films Outlook actuels, sur des captures antérieures au #259, sont remplacés par le chapitre 5.

## Décisions

- **Fonctions de secours** : nommées au chapitre 9, avec la section du guide ; non filmées (import JSON, liens supplémentaires du pied de page, plusieurs fenêtres, « Restaurer l'état précédent », « Enregistrer maintenant dans ce navigateur », « Tout effacer », mises à jour). Hors film : la copie de diagnostic et la page SNUM, réservées à l'assistance et à l'équipe.
- **Liens** : pages réelles de `service-public.gouv.fr` qui correspondent à leur texte ; le texte du bouton et celui du désabonnement sont accordés à leur destination.
- **Retiré** : l'interrupteur « Nouvel Outlook » comme repère, qu'aucune source ne documente.

## Historique

- Version 5 : couverture de toutes les fonctionnalités (chapitres 6 à 9 réorganisés, 22 scènes ajoutées), transitions entre versions et newsletters montrées (scènes 42, 64, 66), rédaction enrichie avant le collage (scène 24), « Télécharger le HTML » (scène 22), liens accordés à leur destination, intitulés exacts, répétition du parcours complet.
- Version 4 : liste exacte des champs du courriel du film, première répétition.
- Version 3 : image déplacée vers le plan, alerte unique préparée, sources de la voix citées.
- Versions 1 et 2 : ordre des chapitres, premier test avant les fonctions avancées, avis de Codex.
