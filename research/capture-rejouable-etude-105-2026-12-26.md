# Capture web rejouable : étude de shot-scraper, Playwright Presenter et TabRetake (ticket 105)

26 décembre 2026, Mac Studio, FrameForge à `90dce06f56fb51c5b100847c224c3dfd8112a21b`.

## Verdict : EXTRACT_ONLY

Une seule règle est à reprendre : **avant chaque geste, la cible doit être unique et porter le nom exact attendu ; sinon la prise s'arrête**. Aujourd'hui, l'aide commune aux quatre parties du film unique prend le premier élément visible dont le nom ressemble. Un essai local montre qu'elle clique alors sur le mauvais bouton sans rien dire.

Playwright, déjà utilisé, sait faire ce refus. Il n'y a donc ni dépendance, ni format de scénario, ni second moteur de capture à ajouter.

Le reste existe déjà dans FrameForge, ou contredit ses règles.

## Portée

- Lecture du code, de la documentation et des métadonnées des trois dépôts. Rien de ce qui en vient n'a été installé ni exécuté.
- Un essai local a été fait, avec Playwright seul et une page synthétique. Le ticket demandait une autorisation distincte, qui n'a pas été obtenue : la consigne donnée à l'agent permettait cet essai à tort. Aucun fichier du dépôt n'a été modifié. Il porte sur le choix de la cible, pas sur la vidéo.
- Le film de comparaison complet demandé par le ticket (formulaire DSFR, trois outils) n'a pas été tourné. Il est décrit plus bas.
- Les chemins de FrameForge sont donnés depuis `experiments/2026-11-23-macbook-pro/`, sauf mention contraire.

## Références figées

- **shot-scraper**, `simonw/shot-scraper`
  - Branche `main` lue : `f14311db6b2176f859205b4ff0adbf59f07bbc9f`, 7 décembre 2026.
  - Étiquette `1.12` : `760c11449fd3ceb2132ca1e67c70a53bde32b56b`. La branche lue a trois commits d'avance, dont le réglage de la cadence `fps`, absent de la version 1.12.
  - Licence : Apache-2.0, fichier `LICENSE` et métadonnée GitHub concordants.
- **Playwright Presenter**, `vitalets/playwright-presenter`
  - Branche principale lue : `959847c56260efba394052520d536ed365908d95`, 25 décembre 2026.
  - Étiquette `v0.2.0` : `a2cc30f3c2f9262df51e9fd8dc08c47fd9e33a2e`.
  - Licence : MIT. Projet créé le 1er décembre 2026.
- **TabRetake**, `gnawbit/tabretake`
  - Branche principale et étiquette `v0.7.4`, identiques : `42b59c24c45fe1d3cd650fa30de7a0548a9bae8f`, 23 décembre 2026.
  - Le paquet npm `@gnawbit/tabretake` 0.7.4 déclare le même commit et porte une attestation de provenance. L'attestation est présente ; sa signature n'a pas été vérifiée.
  - Licence : MIT. Projet créé le 4 novembre 2026.

## Comparaison, critère par critère

### Scénario déclaratif

- shot-scraper : fichier YAML au [schéma strict](https://github.com/simonw/shot-scraper/blob/f14311db6b2176f859205b4ff0adbf59f07bbc9f/shot_scraper/video.py#L20-L21), qui refuse tout champ inconnu.
- Playwright Presenter : script découpé en étapes, chacune avec un titre, une action et un contrôle ([scenario.ts](https://github.com/vitalets/playwright-presenter/blob/959847c56260efba394052520d536ed365908d95/src/scenario.ts#L20-L39)).
- TabRetake : fichier JSON validé par un schéma.
- FrameForge : fiche de production validée (`film-chain/check_manifest.py`) et script de capture propre à chaque film (`film-chain/capture_lib.cjs:157`). **Couvert.** Un troisième format ferait double emploi avec la fiche.

### Choix de la cible

- shot-scraper : sélecteurs CSS ou Playwright, passés à `page.locator()`. Playwright refuse alors plusieurs éléments. Aucun contrôle du nom exact n'est ajouté.
- Playwright Presenter : consigne « [exactement un élément visible](https://github.com/vitalets/playwright-presenter/blob/959847c56260efba394052520d536ed365908d95/skills/playwright-presenter/SKILL.md#L149) » par action. C'est une instruction donnée à l'agent, pas un contrôle du code relevé ici.
- TabRetake : le mode strict renvoie l'erreur [`TARGET_AMBIGUOUS`](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/scripts/lib/browser.mjs#L354-L358) et refuse les [sélecteurs par position](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/scripts/lib/story-preflight.mjs#L84-L91) avant de lancer le navigateur. Hors de ce mode, un [repli prend le premier élément](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/scripts/lib/browser.mjs#L464).
- FrameForge : **lacune**. `essai-builder-commun/film-unique-gestes.cjs:13` garde le premier élément visible ; la ligne 15 accepte par défaut un nom partiel pour les boutons. `.first()` apparaît dans 20 fichiers `.cjs` ; toutes ces occurrences ne visent pas forcément une cible de geste. Les champs exigent déjà le nom exact (ligne 14), et certains appels le demandent pour des boutons jumeaux.

### Action, résultat métier et qualité du rush

Ce sont trois constats distincts.

- **L'action a eu lieu.** Les trois outils savent le dire. FrameForge aussi, par le journal horodaté (`film-chain/capture_lib.cjs:128`).
- **Le résultat métier est là.** TabRetake l'écrit lui-même : [un clic réussi ne prouve pas que l'application a fini](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/references/story.md#L97). shot-scraper et TabRetake attendent un élément visible. Playwright Presenter exécute un contrôle écrit par l'auteur. FrameForge exige des observations (`film-chain/capture_lib.cjs:158-161`), puis compare valeur attendue et valeur observée (`film-chain/check_manifest.py:575-603`). **Couvert, et plus strict.**
- **Le rush est lisible.** Aucun des trois ne le prouve. FrameForge refuse un film noir, figé ou muet (`film-chain/content_check.py`) et garde la revue humaine à part. **Couvert dans ces limites.**

### Délais et attentes

- TabRetake : 20 secondes par défaut, puis [`STEP_TIMEOUT`](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/references/story.md#L96). Il vérifie aussi que la cible n'est pas couverte.
- FrameForge : `appear` relit la page à chaque image pour dater un résultat (`film-chain/capture_lib.cjs:146-152`). **Couvert.** En revanche, `clickHere` clique à des coordonnées (`film-chain/capture_lib.cjs:145`) et ne vérifie pas que la cible est découverte. Le résultat attendu rattrape l'erreur seulement s'il change.

### Horodatage

- shot-scraper et TabRetake : je n'y ai pas relevé de journal équivalent, destiné à prouver les gestes d'un film.
- Playwright Presenter : son journal d'actions porte sur la géométrie et le défilement.
- FrameForge : événements datés, contrôlés dans l'ordre et calés sur le sous-titre (`film-chain/check_manifest.py:550-573`). **Couvert, sans équivalent relevé en amont.**

### Curseur et annotations

- Les trois outils dessinent un curseur ou des mises en avant.
- FrameForge injecte son pointeur (`film-chain/capture_lib.cjs:22-62`). **Couvert.** Aucun besoin d'annotation n'est démontré.

### Reprise partielle

- shot-scraper : non relevée.
- TabRetake : une nouvelle prise rejoue le parcours entier. Seul le rendu peut être [refait sans rejouer les actions](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/SKILL.md#L24-L29).
- FrameForge : conserve la prise brute (`film-chain/capture_lib.cjs:189-193`), refuse d'écraser (`film-chain/capture_lib.cjs:77-91`) et remplace une scène d'un MP4 en contrôlant les images hors de la scène (`film-chain/retouche_locale.py`). **Couvert.** Reprendre un parcours web au milieu exigerait de restaurer l'état de l'application : aucun des outils étudiés n'apporte cela.

### Sorties et cadence

- shot-scraper : WebM, puis [MP4 par FFmpeg](https://github.com/simonw/shot-scraper/blob/f14311db6b2176f859205b4ff0adbf59f07bbc9f/shot_scraper/cli.py#L734-L742) ; [25 images par seconde par défaut](https://github.com/simonw/shot-scraper/blob/f14311db6b2176f859205b4ff0adbf59f07bbc9f/shot_scraper/video.py#L198).
- Playwright Presenter : le post-traitement [repère les plages fixes](https://github.com/vitalets/playwright-presenter/blob/959847c56260efba394052520d536ed365908d95/skills/playwright-presenter/scripts/post-process.mjs#L219-L236) pour les raccourcir. **À écarter** : FrameForge interdit les coupes silencieuses, et une plage fixe peut servir à lire.
- TabRetake : [30 images par seconde](https://github.com/gnawbit/tabretake/blob/42b59c24c45fe1d3cd650fa30de7a0548a9bae8f/scripts/render.mjs#L525), vidéo sans son.
- FrameForge : 30 images par seconde constantes (`film-chain/capture_lib.cjs:167-173`). **Couvert.** Une image GIF resterait une copie dérivée, jamais la source.

### Sécurité et maintenance

- Un scénario exécutable est du code. shot-scraper peut lancer [des commandes shell et du Python](https://github.com/simonw/shot-scraper/blob/f14311db6b2176f859205b4ff0adbf59f07bbc9f/shot_scraper/cli.py#L1730-L1755) depuis le YAML : un fichier reçu d'un tiers doit être relu comme un script.
- Playwright Presenter et TabRetake ont moins de deux mois. Leur stabilité dans le temps est inconnue.
- Chaque outil ajouterait ses versions de Playwright et de FFmpeg à suivre.

## Ce que l'essai local a montré

Page synthétique, Playwright 1.64.1, Chrome installé sur le Mac, 26 décembre 2026. Le but est de cliquer sur « Envoyer ». Le compteur est lu dans la page après le geste, sans passer par le localisateur.

- **Un seul bouton « Envoyer ».** Les deux méthodes envoient le formulaire.
- **« Envoyer une copie » placé avant « Envoyer ».** La méthode actuelle clique sur la copie, sans erreur. La méthode stricte clique sur « Envoyer ».
- **« Envoyer » renommé « Transmettre », copie toujours présente.** La méthode actuelle clique sur la copie, sans erreur. La méthode stricte refuse, par dépassement du délai.
- **Deux boutons « Envoyer ».** La méthode actuelle clique sur le premier, qui est ici le mauvais. La méthode stricte refuse et annonce deux éléments.

Les deux localisateurs comparés :

```js
// Actuel, équivalent à film-unique-gestes.cjs:13-15
page.getByRole('button', { name: 'Envoyer', exact: false }).filter({ visible: true }).first()
// Strict : Playwright refuse de lui-même zéro ou plusieurs éléments
page.getByRole('button', { name: 'Envoyer', exact: true }).filter({ visible: true })
```

L'essai prouve la faiblesse du motif. Il ne prouve pas qu'un film livré contient un mauvais clic : aucun n'a été rejoué.

## À extraire

**Règle : cible unique et exacte avant chaque geste.**

- Retirer `.first()` des aides qui choisissent une cible de geste, et demander le nom exact par défaut.
- Un nom partiel ou un choix par position reste possible, mais écrit et justifié dans le script du film.
- Le message d'erreur nomme le geste. L'idée vient de `step` dans Playwright Presenter ; aucune ligne n'est à copier.
- À appliquer aux prochaines captures. Ne pas modifier les scripts de films déjà figés par empreinte.

Aucune autre reprise n'est recommandée.

## Cas discriminant proposé

**Page témoin locale, sans réseau** : un formulaire DSFR avec un champ « Adresse électronique », un bouton « Envoyer une copie » et un bouton « Envoyer ».

1. Saisir une adresse incorrecte, envoyer, montrer l'erreur.
2. Corriger, envoyer, montrer la confirmation.

**Variantes**

- Mise en page changée, mêmes noms : la prise doit réussir.
- Bouton renommé : refus.
- Deux boutons de même nom : refus.
- Réponse plus lente que le délai : refus.
- Confirmation affichée mais envoi non enregistré : l'oracle doit dire échec.

**Oracle indépendant** : un petit serveur local écrit chaque envoi reçu dans un fichier. Un second programme, qui ne connaît ni le script de capture ni son journal, lit ce fichier. Il attend un seul envoi, avec l'adresse corrigée et le type « envoi ». Le texte affiché ne suffit pas.

**Critères**

- Les refus ne laissent aucun fichier livré, et la prise d'origine garde son empreinte.
- La version actuelle échoue sur les variantes ambiguës ; la version stricte les refuse.
- Une personne juge ensuite la lisibilité du rush. Ce jugement reste séparé du résultat métier.

Comparer aussi les trois outils n'a d'intérêt que si cette règle ne suffit pas.

## Limites et points UNVERIFIED

- **UNVERIFIED : rejeu réel des trois outils.** Aucun n'a été lancé. Leur temps de prise, leur taux d'échec et la qualité de leurs vidéos ne sont pas mesurés.
- **UNVERIFIED : cadence réellement obtenue en amont.** Les valeurs viennent du code, pas d'un fichier mesuré.
- **UNVERIFIED : effet sur les films existants.** Le nombre de gestes dont la cible était ambiguë n'a pas été relevé.
- **UNVERIFIED : cible couverte par un autre élément.** Le défaut est déduit du clic par coordonnées ; il n'a pas été reproduit.
- **UNVERIFIED : lecture avec VoiceOver** de ce rapport, demandée par le ticket.
- Contre-revue indépendante faite le 26 décembre 2026 par un second agent, en lecture seule : verdict confirmé, corrections demandées reportées dans ce document.
- Les tickets 2 et 3 ne sont pas rouverts.

## Sources

- Dépôts et fichiers liés ci-dessus, lus le 26 décembre 2026 aux commits indiqués, avec `gh api`, `git ls-remote` et un clone superficiel en lecture.
- Côté FrameForge : fichiers cités, à `90dce06`.
