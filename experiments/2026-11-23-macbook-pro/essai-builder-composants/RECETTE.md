# Recette des trois capsules du catalogue

3 décembre 2026, Mac Studio. FrameForge à `384ff38` avec les sources locales des capsules. Atelier portable filmé à `e41c3bf97684c31f0714b742f2bb157025d93c24`. Toutes les versions restent au statut éditorial `DRAFT`.

| Capsule | Durée | Niveau intégré | Crête vraie | SHA-256 du MP4 |
|---|---:|---:|---:|---|
| [Bouton primaire](bouton-primaire/media/bouton-primaire.mp4) | 29 s | −19,8 LUFS | −6,6 dBTP | `dbcbc4247b5cb8b18a29d9d93d595d74b86e6b4e8b548920dc41be5bae8d2963` |
| [Image 16:9 et source](image-16-9/media/image-16-9.mp4) | 51 s | −19,6 LUFS | −6,1 dBTP | `d6adc16683ef0d32e4069031f33d131484969f909bd5ce49ace50f9063bbf2fc` |
| [Pré-en-tête masqué](pre-en-tete/media/pre-en-tete.mp4) | 25 s | −19,7 LUFS | −5,0 dBTP | `152937defa9c30163e0cb632abbd30acbbff3d74ae0e08b782ff13469335f92d` |

## Contrôles

- **PASS — Gestes et résultats.** Les trois journaux relient les actions filmées aux résultats observés et aux repères de sous-titres. La capture attend l’ouverture de la lettre de départ et relit les valeurs de ses champs avant de filmer la saisie.
- **PASS — Contre-essais.** Dans une exécution locale de la capture finale du bouton avec la saisie de l’adresse neutralisée, la capture est refusée. L’adresse relevée reste `https://exemple.invalid/` alors que `https://exemple.invalid/rendez-vous` est attendue. Pour l’image, neutraliser la remise du fichier laisse le visuel du catalogue et fait échouer l’attente du nouveau visuel. Aucun MP4 de capture issu de ces contre-essais. Journaux `local/omission-adresse-finale.log` et `local/omission-image-finale.log`.
- **PASS — Vidéo.** Décodage complet des pistes vidéo et audio par FFmpeg avec `-xerror`. Trois fichiers en 1 920 × 1 080, 30 images/s, H.264 et AAC. Comparaison `cmp` réussie entre le témoin HyperFrames et le fichier issu du garde pour chaque capsule.
- **PASS — Texte et son.** Concordance fiche, transcription et sous-titres SRT/VTT, durée des clips et repères vérifiés par la chaîne. Détection du son par scène et niveau mesuré sur le MP4 livré. Les planches ci-dessous ont été relues pour les gestes, les éléments utiles et la place des sous-titres.
- **PASS — Données des exemples.** Le navigateur de capture s’ouvre sur une page locale indépendante avec une lettre fictive. Les adresses utilisées relèvent du domaine réservé `exemple.invalid`. Aucun identifiant personnel relevé sur les planches et dans les métadonnées des trois MP4.
- **UNVERIFIED — Revue éditoriale.** Prononciation, rythme, compréhension à l’écoute seule et approbation par Alex.
- **UNVERIFIED — Réception du pré-en-tête.** Le masquage dans le corps est contrôlé dans l’atelier. La ligne de réception est une simulation explicitement signalée. Le comportement dans une messagerie reste à vérifier par un envoi de test.
- **NOT_APPLICABLE — Recette de diffusion.** Lot local au statut `DRAFT`.

## Lecture des planches

- [Bouton primaire](bouton-primaire/media/bouton-primaire-planche.png)
- [Image 16:9 et source](image-16-9/media/image-16-9-planche.png)
- [Pré-en-tête masqué](pre-en-tete/media/pre-en-tete-planche.png)

Dans la capsule Image, le sélecteur natif est représenté par la visée du champ. L’atelier réinitialise le champ fichier après l’intégration. Le changement de visuel, puis la légende et le lien, restent visibles dans l’aperçu.
