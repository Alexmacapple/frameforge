# Une consigne que l’on peut suivre sans l’image

**À la prochaine écriture, lire la consigne à voix haute en cachant l’image.** Peut-on distinguer la bonne commande et vérifier le résultat ? Dans la démonstration des fenêtres, deux boutons s’appellent « Supprimer mon compte ». Le titre de la section fait la différence.

Cette grille adapte [l’article d’Amy Albin du 3 décembre 2026](https://www.24a11y.com/2026/writing-accessible-training-instructions-for-screen-reader-users/). Les formulations A et B ci-dessous sont des propositions pour deux tâches existantes. A sert de témoin visuel construit pour l’essai. Les films et leurs transcriptions restent inchangés.

## Six questions avant l’enregistrement

1. **Chemin** — Où commence-t-on ? Quel titre distingue deux commandes identiques ?
2. **Libellé** — Quel nom permet de retrouver la commande ?
3. **Rôle** — Est-ce un bouton, un lien, une case à cocher ?
4. **Action** — Quel geste effectuer ? Un repère visuel peut le compléter.
5. **État** — Qu’est-ce qui est coché, ouvert ou sélectionné ? Où est le focus ?
6. **Résultat** — Quel message ou changement vérifiable indique qu’on a terminé ?

## Essai 1 · Réserver avec un vidéoprojecteur

**A · Repères visuels.** « Cliquez au milieu, cochez la petite case en dessous et cliquez sur le bouton bleu. Le bandeau vert apparaît. »

**B · Voix ou texte.** « Dans “Choisir une salle”, activez le bouton “Salle Érable 12 places”. Cochez la case “Ajouter un vidéoprojecteur”. Vérifiez qu’elle est cochée. Passez au bouton “Réserver” et activez-le. Vérifiez que le message indique “Salle Érable réservée avec vidéoprojecteur.” »

**Vérification.** Le bandeau apparaît aussi en cas d’erreur. Sans salle, le message demande de choisir une salle. Sans cocher la case, la confirmation indique « sans vidéoprojecteur ». Le texte exact distingue les trois situations. La démonstration locale n’envoie aucune réservation. Dans l’arbre d’accessibilité de Chromium, « 12 places » fait partie du nom du bouton. La confirmation apparaît dans un élément de rôle `status` avec `aria-live="polite"`. Sa restitution par un lecteur d’écran reste à vérifier.

[Formulaire][form] · [Résultat capturé][book] · [Transcription V2][tb] · [Sous-titres, 1,500 à 13,400 s][sb]

## Essai 2 · Ouvrir puis fermer le dialogue sans supprimer

**A · Repères visuels.** « Cliquez sur le bouton du bas. Quand le panneau apparaît, appuyez sur Échap. »

**B · Voix ou texte.** « Sur cette maquette uniquement, dans la section “Version corrigée”, activez le bouton “Supprimer mon compte”. N’activez jamais le bouton “Supprimer” du dialogue. Vérifiez que le dialogue “Supprimer votre compte ?” s’ouvre et que le focus se place sur “Annuler”. Appuyez sur Échap. Vérifiez que le dialogue se ferme et que le focus revient au bouton de départ. Si une étape échoue, arrêtez-vous et signalez laquelle. »

**Vérification.** Sur la page de démonstration uniquement, répéter dans « Version fautive ». Après Échap, la fenêtre reste ouverte. La consigne doit permettre de signaler le blocage. Ne jamais activer « Supprimer ».

[Les deux sections][modal] · [États observés][events] · [Transcription][tm] · [Sous-titres, 24,425 à 45,500 s][sm]

## Ce que les maquettes permettent de vérifier

**PASS · Contrôle des maquettes le 30 décembre 2026, Mac Studio, base `f3f058da39793ed144e2a54dacb519d0b5d69653`.** Sur les deux pages HTML locales hors réseau, Playwright 1.62.0 et Chromium 151.0.7922.34 ont ciblé les commandes par rôle et nom, puis par titre de section en cas de doublon. Entrée active les boutons. Espace coche la case et Tab atteint « Réserver ». Les trois messages et les deux comportements d’Échap ci-dessus ont été reproduits. Ce contrôle porte sur l’interface de démonstration.

**FAIL · Deux raccourcis à écarter.** Se fier à la présence du bandeau accepte deux résultats incorrects. Choisir le bouton de suppression par son seul nom donne deux cibles. Ces décomptes décrivent les pages, sans aucune mesure de performance humaine.

### Relecture ciblée avec UX Checklist

**Verdict sur les consignes A · À corriger.** La structure de la consigne de réservation et le parcours de fermeture posent chacun un problème. La décision commerciale est hors périmètre. La hiérarchie visuelle et la compréhension réelle des variantes B restent non vérifiées.

1. **Réservation.** Le bandeau seul ne distingue ni l’erreur ni l’option omise. Conserver le nom de la salle et vérifier le texte avec et sans vidéoprojecteur, puis sans salle.
2. **Fermeture.** Le nom du bouton seul ne distingue pas les deux parcours. Donner le titre de section et contrôler la fermeture puis le retour du focus. Conserver la version fautive comme témoin.

Fable et Antigravity ont relu les propositions sur dossier. Leurs remarques ont conduit à retirer le repère de couleur de la consigne B, à vérifier le nom de la salle et à préciser les conditions d’arrêt. Les observations techniques proviennent des essais locaux.

## Comment essayer les formulations avec des personnes volontaires

**UNVERIFIED · Essai humain à prévoir.** Les écoutes antérieures de la [réservation V2][lb] et du [dialogue][lm] ne portent pas sur ces variantes. Aucun essai de lecteur d’écran ni écoute des nouvelles phrases. Recueillir et noter le consentement avant de commencer. Pour chaque tâche, répartir A et B entre personnes découvrant le parcours. Garder la même page et le même mode de présentation, voix ou texte. Relever séparément chaque commande erronée, chaque arrêt empêchant de finir et chaque aide reçue. Demander le résultat constaté sans suggérer la réponse. Arrêter au premier blocage, à toute demande d’aide ou de retrait, ou si la personne risque de déclencher une suppression. Noter la fin de l’essai autonome avant de proposer une aide.

À remplir par essai — consentement ___ · tâche ___ · variante ___ · voix ou texte ___ · résultat cité ___ · erreurs ___ · blocages ___ · aides ___ · réussite sans aide ___ . Laisser vide toute mesure absente.

**NOT_APPLICABLE · Production.** Étude éditoriale seule. [Nº 7][i7], [nº 36][i36] et [nº 101][i101] restent clos. La retouche de rushes du [nº 125][i125] fait l’objet d’un [bilan distinct](retouche-rushes-125-2026-12-30.md).

## Annexe · Contrôle des fichiers existants

**PASS · Supports existants.** Les textes de narration des deux fiches concordent avec les transcriptions hors titre et les sous-titres après regroupement des lignes. Les 3 et 18 repères SRT et VTT concordent. Les 11 WAV correspondent aux empreintes et durées prévues, soit 9,25 et 53,5 secondes cumulées. FFmpeg 9.0.2 a décodé intégralement les films de 15 et 66 secondes. Le journal de synthèse initial du second film recense sept segments. Le [script du récapitulatif][recap] assemble séparément trois extraits en un huitième fichier, `voice8.wav`, recensé dans [la fiche du film][manifest].

[recap]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/build_recap.py
[form]: ../experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/booking.html
[book]: ../experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/capture-events.json
[tb]: ../experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/transcript.txt
[sb]: ../experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/captions.srt
[lb]: ../experiments/2026-11-23-macbook-pro/ff04-room-booking-film-v2/LISTENING-2026-12-26.md
[modal]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/modales.html
[events]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/capture-events.json
[tm]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/transcript.txt
[sm]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/captions.srt
[lm]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/LISTENING-2026-11-25.md
[manifest]: ../experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/provenance-manifest.json
[i7]: https://github.com/Alexmacapple/frameforge/issues/7
[i36]: https://github.com/Alexmacapple/frameforge/issues/36
[i101]: https://github.com/Alexmacapple/frameforge/issues/101
[i125]: https://github.com/Alexmacapple/frameforge/issues/125
