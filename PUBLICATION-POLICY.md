# FrameForge — Politique de brouillons et de diffusion

Décision du 23 novembre 2026. **Statut : règle de workflow documentaire ; pas une barrière technique d'autorisation implémentée.**

## Principe

Les agents peuvent préparer, monter, corriger, rendre et tester des **brouillons locaux** sans demander une autorisation pour chaque itération, dans les limites des sources et données déjà autorisées. **Aucune diffusion publique ou transmission du média à un tiers sans accord humain explicite préalable.**

Une validation du montage, de la narration, des sous-titres ou de la recette n'autorise **pas** automatiquement la diffusion.

## Statuts distincts

- **DRAFT** : version de travail locale, modifiable, non diffusable.
- **REVIEWED** : version identifiée dont la recette et les retours humains sont consignés ; reste non diffusable.
- **APPROVED_FOR_RELEASE** : autorisation explicite de diffusion pour une **version précise**, une **destination précise** et les conditions applicables. Ne se déduit jamais d'un PASS technique, d'un simple « go » pour une expérience ou d'une validation éditoriale.
- **REVOKED / SUPERSEDED** : l'autorisation ne s'applique plus à une version modifiée ou remplacée.

## Avant diffusion

1. Identifier l'artefact exact (nom, empreinte SHA-256, durée, pistes) et la destination.
2. Vérifier les droits et la provenance des médias, les crédits éventuels, la confidentialité, les sous-titres et les informations sensibles.
3. Présenter la version et la destination pour **approbation humaine explicite de diffusion**.
4. Ne publier ou transmettre qu'après cet accord ; conserver la preuve de décision et les conditions.
5. Toute modification du film après approbation entraîne une nouvelle recette adaptée et une nouvelle autorisation de diffusion pour la version modifiée.

## Pendant une prise

- Utiliser des données fictives. Noter dans la fiche le rôle et la session utilisés.
- Ne déclencher aucun envoi, lien client, notification ni changement irréversible.
- Une capture historique sert de repère de cadrage tant que ses données ne sont pas vérifiées. Refaire la capture sur données fictives quand un masque cacherait une information utile.
- Regarder le cadre entier : listes voisines, arrière-plan, compte connecté, noms de fichiers, adresses, dates, montants, liens et notifications. `recette.py` cherche les chemins et les jetons dans les métadonnées et les textes, pas dans les images : une personne ou un agent doit regarder les images.

## Conservation et purge des médias

- **Fichiers temporaires des outils** : chaque outil supprime les siens à la fin, même en cas d'erreur.
- **Captures, voix et témoins** : gardés tant que le film existe. Sans eux, une scène ne peut pas être reprise seule.
- **Films approuvés et leurs entrées** : gardés, avec une copie sur un autre support (voir « Mettre les films approuvés à l'abri » dans le README de `film-chain`).
- **Essais et brouillons abandonnés** : lister les fichiers et leur taille, puis supprimer seulement après l'accord d'Alex. Aucune purge automatique.
- **Médias qui montrent une donnée réelle par erreur** : les isoler, prévenir Alex aussitôt, et ne pas les copier ailleurs.

## Portée des permissions

Cette règle **n'empêche pas techniquement** un agent disposant d'un accès réseau ou d'identifiants de publier : elle interdit l'action dans le workflow. Pour une garantie technique, les identifiants et droits de publication doivent être séparés des agents de rendu. Aucun dispositif de signature, service de permissions, compte dédié ou orchestrateur n'est ajouté par cette décision.

La politique ne donne pas non plus carte blanche pour publier du code, des issues, des commentaires ou envoyer des courriels : ces actions restent soumises à leurs propres autorisations explicites.

## FF-10

Les contrôles de préservation des éléments éditoriaux restent utiles pour éviter les régressions entre brouillons. Ils ne doivent pas être confondus avec une autorisation de diffusion ni avec une protection générale contre un agent malveillant. **FF-10 reste ouvert pour sa garantie technique de correction humaine** ; la politique de diffusion est une décision métier distincte.

Aucun média NASA n'est autorisé à la diffusion par ce document.
