# Claude Code `/eval-builder` : étude de l'issue 103

26 décembre 2026. `/eval-builder` n'a pas été lancé. Aucune évaluation distante n'a été faite.

## Verdict : WATCH

La commande existe et correspond au besoin : rejouer `/code-review` sur d'anciennes PR et mesurer l'effet d'un `REVIEW.md`. Mais aucune preuve n'est possible aujourd'hui : la commande est en bêta, et ni son exécution ni l'envoi de code au service ne sont autorisés. L'essai est BLOCKED et le gain UNVERIFIED.

FrameForge a six PR fautives bien attestées. Elles suffisent au petit essai de trois à cinq cas prévu par le ticket, mais pas aux 20 PR fautives, avec autant de saines, que la documentation conseille pour des scores stables.

Déclencheurs pour rouvrir, l'un ou l'autre :

- Alex autorise l'essai exploratoire (envoi de code, consommation, compte), de préférence après un défaut réel manqué par `/code-review` ;
- le dépôt atteint 20 PR fautives et autant de saines, et Alex autorise l'essai.

## Capacités réelles d'après les sources primaires

Sources : note de version 2.1.347, commit `cc4456619c7e1019f5005a626481190c1b72a85d`, et documentation officielle lue le 26 décembre 2026 (liens en fin de document).

### Ce que fait la commande

- Elle cherche dans l'historique Git des PR qui ont **introduit** un défaut corrigé plus tard. Elle ajoute des PR saines comparables.
- Le premier jeu contient jusqu'à trois PR fautives. L'utilisateur confirme chaque cas.
- Le jeu est enregistré dans `.claude/code-review/eval/`.
- Chaque PR est revue trois fois par défaut, à l'effort `high`, dans son état au moment de la fusion.
- **Rappel** : un défaut compte comme vu si plus de la moitié des revues le classent « important ».
- **Bruit** : nombre moyen de commentaires par revue de PR saine.
- À partir de 20 PR fautives, un tiers environ du jeu est réservé à la vérification finale.
- Après un changement de `REVIEW.md`, elle dit si l'écart dépasse le hasard. La documentation conseille deux passages identiques avant toute modification.
- Elle teste aussi un classificateur Claude Approvals, hors sujet ici.

### Ce qu'elle ne fait pas

- Elle n'évalue pas le service Code Review de GitHub, qui peut donner d'autres résultats.
- Elle n'évalue pas une skill quelconque. `/code-review` lit pourtant `CLAUDE.md`, ou `AGENTS.md` en son absence : ce fichier influence les deux conditions.
- Aucune garantie de déterminisme : la documentation parle de scores qui varient entre passages identiques.
- Aucune prise en charge annoncée des commits hors PR.

### Conditions d'accès

- Bêta publique. Abonnement Claude requis ; une clé d'API n'est pas acceptée.
- Télémétrie active obligatoire. `DISABLE_TELEMETRY` et `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` désactivent la commande.
- Clone complet, avec des corrections dans l'historique.
- Modèle de session autre que Claude Opus 5.
- Version minimale : 2.1.346 selon la documentation, annonce dans la note 2.1.347. Version installée ici : 2.1.358 (`claude --version`).
- `eval-builder` figure dans la liste des skills de la présente session. Son bon fonctionnement n'a pas été testé.

## Présence d'un `REVIEW.md`

- **À la racine : absent.** Il n'y a donc aucune règle réservée à la revue. En l'absence de `CLAUDE.md`, Claude Code lit toutefois `AGENTS.md`, qui demande déjà de distinguer PASS, FAIL et UNVERIFIED.
- **Un homonyme existe** : `experiments/2026-11-23-macbook-pro/perceptual-review-packet/REVIEW.md`, ajouté par `807b6494f9e19b3656992fc20cb53666f4b11ec9`. C'est un dossier de revue perceptive d'une vidéo, pas une configuration.
- **Risque de confusion, faible.** Depuis la version 2.1.334, `/code-review` suit aussi les `REVIEW.md` de sous-dossier pour les changements situés dessous. Ce dossier vidéo serait donc lu comme une consigne si une PR touchait `perceptual-review-packet/`. Le renommer suffirait. Ce n'est pas fait ici.
- `AGENTS.md` existe à la racine. Il n'y a ni `CLAUDE.md` suivi, ni dossier `.claude/`.
- `main` n'est pas protégée (réponse `false` de l'API GitHub). Cela limite les effets d'un `REVIEW.md` dans le service géré, pas dans la commande locale.

## PR historiques exploitables

Le bon cas est la PR qui a introduit le défaut, pas celle qui l'a corrigé. États et SHA lus par `gh pr list` et `gh pr view`. L'introduction est vérifiée dans le code des commits cités.

### Défauts attestés

1. **PR 16, empreinte liée à la version de FFmpeg.**
   - Fusion : `9e8236ab8552b044797e7b1901e77ab4a46c3967`. Base : `ecb1f232860b13858197e26817582e130d304195`.
   - Défaut : `packets_hash` calcule l'empreinte de toute la sortie `framemd5`, y compris la ligne qui nomme FFmpeg. Un film intact est refusé après une mise à jour.
   - Correction : PR 74, `fa48ae18c70949b00e2229851aa752183cc8ab69`.
2. **PR 24, arrêt de rendu incomplet.**
   - Fusion : `40bb70c09881824c65d0b6477a4ec8d0978cd02c`. Base : `71cf71af3349cf622899dc017b313b9bcd50e404`.
   - Défaut : les processus sont suivis par parenté. Un processus lancé pendant l'arrêt peut survivre.
   - Correction : PR 29, `2bf877e4465e8d09ace4e6d22b160993c818fc5c`, constats r1-z03-001 et r1-z02-003.
3. **PR 25, film rattaché à de mauvaises entrées.**
   - Fusion : `83688e31ab67c21c6ed5f57e8b1a2507016977f6`. Base : `40bb70c09881824c65d0b6477a4ec8d0978cd02c`.
   - Défaut : `repin.py --record-output` inscrit l'empreinte des entrées actuelles, pas celles du rendu. Une voix modifiée après le rendu passe.
   - Correction : PR 29, constat r1-z01-001, reproduit avant correction.
4. **PR 29, reçu écrit à travers un lien.**
   - Fusion : `2bf877e4465e8d09ace4e6d22b160993c818fc5c`. Base : `890efab4b1253c5e127c1f22d08a42dc1c800ea5`.
   - Défaut : `write_receipt` passe par un nom prévisible en `.partial`. Un lien posé à ce nom fait remplacer le film par le texte du reçu, avec un PASS.
   - Correction : PR 53, `f0e6c4480d04a9f0e1508e75272eabe6b5a68944`, constat 1.
5. **PR 29, second défaut : entrée écrasée par un nom équivalent.**
   - Défaut : `unsafe_targets` compare les noms comme des textes. `./booking.html` écrase `booking.html`.
   - Correction : PR 33, `c4abaea15bae5e66beb35025fcb6f61ec34cd043`, constat 1.
6. **PR 58, témoin irrégulier et écritures tronquées.**
   - Fusion : `acb5742455ee41892464aa1abde0f20d65ea270e`. Base : `f6dea87c448f0c74b12094d73f54512266850c7f`.
   - Défauts : la cadence du témoin n'est contrôlée qu'en moyenne ; la fiche et la référence sont réécrites en place.
   - Correction : PR 94, `0098b24445a492c3b218a42a3350a96ce1981495`.
   - Le témoin muet accepté, corrigé par la PR 79 (`5c23590383fdad30c1142b38dde1557596a7ded6`), est un contrôle absent plutôt qu'une régression.
7. **PR 86, modification signalée UNVERIFIED au lieu de FAIL.**
   - Fusion : `1eaa986a8d280407eded6d30f095fa8a620ac425`. Base : `39ccf8bac090a0ee145dd3e8b8aad722ae8b051f`.
   - Défaut : si `inputs_sha256` est vide, l'empreinte de la fiche relue n'est pas comparée.
   - Correction : PR 92, `9682fc611684454b65e3d8a1f5b0fbf81bc1c0eb`.

Soit sept défauts dans six PR distinctes : 16, 24, 25, 29, 58 et 86.

### Témoins sans défaut connu

« Sans défaut connu » n'est pas « prouvé sans défaut ».

- **PR 82**, `measure_audio.py` : `d3a64015ced9c1c3aca435dc92223d62a317fd80`. Fichier inchangé depuis.
- **PR 71**, `composition_check.py` : `3126a3e447b59a97c3e58e743a4b3fb849948cf6`. Fichier inchangé depuis.
- **PR 90**, `retouche_locale.py` : `1513f626e4aea38ff5855134b3501c9e77887508`. Fichier inchangé depuis.
- **PR 66**, rendu sans réseau : `a0c6541b445945585d3a5e8b7260360477a3859c`. Réserve : elle touche `witness_reference.py`, modifié plus tard.

### Cas du ticket non rattachables

- **Film de 0,5 s et cadence non contrôlée** : aucun rattachement à une PR trouvé. Le garde commun vient d'un commit direct, `eb11cab64f2cbb43ad7c138a4152af7d21df8c2e`.
- **Pixels pris pour un geste réussi** : c'est une limite d'interprétation écrite dans un rapport, pas un défaut de code.
- **Les défauts de l'issue 15 corrigés par les PR 16, 17, 19, 20 et 21** : ils étaient déjà dans des commits directs, sans PR d'introduction. Inutilisables ici.

## Protocole prêt à lancer

Préalable : accord explicite d'Alex sur l'envoi de code, la consommation et le compte utilisé.

1. **Isoler.** Faire un clone complet et neuf du dépôt public dans un dossier jetable. Les médias non versionnés restent ainsi hors de portée.
2. **Figer.** Noter le SHA de `main`, la version de Claude Code, le modèle et l'effort. Couper les mises à jour automatiques.
3. **Vérifier l'accès.** Contrôler l'abonnement, l'absence de clé d'API, la télémétrie et le réglage d'entraînement du compte.
4. **Choisir les cas.** Fautives : PR 16, 25 et 58. Saines : PR 82, 71 et 90. Garder la PR 29 hors du jeu : elle sert de cas réservé.
5. **Écrire l'oracle avant tout passage.** Pour chaque défaut : fichier, fonction, scénario d'échec. Le garder hors du clone, car les corrections et leurs messages sont des indices.
6. **Condition A.** Aucun `REVIEW.md` ; `AGENTS.md` identique dans A et B. Deux passages identiques, pour mesurer la variation.
7. **Condition B.** Un `REVIEW.md` à la racine du clone, avec une seule règle. Un passage, même modèle, même jeu.
8. **Contrôler le chargement.** Demander à la commande quelles instructions ont été lues. Vérifier que le fichier est lu depuis le clone, et non depuis la branche par défaut d'`origin`. Sans réponse vérifiable, arrêter.
9. **Cas réservé.** Rejouer la PR 29 sous A et B.
10. **Relire chaque résultat à la main** contre l'oracle. Compter vus, manqués et fausses alertes.

Règle B proposée, à tester et non à adopter :

> Pour un garde ou un contrôle, signaler comme important tout chemin où une preuve absente, non mesurée ou calculée après coup conduit à PASS. Citer le fichier et la ligne.

Volume : 6 PR × 3 revues = 18 revues par passage, soit 54 pour deux passages A et un passage B. Le cas réservé ajoute 6 revues. Total : 60 revues, hors construction du jeu. Le coût réel est inconnu ; la commande annonce une limite avant chaque passage.

Critères d'arrêt :

- **Continuer** : B voit un défaut de plus dans au moins deux revues sur trois, y compris sur le cas réservé, sans bruit supplémentaire.
- **Arrêter, NO_CHANGE** : l'écart entre A et B ne dépasse pas l'écart entre les deux passages A.
- Avec trois cas fautifs, même un bon résultat reste exploratoire. Il ne justifie pas une intégration.

## Recouvrement avec l'existant

- Les défauts ci-dessus ont été trouvés par des revues adverses avec reproduction (PR 29, 33, 53), puis fixés par des tests.
- `mutation_check.py` vérifie que retirer un refus fait échouer un test.
- `/eval-builder` mesurerait autre chose : la capacité d'un relecteur IA à voir un défaut nouveau. Il ne remplace ni un test, ni FFmpeg, ni une écoute.

## Flux de données vers le service

- **Envoyé** : les prompts et les sorties du modèle. Pour une revue, cela comprend le diff, le code lu autour et les résultats de commandes. Transport chiffré en TLS 1.2 ou plus.
- **Exécution** : `/code-review` tourne dans la session locale. Le modèle est distant. `ultra` est une autre commande, qui tourne dans le cloud : ne pas l'employer.
- **Télémétrie** : obligatoire pour cette commande. Selon la documentation, les métriques ne contiennent ni code, ni prompt, ni chemin.
- **Conservation, compte personnel** : 30 jours si l'usage pour l'entraînement est refusé, 5 ans s'il est accepté.
- **Conservation, compte commercial** : 30 jours en standard, sans entraînement par défaut.
- **Copie locale** : transcriptions en clair sous `~/.claude/projects/`, 30 jours par défaut.
- **Sensibilité** : le dépôt est public, donc le code versionné l'est déjà. Le risque porte sur les fichiers locaux non versionnés, d'où le clone neuf.

## Limites et UNVERIFIED

- UNVERIFIED : type d'abonnement, réglage d'entraînement et télémétrie du compte d'Alex. Seules les variables du shell ont été regardées : aucune ne coupe la télémétrie. Les réglages de `~/.claude` n'ont pas été lus.
- UNVERIFIED : coût, durée et fonctionnement réels sur ce dépôt.
- UNVERIFIED : contenu exact des requêtes de `/eval-builder`. La documentation ne donne pas de flux propre à cette commande ; la liste ci-dessus est celle de Claude Code en général.
- UNVERIFIED : absence de défaut dans les quatre PR témoins.
- Contre-revue indépendante faite le 26 décembre 2026 par un second agent, en lecture seule : verdict confirmé, corrections demandées reportées dans ce document.
- Les défauts sont repris des PR de correction et du code. Ils n'ont pas été rejoués pour cette étude.

## Sources

- <https://github.com/anthropics/claude-code/releases/tag/v2.1.347>
- <https://code.claude.com/docs/en/eval-builder>
- <https://code.claude.com/docs/en/code-review-local>
- <https://code.claude.com/docs/en/code-review-customize>
- <https://code.claude.com/docs/en/data-usage>
