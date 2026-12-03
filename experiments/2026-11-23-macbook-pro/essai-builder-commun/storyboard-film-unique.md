# Storyboard du film unique : créer sa newsletter, de l'ouverture à l'envoi de test

Version 10 du 30 novembre 2026, celle du tournage. Elle reprend la version 9 et ce que le tournage a établi (chapitre 5, scène 34, voix de la scène 82, commit filmé). Un seul film, découpé en chapitres. Elle traite les avis de Codex sur les versions 7 et 8 (skill `second-avis`, 6 sur 10 chacun), sauf le parcours Outlook, qui attend les captures de la VM. Elle reprend aussi le traitement de l'audit ShipGuard indépendant de la version 6 (`visual-tests/_results/logic-report-independant-v6.md`), et déclare ce que la chaîne FrameForge ne sait pas encore faire (section « Durée et fabrication »). Elle s'appuie sur une répétition stricte : chaque scène y est jouée telle qu'elle est écrite, et chaque étape contrôle un résultat à l'écran (section « Répétition »). Constat préalable : [film-unique-cadrage.md](film-unique-cadrage.md).

## Principes

- **Un seul film, chapitré.** Les chapitres 1 à 5 mènent au premier test envoyé, vers 6 minutes. Les chapitres 6 à 8 couvrent chacun une famille de fonctions : gérer et sauvegarder, composer sans exemple, réutiliser. Le chapitre 9 nomme les fonctions de secours et renvoie au guide écrit. Chaque chapitre doit devenir un repère navigable, ce que la chaîne ne sait pas encore faire (« Durée et fabrication »).
- **Couverture.** Toute fonction de l'utilisateur est filmée ou montrée. Seules les fonctions de secours, listées au chapitre 9, sont seulement nommées.
- **Trois newsletters, annoncées.** Chapitres 1 à 6 : « Fermeture de l'accueil », tirée de l'exemple « Information de service ». Chapitres 7 et 8 : « Lettre aux partenaires », composée sans exemple, puis une invitation aux mêmes partenaires. Chaque passage d'une newsletter ou d'une version de l'atelier à l'autre est une scène, avec tous ses gestes.
- **Une idée par scène.** Un geste, son résultat, une phrase de voix de 25 mots au plus. Les intitulés sont ceux que l'écran affiche, mot pour mot.
- **Dans le cadre.** Un message de l'atelier s'affiche en haut de la page. Quand il est loin du geste, la scène l'écrit : « la caméra remonte au message ».
- **L'utilisateur au centre.** La voix dit « vous ». Chaque chapitre s'ouvre par un carton qui dit ce que l'on saura faire.
- **Honnêteté de l'image.** Chaque scène porte une seule de ces natures :
  - *filmé* : geste réel dans l'atelier, résultat visible à l'écran ;
  - *filmé, valeur posée* : le pointeur va sur une liste native ou un sélecteur de fichier, le script pose la valeur, le résultat est visible ;
  - *filmé, accéléré* : le script remplit plusieurs champs d'un coup, la voix le dit, le résultat est visible ;
  - *filmé, ouvert par le script* : le script ouvre un fichier ou une page à la place du double-clic ou de la saisie d'adresse ;
  - *montré* : le pointeur désigne une commande visible sans l'exécuter, la voix dit son effet, source citée ;
  - *capture fixe* : image faite dans la VM Windows, présentée comme telle par un bandeau qui porte sa date et ses versions ;
  - *dit* : carton et voix, rien à l'image ne le prouve, source citée.

## Les valeurs du film

Toutes les valeurs saisies sont fixées ici ; la répétition les a jouées et a contrôlé l'adresse de chaque lien dans l'aperçu. Le service du film est fictif : il n'a ni page d'abonnement, ni politique de données. Ses liens mènent donc à des pages publiques réelles de Service public, qui correspondent à leur texte (réponse HTTP 200 et titre de page vérifiés le 30 novembre 2026). Ce sont des exemples, et le film le dit : la voix et le sous-titre de la scène 14 l'annoncent au premier lien, celles des scènes 20 et 68 rappellent qu'une vraie newsletter pointe vers les pages de son propre service, et que son lien de désabonnement se teste (décision d'Alex du 30 novembre 2026). Aucune de ces pages ne désabonne d'une liste : le film ne le prétend pas.

- `https://www.service-public.gouv.fr/` (« Accueil ») ;
- `https://www.service-public.gouv.fr/P10001` (« Données personnelles et sécurité ») ;
- `https://www.service-public.gouv.fr/actualites/lettresp/abonnement` (« Abonnement à la lettre ») ;
- `https://www.service-public.gouv.fr/particuliers/actualites` (« Actualité de vos droits et démarches »).

Aucun intitulé ne nomme le site : l'atelier signale un intitulé qui annonce « service-public.fr » quand le lien mène à `www.service-public.gouv.fr` (constat de la répétition de la version 7).

### Newsletter « Fermeture de l'accueil », chapitres 2 à 6

Avec les quatorze champs ci-dessous remplacés et le lien de désabonnement laissé intact, « Vérifier avant de copier » signale exactement un point ; après correction des deux champs du désabonnement, la copie se fait sans fenêtre.

1. « Nom de la newsletter (obligatoire) » : « Fermeture de l'accueil ».
2. « Objet du courriel » : « Fermeture exceptionnelle de l'accueil le vendredi 11 décembre ».
3. Bloc 1, « En-tête Marianne », « Nom du service » : « Service de démonstration (fictif) ».
4. Bloc 2, « Titre principal » : « Fermeture exceptionnelle de l'accueil le vendredi 11 décembre ».
5. à 7. Bloc 3, « Chapô signé » : « Chapô » : « En raison de travaux, l'accueil du public sera fermé toute la journée du vendredi 11 décembre. Vos démarches en ligne restent disponibles. » ; « Prénom et nom du signataire » : « Camille Martin (personne fictive) » ; « Fonction du signataire » : « Responsable de l'accueil, Service de démonstration (fictif) ».
8. Bloc 4, « Paragraphe · blanc » : « Pendant cette fermeture, vous pouvez faire vos démarches en ligne. », puis « L'accueil rouvrira le lundi 14 décembre aux horaires habituels. ».
9. et 10. Bloc 5, « Bouton primaire » : adresse de l'accueil de Service public ; texte « Faire vos démarches en ligne ».
11. à 14. Bloc 6, « Pied de page Marianne » : « Mention d'abonnement » : « Vous recevez ce message car vous êtes abonné à la liste d'information des usagers du Service de démonstration (fictif). » ; politique de données vers `P10001`, texte « Lire notre politique de données personnelles » ; « Nom du service » : « Service de démonstration (fictif) ».

Corrigés à la scène 20 : bloc 7, « Lien de désabonnement », adresse de la page d'abonnement de Service public, qui tient lieu de page de désabonnement du service fictif (au lieu de `https://lettre.exemple.invalid/desabonnement`) et texte « gérez votre abonnement. ». Restent inchangées, et la vérification ne les signale pas : les alternatives « République française » des logos et la phrase « Si vous ne souhaitez plus recevoir ces messages, ».

### Newsletter « Lettre aux partenaires », chapitres 7 et 8

Blocs numérotés dans l'ordre de la scène 70 ; « P » vaut « Service des partenariats (fictif) ».

1. « Nom de la newsletter (obligatoire) » : « Lettre aux partenaires » ; « Objet du courriel » : « Lettre aux partenaires, décembre ».
2. Bloc 1, « En-tête Marianne », « Nom du service » : P.
3. Bloc 2, « Titre principal » : « Lettre aux partenaires, décembre ».
4. Bloc 3, « Section et accroche · lavande » : « Les nouvelles du mois » ; « Trois liens utiles pour vos publics avant la fin de l'année. ».
5. Bloc 4, « Article avec vignette et lien » : vignette `vignette.png` (image de 665 octets faite pour le film) ; alternative « Les partenaires réunis en salle de réunion » ; surtitre « Actualité » ; adresse de la page des actualités ; titre « L'actualité de vos droits et démarches » ; auteur P ; « . Décembre . 2 min » ; lien source vers la même page, intitulé « Lire l'actualité de vos droits et démarches ».
6. Bloc 5, « Article sans image » : « Abonnement » ; adresse de la page d'abonnement ; « S'abonner à la lettre d'information » ; P ; « . Décembre . 1 min ».
7. Bloc 6, « Bouton primaire » : adresse de l'accueil ; « Faire vos démarches en ligne ». Retiré à la scène 72.
8. Bloc 7, « Article sans image » : « Données personnelles » ; `P10001` ; « Données personnelles et sécurité » ; P ; « . Décembre . 3 min ».
9. Bloc 8, « Mise en avant · lavande » : « À noter » ; « Prochaine rencontre des partenaires le jeudi 14 janvier (date fictive). ».
10. Bloc 9, « Pied de page Marianne » : « Vous recevez ce message car vous êtes inscrit à la liste des partenaires du Service des partenariats (fictif). » ; politique vers `P10001`, « Lire notre politique de données personnelles » ; « Nom du service » : P.
11. Bloc 10, « Gestion des abonnements » : « Pour choisir les lettres que vous recevez, » ; adresse de la page d'abonnement ; « gérez votre abonnement. » ; « Lien supplémentaire 1 » vers la page des actualités, « Lire l'actualité de vos droits et démarches ».

Poids mesuré par la répétition : 96 673 octets à la scène 71, au-dessus du repère de l'atelier (92 160 octets, `files.js`, ligne 38) ; 91 274 octets après le retrait du bouton (scène 72). La marge est de 886 octets : toute valeur changée impose de rejouer la répétition.

Les fichiers téléchargés portent le nom de la newsletter et la date du jour du tournage.

## Chapitre 1 : ouvrir l'atelier

Carton : « Ce que fait l'atelier, et où le trouver ».

1. *Filmé.* Accueil de l'atelier en ligne. Voix : « L'atelier prépare des newsletters aux couleurs de l'État. Il ne les envoie pas : vous les collez dans votre messagerie. »
2. *Filmé.* Le pointeur désigne « Version web · disponible hors connexion ». Voix : « Il s'ouvre dans le navigateur, depuis son adresse, sans compte. Une fois chargé, il fonctionne même hors connexion. »
3. *Montré.* La caméra descend jusqu'à l'étape « Installer l'atelier (facultatif) » de l'accueil, puis remonte. Voix : « Installé, l'atelier s'ouvre dans sa propre fenêtre. Le bouton Installer l'atelier n'apparaît que si le navigateur le permet. C'est facultatif. » Source : texte de l'étape (`shell.html`, ligne 16).

## Chapitre 2 : partir d'un exemple

Carton : « Créer sa newsletter à partir d'un exemple ».

4. *Filmé.* Le pointeur désigne « Exemples », puis la caméra descend jusqu'à « Point de départ ». Voix : « Deux façons de commencer : un exemple déjà rempli, ou, plus bas, un plan à composer vous-même. »
5. *Filmé.* Retour aux quatre cartes de « Exemples ». Voix : « Commençons par un exemple, le plus simple. Le plan viendra au chapitre 7. »
6. *Filmé.* « Prévisualiser » sur « Information de service » ; la fenêtre « Exemple : Information de service » s'ouvre, en aperçu en lecture seule ; « Fermer ». Voix : « Prévisualiser le montre, en lecture seule, sans rien créer. »
7. *Filmé.* « Créer à partir de cet exemple » ; l'éditeur s'ouvre avec 7 blocs. Voix : « Créer à partir de cet exemple en fait votre newsletter. L'exemple, lui, ne change jamais. »
8. *Filmé.* Le pointeur désigne « Composants du courriel », puis l'aperçu. Voix : « À gauche, les blocs du courriel, dans l'ordre. À droite, l'aperçu, pour relire au fur et à mesure. »

## Chapitre 3 : remplacer les contenus

Carton : « Mettre ses propres textes et liens ».

9. *Filmé.* « Nom de la newsletter (obligatoire) » : « Fermeture de l'accueil » ; « Objet du courriel ». Voix : « Le nom sert à retrouver la newsletter. L'objet est un aide-mémoire : vous le recopierez dans votre messagerie. »
10. *Filmé.* Clic sur « 1. En-tête Marianne » ; ses champs s'ouvrent sous la liste. Voix : « Cliquez sur un bloc : ses champs s'ouvrent juste en dessous. »
11. *Filmé.* « Nom du service » : « Votre service » est remplacé ; après une pause, l'aperçu change. Voix : « Remplacez Votre service par le nom de votre service. L'aperçu se met à jour dès que vous marquez une pause. »
12. *Filmé.* « Voir ce bloc dans l'aperçu », puis « Revenir au champ « Nom du service » ». Voix : « Voir ce bloc dans l'aperçu vous y emmène. Revenir au champ vous ramène là où vous étiez. »
13. *Filmé.* « 2. Titre principal », saisie de la nouvelle date. Voix : « Même geste pour le titre : cliquez sur le bloc, remplacez le texte. »
14. *Filmé.* « 5. Bouton primaire » : adresse, puis « Faire vos démarches en ligne ». Voix : « Pour l'exemple, nos liens mènent à Service public. Vérifiez chaque adresse dans son champ : les liens de l'aperçu ne s'ouvrent pas. »
15. *Filmé, accéléré.* Le script remplit le chapô, le signataire et le paragraphe ; la caméra parcourt l'aperçu. Voix : « Remplacez de même les textes de l'exemple. Ici, nous accélérons. »

16. *Filmé.* Clic sur « 6. Pied de page Marianne » ; saisie de la mention d'abonnement, de l'adresse et du texte du lien de la politique de données, puis du nom du service ; défilement de l'aperçu jusqu'au lien de désabonnement. Voix : « Le pied dit pourquoi on reçoit le message et où lire votre politique de données. Remplacez-le, puis relisez tout le courriel. »

## Chapitre 4 : vérifier et copier

Carton : « Laisser l'atelier relire avec vous ».

17. *Filmé.* « Copier le courriel » ; « Vérifier avant de copier » signale « Bloc 7 « Lien de désabonnement » : lien de démonstration vers lettre.exemple.invalid. ». Voix : « Avant de copier, l'atelier vérifie. Ici, il reste un lien de démonstration. »
18. *Montré.* Le pointeur désigne « Annuler », puis « Copier quand même ». Voix : « Annuler ne copie rien. Copier quand même copie malgré tout : à éviter pour un vrai envoi. » Source : prise en main, section 5.
19. *Filmé.* « Aller au bloc 7 » : le curseur est dans « Adresse HTTPS ou mailto de désabonnement (obligatoire) ». Voix : « Aller au bloc vous mène droit au champ à corriger. »
20. *Filmé.* Saisie de l'adresse, puis de « gérez votre abonnement. ». Voix : « Dans une vraie newsletter, mettez l'adresse qui permet de se désabonner de votre liste, et accordez le texte du lien. »
21. *Filmé.* « Copier le courriel » ; aucune fenêtre ; la caméra remonte au message « Courriel copié en HTML et texte. Avant d'envoyer, faites-vous un envoi de test et vérifiez les liens et les images. ». Voix : « Plus rien n'est signalé : la copie se fait sans rouvrir la fenêtre. »
22. *Filmé.* « Télécharger le HTML » ; un fichier `.html` au nom de la newsletter est téléchargé. Voix : « Télécharger le HTML garde le courriel en fichier. Pour Outlook, passez toujours par Copier le courriel : le fichier décale les articles. » Source : guide d'utilisation, « Récupérer le courriel », ligne 115 (chemin pris en charge pour Outlook : « Copier le courriel » puis Ctrl+V ; le fichier utilisé comme papier à lettres décale les articles sans image et étire le logo) ; qualification Outlook du builder (`copy-and-reception.md`, lignes 87 et 108 à 114).
23. *Dit.* Carton : « Entre la copie et le collage, ne copiez rien d'autre ». Voix : « Jusqu'au collage, ne copiez rien d'autre : saisissez destinataire et objet au clavier. » Source : qualification Outlook du builder.

## Chapitre 5 : coller dans Outlook, puis s'envoyer un test

Carton : « Votre courriel dans Outlook, classique ou nouveau ». Deux repères navigables : « Outlook classique », « Nouvel Outlook ».

Sources de la voix :

- format du message : prise en main, section 5, étape 1, « pas en texte brut ». Le guide dit « rédaction enrichie », terme de Gmail et de Mélissa ; dans Outlook, le format s'appelle « HTML », et « Texte enrichi » y désigne un autre format. La voix dit donc « HTML » ;
- collage sans réglage et repli en Arial dans l'Outlook classique : qualification du builder du 28 novembre 2026 (`.claude/skills/newsletter-contribution/references/copy-and-reception.md`, lignes 94 à 106) ;
- réglage et recours sans réglage du nouvel Outlook : README, « Bon à savoir », et même qualification ;
- texte brut : prise en main, « Quand ça coince ».

Captures faites le 30 novembre 2026 dans la VM `pac-windows`, sur le Mac Studio : Windows 11 25H2, build 26200.9974 ; Outlook classique 16.0.20625.20142 ; nouvel Outlook 1.2026.1103.200, plus récent que la version qualifiée par le builder (1.2026.1026.100). La newsletter du film, exportée seule, a été importée dans l'atelier portable du même commit, puis copiée par « Copier le courriel » dans Edge. Deux messages de test envoyés vers l'adresse du compte lui-même, un par Outlook, reçus en une minute ; les liens du message reçu mènent aux trois pages prévues. Les zones grisées masquent les données du compte ; les cadres bleu et rose de certaines captures viennent du lecteur d'écran NVDA, actif sur le poste. Détails dans [film-unique-fabrication.md](film-unique-fabrication.md).

24. *Capture fixe.* Nouveau message de l'Outlook classique, onglet « Format du texte » : « HTML » sélectionné, titre « Sans titre - Message (HTML) ». Voix : « Ouvrez un nouveau message au format HTML, ni en texte brut, ni en texte enrichi. »
25. *Capture fixe.* Le courriel collé par Ctrl+V dans l'Outlook classique, vu depuis le haut. Voix : « Dans l'Outlook classique, cliquez dans le corps et faites Ctrl+V. Aucun réglage n'est nécessaire. »
26. *Capture fixe.* Même capture, agrandie sur le texte ; le bandeau précise que Marianne est installée sur le poste de test. Voix : « Si la police Marianne n'est pas installée sur le poste, le texte s'affiche en Arial : c'est normal. »
27. *Capture fixe.* Nouvel Outlook : nouveau message (Ctrl+N), clic dans le corps, puis menu du bouton « Coller » : « Définir le collage par défaut ». Voix : « Dans le nouvel Outlook, réglez une fois le collage : bouton Coller, puis Définir le collage par défaut. »
28. *Capture fixe.* Paramètres, Courrier, Composer : la ligne « Coller à partir d'autres applications » sur « Conserver la mise en forme source ». Le réglage était déjà fait sur le poste de test : la capture le montre, rien n'a été modifié. Voix : « Pour les autres applications, choisissez Conserver la mise en forme source, puis enregistrez. »
29. *Capture fixe.* Nouvel Outlook, courriel collé par Ctrl+V, avec le réglage. Voix : « Désormais, Ctrl+V colle le courriel avec la mise en forme de l'atelier. »
30. *Capture fixe.* Le même menu « Coller », sur « Conserver le formatage de la source » ; le message « Coller malgré tout » qui suit n'est pas capturé, et le bandeau le dit. Voix : « Sans ce réglage, passez par le bouton Coller, Conserver le formatage de la source, puis Coller malgré tout. » Si la VM ne fournit pas cette capture, la scène devient *dit*, avec la même voix, et la fiche le note.
31. *Capture fixe.* Côte à côte, l'Outlook classique et le nouvel Outlook juste avant l'envoi : objet saisi, destinataire : l'adresse du compte de test, masquée. Voix : « Recopiez l'objet, mettez votre propre adresse en destinataire, et envoyez. »
32. *Capture fixe.* Côte à côte, les deux messages reçus et ouverts, un par Outlook ; le bandeau donne les heures d'envoi et de réception, et les liens relevés dans le message reçu. Voix : « Ouvrez le message reçu : vérifiez la mise en page, les images, et ouvrez chaque lien. C'est lui qui fait foi. »
33. *Dit.* Carton de dépannage, page locale filmée. Voix : « Couleurs ou images perdues ? Souvent, le message était en texte brut. Passez-le au format HTML, copiez de nouveau, puis recollez. »

## Chapitre 6 : gérer et sauvegarder ses newsletters

Carton : « Retrouver, organiser et sauvegarder ses newsletters ».

34. *Filmé.* Retour dans l'atelier en ligne, après Outlook : il s'ouvre sur « Mes newsletters », et le pointeur désigne la carte « Fermeture de l'accueil ». Voix : « Mes newsletters rassemble votre travail. Il est enregistré tout seul, mais seulement dans ce navigateur, sur ce poste. »
35. *Filmé.* « Reprendre « Fermeture de l'accueil » » ; l'éditeur s'ouvre. Voix : « Reprendre rouvre la newsletter en cours. Cliquer sur le titre d'une carte ouvre celle-ci. »
36. *Montré.* Dans l'éditeur, le pointeur désigne « Dupliquer la newsletter », puis « Supprimer la newsletter ». Voix : « Ces deux boutons de l'éditeur font la même chose que ceux des cartes, que nous allons voir. » Source : décision q2.
37. *Filmé.* « Retour à Mes newsletters », puis « Dupliquer » sur la carte ; la caméra remonte au message de l'atelier, puis redescend sur la seconde carte « Fermeture de l'accueil · copie ». Voix : « Dupliquer en fait une copie, pour l'édition suivante. Son objet daté est remplacé par son nom : remettez-le à jour avant l'envoi. »
38. *Filmé.* « Renommer » sur la copie, « Fermeture de l'accueil, édition suivante », « Enregistrer le nom ». Voix : « Renommer change son nom dans la liste. »
39. *Filmé.* « Exporter » sur la carte « Fermeture de l'accueil » ; un fichier `Fermeture-de-l'accueil-….courriel.json` est téléchargé. Voix : « Exporter enregistre cette newsletter seule dans un fichier, pour la transmettre. Exporter la newsletter ouverte, plus bas, fait de même. »
40. *Filmé.* « Sauvegarde et import » ; le pointeur désigne « Exporter la newsletter ouverte », puis clic sur « Exporter Mes newsletters » ; un fichier `bibliotheque-courriels-….json` est téléchargé, avec les deux newsletters. Voix : « Exporter Mes newsletters sauvegarde tout, avant de changer de poste ou de navigateur. Sans export depuis sept jours, des changements en attente déclenchent un rappel. » Source du rappel, non filmé : `state.js`, lignes 18 et 24 à 26 (changements en attente, et sept jours depuis le dernier export, ou depuis le premier changement s'il n'y en a jamais eu).
41. *Filmé.* « Supprimer » sur la carte « Fermeture de l'accueil, édition suivante », puis « Supprimer cette newsletter » ; la caméra remonte au message « Newsletter supprimée ; les autres sont conservées. ». Voix : « Supprimer demande confirmation. Les fichiers déjà exportés, eux, la gardent : la sauvegarde la contient encore. »
42. *Montré.* Le pointeur désigne « Télécharger l'atelier portable ». Voix : « L'atelier existe aussi en fichier : l'atelier portable. Téléchargez-le ici et rangez-le dans vos documents. » Source : README, « Deux façons de l'ouvrir ».
43. *Filmé, ouvert par le script.* L'atelier portable s'ouvre sur son accueil guidé, sans newsletter, avec ses quatre exemples. Voix : « Ouvert par un double-clic, il fonctionne sans réseau, mais ses newsletters sont séparées de la version en ligne. »
44. *Filmé, valeur posée.* Dans le portable, « Sauvegarde et import », « Ajouter une newsletter ou une sauvegarde depuis un fichier » : le fichier `.courriel.json` de la scène 39 ; la caméra remonte au message « Import ajouté à Mes newsletters, avec ses images. Les newsletters existantes sont conservées. » ; l'éditeur montre « Fermeture de l'accueil ». Voix : « Ajouter depuis un fichier fait passer une newsletter, ou une sauvegarde complète, d'une version à l'autre, sans rien remplacer. »
45. *Filmé, valeur posée.* Toujours dans le portable, « Restaurer une sauvegarde » : la sauvegarde de la scène 40 ; la fenêtre « Remplacer toutes vos newsletters ? » dit « contient 2 newsletters » et « Il remplacera le contenu actuel de ce navigateur : 1 newsletter », avec « Exporter d'abord vos newsletters », « Annuler », « Remplacer mes newsletters ». Voix : « Restaurer, au contraire, remplace tout : newsletters, modèles et identités. L'atelier demande confirmation et propose d'exporter d'abord. »
46. *Filmé.* « Remplacer mes newsletters » ; la caméra remonte au message « Sauvegarde « … » restaurée : 2 newsletters, 0 modèle, 0 identité. Les newsletters précédentes restent récupérables par « Restaurer l'état précédent ». », puis redescend sur les deux cartes, dont « Fermeture de l'accueil, édition suivante ». Voix : « Deux newsletters, pas trois : tout a été remplacé. Restaurer l'état précédent récupère ce qui était là avant. »
47. *Filmé, ouvert par le script.* Retour à l'atelier en ligne, sur « Mes newsletters ». Voix : « Revenons à la version en ligne pour la suite. »

## Chapitre 7 : composer sa newsletter sans exemple

Carton : « Partir d'un plan et choisir ses blocs ».

Fait du code (`library-actions.js`, lignes 13 à 15) et conflit de sources : l'accueil guidé (`shell.html`, ligne 16) et le README (ligne 16) parlent d'un « plan vide », mais les trois plans posent 7 ou 8 blocs du catalogue avec ses valeurs de démonstration. La voix de la scène 48 lève l'ambiguïté.

48. *Filmé, valeur posée.* « Point de départ » sur « Lettre d'information », puis « Créer une newsletter » ; 8 blocs. Voix : « Trois plans existent : information de service, lettre d'information, invitation. Le plan n'est pas vide : il pose les blocs habituels, à remplir. »
49. *Filmé.* « Copier le courriel » : la fenêtre signale onze points, les valeurs de démonstration ; « Annuler ». Voix : « Ses textes sont provisoires : la vérification les signale tant qu'ils restent. »
50. *Filmé.* « Retirer le bloc » sur « 3. Section et accroche · lavande » ; 7 blocs. Voix : « Retirez ce qui ne vous sert pas. »
51. *Filmé.* « Annuler le retrait du bloc « Section et accroche · lavande » » ; 8 blocs. Voix : « Un retrait par erreur se rattrape aussitôt. »
52. *Filmé.* Clic sur « 4. Article sans image », ouverture de « Ajouter un composant ». Voix : « Le catalogue propose cinquante-deux composants : titres, textes, images, boutons, encadrés, chiffres clés, cartes, contacts. »
53. *Filmé, valeur posée.* « bouton » dans « Rechercher dans le catalogue » : « 4 composants sur 52 » ; « Bouton primaire » posé dans « Composant et variante » ; son aperçu s'affiche sous la liste. Voix : « Tapez un mot : la liste se réduit. Choisissez le composant et regardez son aperçu. »
54. *Filmé.* « Ajouter après le bloc sélectionné » ; « 5. Bouton primaire » apparaît. Voix : « Il se place juste après le bloc que vous aviez choisi. »
55. *Filmé.* « Monter », puis « Descendre ». Voix : « Monter et Descendre le déplacent d'un rang. »
56. *Filmé, valeur posée.* « Déplacer à la position » sur « 2 - … », puis « Déplacer à cette position ». Voix : « Pour aller plus loin d'un coup, choisissez sa position, puis Déplacer à cette position. »
57. *Filmé.* « Annuler le déplacement du bloc « Bouton primaire » » ; le bouton revient en position 5. Voix : « Un déplacement se rattrape aussi. »
58. *Filmé.* Glisser l'article du rang 6 par sa poignée « ⠿ » jusqu'au rang 2. Voix : « À la souris, vous pouvez aussi glisser un bloc par sa poignée. »
59. *Filmé.* « Annuler le déplacement du bloc « Article sans image » » ; l'ordre d'avant le glisser revient, bouton compris. Voix : « Un glisser se rattrape de la même façon. Gardons cet ordre. »
60. *Filmé.* La caméra descend dans la page ; « Revenir au bloc sélectionné » ; la liste revient sur le bloc. Voix : « Dans un long courriel, Revenir au bloc sélectionné vous ramène à lui dans la liste. »
61. *Filmé.* « Dupliquer le bloc » sur « 4. Article sans image » ; trois articles. Voix : « Dupliquer le bloc en fait une copie, par exemple pour un article de plus. »
62. *Filmé, valeur posée.* Clic sur « 4. Article sans image », car la duplication a sélectionné la copie ; « Source - Vignette de l'article » sur « Depuis mon ordinateur », puis le fichier `vignette.png` ; le bloc devient « Article avec vignette et lien », une image de plus est dans l'aperçu. Voix : « Pour une image, choisissez Depuis mon ordinateur, puis votre fichier. »
63. *Filmé.* « Alternative textuelle de la vignette » : « Les partenaires réunis en salle de réunion ». Voix : « Décrivez-la en quelques mots, pour qui ne la voit pas. »
64. *Montré.* Le pointeur désigne « Retirer l'image », puis la liste « Source - Vignette de l'article », qui propose aussi « Depuis une adresse en ligne » ; la liste native n'est pas dépliée à l'image. Voix : « Retirer l'image l'enlève. Une image peut aussi venir d'une adresse en ligne : le guide en donne les conditions. » Source : `remote-images.js`, ligne 9 ; guide d'utilisation, « Images et identité du service ».
65. *Filmé.* « Lien source facultatif du bloc » et « Intitulé du lien source » : « Lire l'actualité de vos droits et démarches » apparaît dans l'aperçu. Voix : « Un lien source facultatif ajoute, sous le bloc, un lien vers le texte complet. »
66. *Filmé.* « www.exemple » dans ce champ ; la caméra remonte au message « Lien en cours de saisie : l'aperçu montre la dernière version valide… », puis redescend ; clic sur « Annuler les champs invalides ». Voix : « Une adresse incomplète bloque la copie. Annuler les champs invalides revient à la dernière version valide. »
67. *Filmé, valeur posée.* Clic sur le dernier bloc, « abonnements » dans « Rechercher dans le catalogue » : « 2 composants sur 52 » ; « Gestion des abonnements » posé, « Ajouter après le bloc sélectionné » ; saisie de sa phrase, de l'adresse de la page d'abonnement et de « gérez votre abonnement. », qui apparaît dans l'aperçu. Voix : « Pour des partenaires, proposez de gérer l'abonnement : ajoutez le pied Gestion des abonnements, avec l'adresse de gestion de votre liste. »
68. *Filmé.* « Retirer le bloc » sur « Lien de désabonnement ». Voix : « Dans votre vraie newsletter, testez d'abord ce lien de désabonnement. Ici, retirez l'ancien bloc, qui ferait double emploi. »
69. *Filmé.* « Ajouter un lien » sur « Gestion des abonnements » ; « Lien supplémentaire 1 » : adresse et intitulé saisis ; le pointeur désigne « Retirer le lien 1 ». Voix : « Ajouter un lien en ajoute jusqu'à deux, par exemple vers vos actualités. Retirer le lien l'enlève. »
70. *Filmé, accéléré.* Le script remplit les autres textes et liens de la lettre, d'après « Les valeurs du film » ; la caméra parcourt l'aperçu. Voix : « Remplissez chaque bloc avec vos textes et vos liens. Ici, nous accélérons. »
71. *Filmé.* « Copier le courriel » : la fenêtre signale un seul point, qui commence par « Courriel lourd : Gmail risque de n'en afficher qu'une partie. Raccourcissez les textes ou retirez des blocs. » et nomme le champ texte le plus long ; « Annuler » ; le pointeur désigne « Comprendre le poids du courriel et les repères ». Voix : « Image et blocs pèsent : au-delà d'un repère, Gmail peut couper le courriel. L'atelier le signale et dit quoi alléger. »
72. *Filmé.* « Retirer le bloc » sur « 6. Bouton primaire » ; l'avertissement de poids disparaît. Voix : « Retirez un bloc dont la lettre peut se passer : ici, le bouton. »
73. *Filmé.* La caméra parcourt l'aperçu de la lettre allégée ; « Copier le courriel » ; aucune fenêtre ; la caméra remonte au message « Courriel copié en HTML et texte… ». Voix : « Relisez la lettre allégée, puis copiez : plus rien n'est signalé. Collez et testez comme au chapitre 5. »

## Chapitre 8 : gagner du temps le mois suivant

Carton : « Modèles et identité de service ».

74. *Filmé.* Sur la lettre remplie, « Mes modèles », « Nom du modèle à enregistrer » : « Lettre mensuelle », « Enregistrer cette newsletter comme modèle » ; il apparaît dans « Modèles enregistrés ». Voix : « Une newsletter qui revient chaque mois devient un modèle. »
75. *Filmé, valeur posée.* « Modèles enregistrés » sur « Lettre mensuelle », « Créer depuis ce modèle » ; « Lettre mensuelle · newsletter » s'ouvre, avec les mêmes blocs et textes. Voix : « Le mois suivant, créez depuis ce modèle : une nouvelle newsletter, avec les mêmes blocs, à mettre à jour. »
76. *Montré.* Le pointeur désigne « Retirer le modèle ». Voix : « Retirer le modèle le supprime, sans toucher aux newsletters déjà créées avec lui. » Source : guide d'utilisation, « Modèles et sauvegarde ».
77. *Filmé.* « Identités de service », « Nom de l'identité à enregistrer » : « Partenariats », « Enregistrer l'identité » ; elle apparaît dans « Identités enregistrées ». Voix : « L'identité de service enregistre l'en-tête et les pieds de page de cette newsletter. »
78. *Filmé, valeur posée.* « Retour à Mes newsletters », « Point de départ » sur « Invitation », « Créer une newsletter » ; 7 blocs. Voix : « Vous invitez les mêmes partenaires à un événement : partez du plan Invitation. »
79. *Filmé, valeur posée.* « Identités enregistrées » sur « Partenariats », « Appliquer » ; la caméra remonte au message « Identité « Partenariats » appliquée : en-têtes et pieds de page remplacés, corps du courriel conservé. » ; l'en-tête affiche « Service des partenariats (fictif) », le dernier bloc est « Gestion des abonnements », avec son lien supplémentaire. Voix : « L'invitation prend l'en-tête et les pieds de la lettre. Si vous les aviez modifiés, l'atelier montrerait d'abord ce qui serait perdu. » Source de la seconde phrase : `library-actions.js`, lignes 90 à 93 (la fenêtre s'ouvre si un en-tête ou un pied diffère de sa valeur du catalogue) et 37 à 45 (fenêtre observée par la répétition de la version 6).
80. *Montré.* Le pointeur désigne « Retirer l'identité ». Voix : « Retirer l'identité la supprime, sans toucher aux newsletters où vous l'avez appliquée. » Source : guide d'utilisation, « Modèles et sauvegarde ».
81. *Filmé, valeur posée.* « Newsletter ouverte » sur « Lettre mensuelle · newsletter », puis « Ouvrir cette newsletter » ; elle s'ouvre. Voix : « Pour changer de newsletter, choisissez-la dans Newsletter ouverte, puis Ouvrir cette newsletter. »

## Chapitre 9 : pour aller plus loin

Carton : « Le guide d'utilisation couvre le reste ».

82. *Dit.* Carton qui liste, avec la section du guide d'utilisation :
    - « Importer du JSON » (« Importer du JSON générique ») ;
    - plusieurs fenêtres et « Reprendre la main » (« Plusieurs fenêtres ») ;
    - « Restaurer l'état précédent », « Enregistrer maintenant dans ce navigateur » (« Erreurs et récupération ») ;
    - « Tout effacer », sous « Repartir de zéro » (« Gérer Mes newsletters ») ;
    - mises à jour (« Variante web et mises à jour »).

    Voix : « Pour importer un fichier JSON, travailler dans plusieurs fenêtres ou récupérer après une erreur, le guide d'utilisation vous accompagne. »
83. *Filmé.* « Retour à Mes newsletters » : l'accueil de l'atelier, avec les quatre newsletters du film. Voix : « Vous savez maintenant créer, vérifier, coller et sauvegarder vos newsletters. À vous de jouer. »

## Répétition stricte du 30 novembre 2026

Principe, tiré des audits indépendants : la répétition joue chaque scène telle qu'elle est écrite, avec les seuls gestes nommés. Chaque étape contrôle un résultat visible ; un message ou une commande n'est établi que s'il est entièrement dans la fenêtre de 1 920 × 1 080, en hauteur comme en largeur. Pour l'amener à l'écran, la répétition fait défiler la page comme le fera la capture, qui suit les mouvements de caméra écrits ; la scène 60, où l'atelier doit ramener lui-même le bloc, est contrôlée sans ce défilement. Chaque lien saisi est contrôlé par son adresse dans l'aperçu, pas seulement par son texte. Elle est numérotée comme les scènes.

Exécution : Playwright (Chromium, `fr-FR`, 1920 × 1080), version web `app/distribution/web/` du builder à `cef7d83` servie en local, puis `app/distribution/portable.html`, ouvert par son chemin absolu, pour les scènes 43 à 46. Script `repetition/stricte-v9.cjs` (SHA-256 commençant par `e934ea223527340b`), sortie `repetition/stricte-v9.json` (`491b66feacd3b7b7`) et journal complet `repetition/journal-v9.log` (`99974451a088774c`), dans le scratchpad de la session, hors dépôt. Le script sort avec le code 1 si un contrôle échoue, et collecte les erreurs JavaScript des deux pages.

Bilan : 73 contrôles réussis sur 73, code de sortie 0, aucune erreur JavaScript. Les 73 contrôles se répartissent ainsi : 71 scènes (1 à 22, 34 à 81 et 83), l'export de la newsletter du film pour la VM, fait hors film à la fin de la répétition, et le relevé des erreurs JavaScript. Essai négatif : `negatif-v9.cjs` (`caa9aac7df08fa4a`) ne diffère du script que par le retrait de la saisie de l'adresse à la scène 20 et un délai d'attente de 3 secondes (diff dans `negatif-v9.diff`) ; la scène 20 échoue sur l'adresse de démonstration, les étapes suivantes en cascade, et le script sort avec le code 1 (journal `journal-negatif-v9.log`, `25729a269e937f19`).

Relevés de la répétition, repris dans les scènes :

- Scène 3 : l'étape « Installer l'atelier (facultatif) » est affichée au premier passage.
- Scène 4 : « Exemples » à 540 px du haut, « Point de départ » à 1 112 px.
- Scène 6 : la fenêtre s'intitule « Exemple : Information de service ».
- Scène 8 : horizontalement, la liste finit à 821 px et l'aperçu commence à 895 px.
- Scène 12 : le bouton affiche « Revenir au champ « Nom du service » » et rend le curseur au champ.
- Scène 16 : le lien « Lire notre politique de données personnelles » mène à `P10001`.
- Scène 37 : message exact « Copie indépendante ajoutée et enregistrée dans Mes newsletters. L'objet d'origine contenait une date (« Fermeture exceptionnelle de l'accueil le vendredi 11 décembre ») : il est remplacé par le nom de la newsletter. Mettez-le à jour avant l'envoi. ».
- Scène 39 : le fichier `.courriel.json` ne contient que « Fermeture de l'accueil ».
- Scène 40 : la sauvegarde contient « Fermeture de l'accueil » et « Fermeture de l'accueil, édition suivante ».
- Scène 44 : l'import ouvre l'éditeur sur « Fermeture de l'accueil ».
- Scène 45 : la fenêtre dit « Le fichier « … » contient 2 newsletters, 0 modèle, 0 identité. Il remplacera le contenu actuel de ce navigateur : 1 newsletter, 0 modèle, 0 identité. Vos newsletters actuelles resteront récupérables par « Restaurer l'état précédent ». ».
- Scène 46 : deux cartes après la restauration, et non trois : le contenu a été remplacé.
- Scène 49 : onze points signalés pour le plan non rempli, tous des valeurs ou liens de démonstration.
- Scènes 58 et 59 : l'article passe du rang 6 au rang 2, puis l'ordre revient à l'identique, bouton compris.
- Scène 60 : après « Revenir au bloc sélectionné », le bloc est dans la fenêtre sans que le script défile.
- Scène 62 : l'aperçu passe de 4 à 5 images.
- Scènes 71 à 73 : un seul point, l'alerte de poids ; 96 673 puis 91 274 octets ; copie sans fenêtre.
- Scène 79 : aucune fenêtre de confirmation sur un plan neuf ; derniers blocs « Pied de page Marianne », « Gestion des abonnements ».
- Scène 67 : le lien « gérez votre abonnement. » du nouveau pied mène à la page d'abonnement avant le retrait de l'ancien lien (68).
- Scène 83 : exactement quatre cartes, « Fermeture de l'accueil », « Lettre aux partenaires », « Lettre mensuelle · newsletter », « Invitation ».

Non jouées, par nature : 23, 33 et 82 (*dit*), 24 à 32 (captures de la VM).

Échecs pendant la mise au point de la version 7, corrigés dans le storyboard et non dans le script :

- les intitulés « Aller sur Service-Public.fr » et « S'abonner à la lettre de Service-Public.fr » étaient signalés par la vérification : ils annoncent un autre domaine que celui du lien ;
- la lettre avec trois articles, une image et le bouton dépassait le repère de poids : les scènes 71 à 73 montrent désormais ce cas réel ;
- après l'import dans le portable, l'éditeur s'ouvre, et non la liste : la scène 44 le dit.

## Durée et fabrication

83 scènes, environ 16 minutes ; premier test vers 6 minutes. Mesure réelle après la synthèse de la voix.

La chaîne n'a produit jusqu'ici que des films de moins d'une minute, et rien dans son code ne fixe de limite de durée. Avant le film entier, une planche test : le chapitre 2 seul, rendu puis figé. Ensuite, le chapitre 7, le plus long, rendu seul.

Ce que la chaîne permet aujourd'hui, et ce qu'il faudra développer (lecture de `film-chain/check_manifest.py` et `build_from_fiche.py`, 30 novembre 2026) :

- **Scènes observées.** Un film approuvé n'admet que des scènes au statut `observed`, sauf un insert (`check_manifest.py`, lignes 595 à 600). Les cartons, les scènes *dit* et les captures fixes seront donc des pages HTML locales filmées par le script, comme le font déjà les deux films Outlook figés, qui filment la page locale `outlook.html` affichant les captures PNG : la page affichée est l'événement observé. Le bandeau des captures fixes fait partie de cette page.
- **Un seul insert, en fin de film** (`check_manifest.py`, lignes 498 à 508). Les cartons ne peuvent pas être des inserts.
- **Sous-titres.** La chaîne produit les sous-titres SRT et VTT depuis la voix (`build_from_fiche.py`) : la mention « pour l'exemple » des liens y figure donc aussi.
- **À développer, à décider** : les repères de chapitres (aucun fichier de chapitres n'est produit), la capture d'un film de cette durée, ou à défaut l'assemblage de chapitres capturés à part.

## Tournage à l'identique du code

Instant T : `main` du builder à `cef7d83` (30 novembre 2026, 20 h 26, #263 : logo Marianne à ses proportions dans l'Outlook classique ; #265 : « Article sans image » dans la liste des composants), identique à `origin/main` (`git ls-remote`, 30 novembre 2026, 21 h 40). Le storyboard visait d'abord `79533cd` ; le builder a avancé pendant sa rédaction. Les répétitions des versions 8 et 9 ont été jouées après 20 h 26, donc sur `cef7d83`, et c'est ce commit qui est filmé, pour tous les chapitres. Les fichiers de code cités sont inchangés entre les deux commits, sauf `view.js`, dont les lignes 43 et 49 citées sont identiques.

1. **Les ateliers filmés.** Copie locale de `app/distribution/web/` à `cef7d83`, servie sur la machine de tournage. Ses fichiers sont ceux que publie GitHub Pages ; la publication y ajoute `atelier-portable.html` (`pages.yml`, ligne 69), absent de la copie locale : le lien de la scène 42 n'est donc que montré. Pour les scènes 43 à 46 : `app/distribution/portable.html` (SHA-256 commençant par `bd42ccb162e5eea8`). Les empreintes sont épinglées dans la fiche.
2. **Le même courriel dans la VM.** Hors film, la newsletter « Fermeture de l'accueil » est exportée seule, par « Exporter » sur sa carte (dernière étape de la répétition, contrôlée), importée dans le portable copié dans Windows (empreinte vérifiée), puis copiée par « Copier le courriel ».
3. **Les captures, dans l'ordre des scènes 24 à 32.** Chacune porte dans son bandeau la date, le build de Windows et la version d'Outlook. Pour chaque Outlook, classique et nouveau : le collage, l'envoi et le message reçu, avec le contrôle des liens et des images. Les scènes 31 et 32 nomment l'Outlook qui envoie et celui qui reçoit.
4. **Le compte de messagerie** (scènes 31 et 32) est configuré par Alex dans les Outlook de la VM ; aucune connexion ni saisie de mot de passe sans lui. Sans compte, ces deux scènes deviennent *dit*, avec la même voix, et la fiche le note.
5. **Le code ne bouge pas.** Avant le rendu final, `git fetch` du builder : si `main` a avancé dans `app/`, on garde `cef7d83` et la fiche le dit, ou on recommence tout sur le nouveau commit, répétition comprise. Jamais un mélange.

La VM : `pac-windows`, dans UTM sur le MacBook Pro (réseau, presse-papiers et dossier partagés), en marche le 30 novembre 2026, sans accès à distance (ports 22, 3389, 5985, 5986 et 445 fermés ; `utmctl` refusé depuis SSH). Les gestes dans Windows se font devant l'écran du MacBook.

Les deux films Outlook actuels, sur des captures antérieures au #259, sont remplacés par le chapitre 5.

## Décisions

- **Un seul film chapitré** (décision d'Alex, 30 novembre 2026).
- **Couverture** : une fonction seulement nommée sur un carton ne compte comme couverte que pour les fonctions de secours du chapitre 9. Hors film : la copie de diagnostic et la page SNUM, réservées à l'assistance et à l'équipe.
- **q1, fonctions de secours** : « Importer du JSON », « Tout effacer » et « Appliquer la mise à jour » restent nommés au chapitre 9. Proposition par défaut, à confirmer par Alex.
- **q2, boutons jumeaux** : « Dupliquer la newsletter » et « Supprimer la newsletter » de l'éditeur sont montrés à la scène 36, « Exporter la newsletter ouverte » à la scène 40. Proposition par défaut, à confirmer par Alex.
- **q3, scène 30** : capture fixe si la VM la fournit, sinon *dit*. Proposition par défaut, à confirmer par Alex.
- **q4, fichier HTML téléchargé** : tranchée par le guide d'utilisation à `cef7d83` (ligne 115) : pour Outlook, le chemin pris en charge est « Copier le courriel » puis Ctrl+V ; le fichier, utilisé comme papier à lettres, décale les articles sans image et étire le logo. La scène 22 le dit.
- **Restauration** : filmée dans le portable, qui sert de jeu d'essai (scènes 44 à 46). Le portable reçoit d'abord la newsletter seule, puis la sauvegarde à deux newsletters la remplace : deux cartes, et non trois, montrent le remplacement. Dans la version en ligne, elle remplacerait les newsletters du film.
- **Fenêtre de confirmation de l'identité** : elle n'apparaît que si un en-tête ou un pied de la newsletter a été modifié. Le film applique l'identité à un plan neuf, où elle n'apparaît pas ; la voix de la scène 79 la dit, avec sa source. Ce choix évite d'appliquer à une lettre l'identité d'un autre public.
- **Liens** (décision d'Alex, 30 novembre 2026) : pages réelles de `service-public.gouv.fr` qui correspondent à leur texte, présentées comme des exemples par la voix et le sous-titre (14, 20, 68).
- **Retiré** : l'interrupteur « Nouvel Outlook » comme repère, qu'aucune source ne documente.

## Traitement des trois avis de Codex sur la version 10

Même grille, trois consultations : 7,9, 7 et 7 sur 10 (`second-avis-v10-1.json` à `-3.json`, scratchpad de la session). Deux avis plafonnent à 7 pour un défaut bloquant.

- Défaut bloquant, scène 68 : la voix demandait de vérifier un désabonnement que l'exemple ne peut pas montrer. Nouvelle voix : tester ce lien dans sa vraie newsletter, puis, ici, retirer l'ancien bloc. Voix resynthétisée et partie 4 recapturée.
- Écart de commit relevé par les trois avis : il venait du dossier transmis, qui reprenait la contrainte de la version 9 (`79533cd`). Le storyboard filme `cef7d83` et l'explique ; le dossier est corrigé.
- Textes alignés sur l'image : clic « Retour à Mes newsletters » (83) ; ouverture du nouveau message et clic dans le corps (27) ; scènes qui rappellent la règle des liens (14, 20, 68).
- Non repris, à décider : remplir un article entier à vitesse normale au chapitre 7, et préciser l'usage du fichier HTML (22) ou le point de départ du rappel (40). Chacun change une voix ou un geste, donc une partie entière à recapturer.

## Traitement des trois avis de Codex sur la première rédaction de la version 9

Grille fixe, même dossier, trois consultations : 7,7, 7,7 et 7 sur 10 (`second-avis-v9-1.json` à `-3.json`). Corrections communes aux trois avis :

- rappel des sept jours exact (40), seul défaut jugé bloquant, par un seul avis ;
- renvois à « Exporter la newsletter ouverte » corrigés (40) ;
- pied de page rempli à vitesse normale, avec le contrôle de l'adresse de la politique (16) ; la scène passe au chapitre 3 ;
- conséquences dites au moment du geste : objet daté après duplication (37), modèles et identités remplacés par la restauration (45) ;
- désabonnement : la voix distingue l'exemple et la vraie adresse de désabonnement (20), puis l'adresse de gestion de la liste (67, 68) ;
- fichier HTML : le collage passe toujours par « Copier le courriel » (22) ;
- relecture de la lettre allégée avant la copie (73) ;
- export pour la VM sorti du film et placé en fin de répétition.

Non repris : Outlook, en attente de la VM ; la lecture du presse-papiers par la répétition, qui ne changerait pas le film.

Après ces corrections, trois nouvelles consultations sur le même dossier : 7,8, 8 et 8 sur 10, aucun défaut bloquant, preuve de la répétition jugée partielle (`second-avis-v9-final-1.json` à `-3.json`). Quatre corrections de texte ont suivi, sans changer aucun geste : voix des scènes 22, 39, 40 et 68, et décompte des champs (quatorze). Elles n'ont pas été renotées.

## Traitement de l'avis de Codex sur la version 8

Avis complet dans le scratchpad de la session (`second-avis-v8.json`).

- Provenance de la répétition : script, sortie et journaux positif et négatif nommés avec leur empreinte ; le dossier transmis garde les chemins absolus sous une forme lisible.
- Liens : « pour l'exemple » dit dès le premier lien (14) ; la scène 67 met en place et contrôle le lien du nouveau pied avant que la scène 68 retire l'ancien.
- Scène 36 : seulement *montrée* ; le retour à la liste ouvre la scène 37.
- Restauration rendue observable : newsletter seule importée, puis sauvegarde à deux newsletters ; deux cartes après (44 à 46).
- Contrôles ajoutés : ordre réel des repères (4), cadrage du constat (17), contenu des fichiers (39, 40), conservation de l'original (41), accueil guidé vide du portable (43), texte de la fenêtre de restauration (45), nature des onze points (49), lien du nouveau pied (67), nombre exact de cartes (83).
- Scène 62 : le clic sur l'article est écrit.
- Défilement de la répétition : principe écrit dans « Répétition stricte ».
- Non repris : Outlook (en attente de la VM) ; pieds de page refaits seul (les scènes 67 à 69 en montrent un, le reste est accéléré).
- Constat nouveau, hors avis : les limites de la chaîne (« Durée et fabrication »).

## Traitement de l'avis de Codex sur la version 7

Avis complet dans le scratchpad de la session (`second-avis-v7.json`). Codex n'a eu que le dossier, sans navigateur ni dépôt.

- Outlook, scènes 24 à 33 : en attente des captures de la VM ; exigence ajoutée à « Tournage » (collage, envoi et reçu par Outlook).
- Liens d'un service fictif : expliqués dans « Les valeurs du film » et par la voix (15, 20).
- Import de la scène 44 : fichier nommé, sauvegarde complète distinguée de la newsletter seule (39).
- Valeurs posées : scènes 53, 62 et 67 déclarées comme telles ; la scène 62 contrôle qu'une image de plus est dans l'aperçu ; la scène 64 ne prétend plus déplier la liste.
- Répétition : code de sortie 1 en cas d'échec, erreurs du portable collectées, cadrage contrôlé aussi en largeur, adresses des liens contrôlées (14, 20, 65, 69, 70), contenu des fichiers exportés contrôlé (39, 40), poids mesuré à la scène 71, quatre cartes contrôlées (83), retour au bloc contrôlé sans défilement du script (60), clic sur « Annuler les champs invalides » écrit (66), essai négatif.
- Restauration filmée dans le portable (45, 46) ; rappel des sept jours dit avec sa source (40) ; « Exporter la newsletter ouverte » montré (40).
- Fichier HTML : limite déclarée, question q4, tranchée depuis par le guide à `cef7d83`.
- Relevés : cadrage horizontal de la scène 8, onze points (49), ordre rétabli bouton compris (59), alerte de poids présentée comme extrait (71).
- Non retenu : le chemin `file://~/…` signalé vient du dossier, où les chemins du poste avaient été masqués ; le script utilise un chemin absolu.

## Traitement des retours de l'audit indépendant de la version 6

- logic-001, valeurs de la lettre : toutes fixées et jouées (70) ; la copie sans fenêtre (73) prouve qu'il ne reste aucune valeur de démonstration avant le modèle (74).
- logic-002, bilan sans contrôle : chaque étape contrôle un résultat.
- logic-003, messages hors cadre : « la caméra remonte au message » (21, 37, 39, 44, 46, 66, 73, 79), contrôlé dans la fenêtre.
- logic-004, couverture : « Ajouter un lien » et « Retirer le lien 1 » (67 à 69) ; installation montrée (3).
- logic-005, intitulés : fenêtre de la scène 6, boutons d'annulation (51, 57, 59).
- logic-006, affirmations annexes : publication et copie locale distinguées ; `shell.html`, ligne 16 ; « Reprendre » rouvre la newsletter en cours (35).
- risk-001, ordre après le glisser : rétabli (59).
- risk-002, « rédaction enrichie » : « format HTML » (24, 33).
- risk-003, fichier HTML : scène 22, sourcée par le guide à `cef7d83`.
- risk-004, pied de page d'un autre public : identité de la lettre appliquée à une invitation aux mêmes partenaires (77 à 79).
- risk-005, durée : planches tests des chapitres 2 et 7.
- risk-006, valeurs des chapitres 7 et 8 : fixées, avec le poids mesuré.

## Historique

- Version 10 : tournage du 30 novembre 2026 ; chapitre 5 écrit d'après les captures réelles ; scène 34 jouable sans geste inutile ; voix de la scène 82 reformulée ; commit filmé `cef7d83`.
- Version 9 : avis de Codex sur la version 8, hors Outlook ; restauration rendue observable ; liens présentés comme exemples ; limites de la chaîne déclarées ; journaux et essai négatif conservés.
- Version 8 : avis de Codex sur la version 7, hors Outlook ; restauration filmée dans le portable ; liens et fichiers contrôlés par la répétition, qui échoue désormais si un contrôle échoue.
- Version 7 : retours de l'audit indépendant de la version 6 ; valeurs de la lettre fixées ; alerte de poids filmée ; identité appliquée à une invitation.
- Version 6 : retours de l'audit indépendant de la version 5 ; répétition stricte.
- Version 5 : couverture étendue, transitions, rédaction enrichie, liens accordés.
- Version 4 : liste exacte des champs, première répétition.
- Version 3 : image déplacée vers le plan, alerte unique préparée, sources citées.
- Versions 1 et 2 : ordre des chapitres, premier test avant les fonctions avancées.
