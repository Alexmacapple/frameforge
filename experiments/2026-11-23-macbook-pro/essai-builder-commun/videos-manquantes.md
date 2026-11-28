# Vidéos qui manquent encore à la série

Analyse du 28 novembre 2026, faite en repartant du dépôt `builder-mail-dsfr` (commit `290b965`) et non de la liste des films. Elle répond à une question : qu'est-ce qu'un utilisateur doit comprendre ou savoir faire, que les dix-sept films du [sommaire](README.md) ne montrent pas ?

Méthode : inventaire des fonctionnalités visibles par un agent distinct, sans accès à notre liste d'idées, à partir du code (`app/source/`), du catalogue, des guides, du journal des changements et des tickets ouverts ; puis comparaison avec les dix-sept films. Deux de ses déductions ont été rejouées dans le navigateur avant d'être retenues.

## Ce qui ressort

Les films couvrent bien les parcours : créer, composer, réutiliser, copier, sauvegarder. Ils couvrent mal trois choses :

1. **L'écriture elle-même** : ce qu'on peut taper dans un champ, les règles des liens, ce qui bloque.
2. **Les limites de l'outil** : ce que la vérification ne voit pas, ce que l'aperçu ne garantit pas, ce que les filets de sécurité ne rattrapent pas.
3. **Les blocs de service** : en-têtes, pieds de page, logos, abonnement, désabonnement.

## Films proposés

### Priorité 1 : usage quotidien

| Film | Ce qu'il montre | Source dans le dépôt |
|---|---|---|
| Écrire dans un bloc | Entrée fait un vrai retour à la ligne ; le champ s'agrandit ; pas de gras ni de lien au milieu d'un texte ; pour un lien dans le texte, le composant « Liens d'action et de texte » | `render.js`, `view.js` (`fitField`), `UTILISATION.md` l. 15 |
| Les liens : règles et erreurs | Seul `https://` est accepté ; `mailto:` dans les pieds de page ; l'erreur apparaît en quittant le champ ; la valeur invalide n'est pas enregistrée ; « Annuler les champs invalides » | `model.js` (`URL_MESSAGES`, `footerUrl`), `editor.js`, `state.js` (`guardEdit`) |
| Déplacer un bloc loin | « Déplacer à la position », la poignée et le glisser-déposer à la souris, « Descendre », « Annuler le déplacement du bloc » | `view.js`, `editor.js`, `docs/tickets/reagencer-blocs.md` |
| Ce que la vérification voit, et ce qu'elle ne voit pas | Les autres contrôles (intitulé qui affiche un autre domaine que sa destination) ; les trois blocages durs ; et la limite : une image d'exemple n'est pas signalée | `checks.js` (`RULES`), `render.js` (`assertOutput`) ; limite vérifiée, voir plus bas |
| Avant d'envoyer : ce que l'atelier ne garantit pas | L'aperçu n'est pas le message reçu ; ses liens sont inactifs exprès ; le nom n'est pas l'objet ; l'envoi de test est la seule preuve | `README.md` l. 33, `PRISE-EN-MAIN.md` l. 21 et 80, `UTILISATION.md` l. 191 |

### Priorité 2 : usage occasionnel

| Film | Ce qu'il montre | Source dans le dépôt |
|---|---|---|
| En-têtes et pieds de page | Deux logos, pour fond clair et fond sombre, à changer tous les deux ; logo d'opérateur ; mention d'abonnement et lien vers la politique de données | `scripts/catalogue.py` (`MARIANNE`, `OPERATOR`, `PRIVACY`), `UTILISATION.md` l. 70 |
| Abonnement et désabonnement | « Lien de désabonnement » en HTTPS ou `mailto` ; « Gestion des abonnements » avec « Ajouter un lien » et « Retirer le lien » | `view.js` (`footerLinks`), `UTILISATION.md` l. 28 à 35 |
| Les blocs riches | Bannière de campagne, chiffres clés et liste, deux cartes d'information, contact de service ; variantes lavande, blanc, gris | `reference/catalogue.json`, `FIELD_LABELS` |
| Un courriel bien structuré | Titre principal, section, partie : l'ordre des blocs fait la structure lue par les lecteurs d'écran ; alternative textuelle, vide pour une image décorative | `catalogue.py` (`HEADING_FIELDS`), `render.js`, `UTILISATION.md` l. 66 |
| Depuis l'éditeur | Changer de newsletter sans repasser par l'accueil (« Ouvrir cette newsletter ») ; « Exporter la newsletter ouverte » ; « Reprendre » sur l'accueil ; le rappel après sept jours sans export | `shell.html` l. 14 et 23 à 26, `library-actions.js`, `state.js` |
| Les filets de sécurité et leurs limites | Annuler un retrait ou un déplacement ne tient que jusqu'à la fermeture ; « Restaurer l'état précédent » n'est pas un « annuler » ; « Tout effacer » | `state.js` l. 56 à 59, `UTILISATION.md` l. 52 et 166 ; limite vérifiée, voir plus bas |
| Télécharger le HTML | Quand la copie est refusée ; sa propre fenêtre de vérification ; ce qu'il garde de plus que la copie | `files.js`, `checks.js` (`confirm`), `UTILISATION.md` l. 111 et 136 |

### Priorité 3 : usage rare ou public restreint

- **Voir chaque composant dans un vrai message** : le fichier de qualification `app/distribution/qualification.courriels.json`, importable, réunit les cinquante-deux sections. Utile aux référents.
- **Se faire aider par un agent** : le skill `newsletter-contribution` explique les composants et fabrique un fichier de newsletter à importer.
- **La page SNUM** de revue de presse : public interne.

### Bloqués, déjà connus

Collage dans la messagerie, installation proprement dite et mise à jour, image depuis une adresse en ligne. Le premier dépend de la qualification Outlook en cours dans le builder (tickets 13, 52, 250 à 257).

## Trois ajouts à des films existants, plutôt que des films neufs

- **Film 15, gérer ses newsletters** : dupliquer ou créer depuis un modèle remplace un objet qui contient une date par le nom de la newsletter. L'atelier le dit, le film non (`model.js`, `derive` et `hasDate`).
- **Film 11, identité de service** : l'identité emporte tous les blocs des familles « En-têtes » et « Pieds de page », et les remet en haut et en bas. Déduit du code (`library-actions.js`, `applyIdentity`), non vérifié à l'écran.
- **Films 4 et 5** : « Point de départ » et « Exemples » portent les mêmes noms pour deux choses différentes, un plan vide et une newsletter remplie (`parcours-premiere-visite-205.md`, constat 3).

## Deux constats sur l'atelier, vérifiés dans le navigateur

Rejoués le 28 novembre 2026 sur l'atelier portable du commit `290b965`, avec Chromium, puis relus par Codex sur le code (confirmés avec réserves, intégrées aux tickets).

- **Une image d'exemple n'est pas signalée**, ticket [builder 260](https://github.com/alexandra-guiderdoni/builder-mail-dsfr/issues/260). Un bloc « Image 16:9 et source · blanc » laissé avec son illustration par défaut et une alternative vide, légende seule modifiée : dans une newsletter légère (84 582 octets), « Copier le courriel » copie directement. La vérification ne regarde que les textes et les liens. Dans une newsletter plus lourde, la fenêtre s'ouvre, mais pour le poids, pas pour l'image.
- **La promesse « resteront récupérables » ne tient que jusqu'à la sauvegarde suivante**, ticket [builder 261](https://github.com/alexandra-guiderdoni/builder-mail-dsfr/issues/261). Après « Restaurer une sauvegarde », une seule modification enregistrée suffit pour que « Restaurer l'état précédent » ne rende plus les newsletters d'origine. Le stockage se comporte comme le guide le décrit ; ce sont les deux messages affichés qui promettent sans réserve.

## PDG pass

Auto-vérification PDG, pas une revue indépendante : l'inventaire vient d'un agent distinct, mais le classement et les propositions de films sont de la même session que la série.

- **Déclenchement** : oui. Ce document sert de plan de production et sera exécuté par un autre agent ou une autre session.
- **Sources inspectées** : par l'agent d'inventaire, `app/source/` (dont `shell.html`, `editor.js`, `view.js`, `checks.js`, `render.js`, `library-actions.js`, `state.js`, `storage.js`, `model.js`), `scripts/catalogue.py`, `reference/catalogue.json`, `README.md`, `PRISE-EN-MAIN.md`, `UTILISATION.md`, `CHANGELOG.md` récent, tickets ouverts. Par cette session : les dix-sept fiches et captures, et le navigateur pour les deux constats.
- **Non lu, donc inconnu** : `app/snum/`, `FORMAT-JSON.md`, `MAINTENANCE.md`, `RECETTE-APPLICATION.md`, `SPECIFICATION.md`, le journal des changements avant le 14 novembre, les tickets fermés, le protocole du test utilisateurs 206. Aucune proposition ne s'appuie dessus.
- **Recouvrements** : aucun film proposé ne refait un film existant. Trois sujets sont rangés en ajouts à des films existants pour ne pas créer de doublon.

Connus et inconnus :

- **Connus connus** : les dix-sept films et ce qu'ils montrent ; les fonctionnalités lues dans le code et les guides ; les deux constats vérifiés.
- **Inconnus connus** : le public visé (agent débutant, référent, rédacteur régulier) ; la destination de diffusion ; l'issue de la qualification Outlook et Mélissa ; si le mode sombre se prévisualise dans l'atelier.
- **Connus inconnus**, ce qu'on tenait pour acquis sans l'avoir écrit : « la vérification attrape les oublis » est faux pour les images ; « l'état précédent me protège » est faux après une modification ; « le catalogue est couvert » ne vaut que pour quatre composants sur cinquante-deux.
- **Inconnus inconnus** : ce que les vrais utilisateurs ratent. Le test utilisateurs 206 n'a pas été lu ; il peut contredire ce classement. Les cas sur téléphone ou fenêtre étroite ne sont filmés nulle part.

Garde-fous pour qui produira ces films :

- Chaque film DOIT partir d'un comportement observé dans le navigateur de capture, pas d'une ligne de ce tableau : sept sources sur douze sont lues dans le code, pas vues à l'écran.
- Les points marqués « déduit » DOIVENT être rejoués avant d'écrire la narration.
- Un film NE DOIT PAS promettre un rendu à la réception, ni présenter « Restaurer l'état précédent » comme un moyen de revenir en arrière.
- Les deux constats NE DOIVENT PAS être corrigés depuis ce dépôt : ils relèvent du builder, où les tickets 260 et 261 les portent.
- Preuve attendue par film : journal de capture portant le résultat annoncé, et contrôle de fiche sans FAIL, comme pour les dix-sept premiers.

Mauvais chemin à éviter : produire douze films en suivant ce tableau à la lettre, sans vérifier à l'écran, et montrer avec assurance un comportement que le code laisse seulement supposer.

Fiche de validation humaine : fichier `essai-builder-commun/videos-manquantes.md` ; à regarder, l'ordre des priorités et les deux constats ; résultat attendu, une liste de films à lancer ; risque accepté, un classement d'utilité fait sans retour d'utilisateurs. Phrase d'approbation : `Approved after human validation.`
