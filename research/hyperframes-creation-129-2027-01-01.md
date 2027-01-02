# HyperFrames : création et montage par commandes sur un film neuf

[Étude nº 129](https://github.com/Alexmacapple/frameforge/issues/129) · 1er janvier 2027 · Mac Studio · rapport corrigé le même jour après deux relectures indépendantes

**Verdict d'étape proposé : WATCH, inchangé.** Rester sur HyperFrames 0.8.33. Aucune contrainte créative que cette version ne saurait satisfaire n'est démontrée. Il lui manque, d'après le relevé du 1er janvier, la commande `timeline`. Un montage y reste possible en écrivant la composition. Le gain de cette commande pour Alex n'est pas mesuré.

**Ce qui change après relecture.** Le protocole n'est plus dit « prêt » : il est rédigé, mais huit conditions restent à lever. L'espace disque n'est plus un blocage établi.

Les essais T1, T2 et T3 sont **BLOCKED** pour l'exécution et **UNVERIFIED** pour les résultats. Le film n'est pas choisi, l'installation n'est pas autorisée et #126 passe avant.

La version 0.10.84 n'a été ni installée ni exécutée. Ce que ce rapport en dit vient de son journal et de sa documentation.

**Renvois.** Les renvois fichier et ligne valent pour la révision `b97335c`, dont le code est identique à `0cf112d`. Pour les relire : `git show b97335c:<chemin>`.

## Sources et chemins abrégés

- **Atelier** : `experiments/2026-11-23-macbook-pro/`.
- **Chaîne** : `film-chain/` dans l'Atelier. Un fichier Python cité sans dossier s'y trouve.
- **Enveloppe** : `ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py` dans l'Atelier.
- **Film 59** : `ff59-film-fenetres-modales-recap/` dans l'Atelier.
- **Moteur 0.8.33** : paquet lu le 1er janvier 2027 dans le cache npm du poste, `dist/cli.js`. Il n'y est plus (section suivante).
- **Journal** : `docs/changelog.mdx` au tag `v0.10.84`, commit `4dd2af4ff563dc07decdb00600a71f67bc340331`, SHA-256 `4f0a2974c13a7a4a1e101da01a6de63fdaf87de0c97352ecedecb3e4ddcca490`.
- **Doc CLI** : `docs/packages/cli.mdx` au même tag, SHA-256 `99e96a53894fc5a56fac2cb9b3874e461c7a1a7641e9724fa2b8a65765d18931`.

Les deux documents amont ont été lus par `gh api`, sans installation. Leurs empreintes ont été recalculées pendant la correction et concordent. Leur rattachement au commit n'a pas été revérifié en ligne.

## Ce qui est rejouable et ce qui ne l'est plus

Le paquet 0.8.33 n'est plus dans le cache npm du Mac Studio. Commande rejouée le 1er janvier 2027, dans un dossier vide :

```bash
npx --offline hyperframes@0.8.33 --version
```

Résultat : `npm error code ENOTCACHED`, code 1. La cause de cette disparition n'a pas été cherchée.

Deux conséquences :

- Toute affirmation tirée d'une commande ou du code du Moteur porte ici la mention « relevé le 1er janvier 2027, non rejoué depuis », c'est-à-dire pas dans cette étude.
- L'Enveloppe lance le moteur hors ligne (lignes 38 à 45). Tant que le paquet manque, un rendu gardé ou un témoin devrait échouer sur ce Mac. C'est une déduction. Le témoin répond alors `report_unreadable`, sans nommer le paquet absent (`composition_check.py:80-91`). Le remède, qui demande le réseau, est décrit dans `README.md:281` de la Chaîne.

## Référence effective

Relevé du 1er janvier 2027 vers 14 h, sur le Mac Studio.

| Élément | Valeur | Source ou statut |
|---|---|---|
| Version gardée | HyperFrames 0.8.33 | Enveloppe, ligne 44 |
| Commit du tag 0.8.33 | `6e3308be4f2ab886597fcee7c5896a5f842ec4b6` | `research/hyperframes-qualification-2026-12-04.md:20`, non revérifié en ligne |
| Empreinte du paquet sur ce Mac | inconnue | UNVERIFIED, paquet absent du cache npm |
| Machine | Mac Studio, Apple M1 Ultra, 20 cœurs, 64 Gio de mémoire | `sysctl` |
| Système | macOS 27.2.1, build 26B131, arm64 | `sw_vers`, `uname -m` |
| Node et npm | 26.15.1 et 11.21.3 | `node -v`, `npm -v` |
| FFmpeg | 9.0.2 | `ffmpeg -version` |
| Python | 3.12.14 | `python3 -V` |
| Chromium présents | `chrome-headless-shell` 152.0.7977.30 et 158.0.8127.107 dans le cache HyperFrames | liste du dossier de cache |
| Chromium réellement lancé par 0.8.33 | inconnu aujourd'hui | UNVERIFIED |
| Espace libre | 33,2 Gio à 14 h 11 | `df -k ~` |

L'équipement initial du Studio, le 26 novembre, utilisait Node 24.22.1 et Chromium 152.0.7977.30 (`REPRISE.md:124`). Node a changé depuis. Le MacBook Pro n'a pas été relevé.

### Relectures demandées par l'issue

| Source | Ce qui a été lu pour la correction |
|---|---|
| `AGENTS.md`, `INTENT.md` | lus en entier |
| `SPEC.md` | parcouru : chaîne, précisions éditoriales, décisions D1 à D16 |
| `PLAN.md` | première partie seulement : phases 0 à 3 et portes de décision |
| #87 | rapport local du 4 décembre et décision notée dans `REPRISE.md:46` |
| #67 | première partie de `research/recette-reproductibilite-hyperframes-67.md` |
| #10 | mentions dans les rapports locaux seulement |
| #106 | `research/grammaire-editoriale-etude-106-2026-12-26.md`, lignes 105 à 130 |
| #123, #124, #125, #127 | passages utiles des rapports locaux |
| #128 | rapport entier à `b97335c` ; passages sur le témoin et le cache npm de sa version corrigée, `c8eca68` |
| #126 | état noté dans `REPRISE.md` ; deux commits sont arrivés ensuite, `ecebd9b` et `3adecdc`, non relus ici |

**UNVERIFIED** : les commentaires publiés sur GitHub pour ces issues n'ont pas été relus pendant la correction.

## Ce que 0.8.33 sait déjà faire

### Montage

- **Montage par fichier : démontré.** Les attributs de la composition règlent le début, la durée et le point d'entrée d'un média (`dist/docs/data-attributes.md` du paquet, relevé le 1er janvier 2027, non rejoué depuis). L'étude #124 a rendu avec 0.8.33 une composition où la même source est coupée en deux plans (`research/rejeu-coupe-124-2026-12-30.md:20-21`). Le moteur n'impose donc pas une capture continue.
- **Limite de cette coupe.** Sur la mire de #124, sans parole, les deux impulsions d'un WebM sortent de 0.8.33 avec environ 20 ms d'avance. Avec une lacune audio à la coupe, la seconde a environ 320 ms d'avance. Avec une piste WAV séparée, les deux tombent juste (`research/audio-transitions-124-2026-12-30.md`, tableau « Mesures »).
- **Pas de commande `timeline`.** `timeline <dossier> --json` répond `Unknown command timeline`, code 1 (relevé le 1er janvier 2027, non rejoué depuis). Ce refus établit l'absence de cette commande, pas celle de tout montage piloté par commandes. Il concorde avec le Journal, qui annonce la commande en 0.8.51.
- **Inventaire partiel.** Sur le Film 59, `compositions --json` donne deux compositions : `main`, 66 s et 29 éléments, puis `insert`, 13,125 s, avec son fichier source. `info --json` donne des comptes par type. Aucune des deux commandes ne liste chaque clip avec ses temps (relevé le 1er janvier 2027, non rejoué depuis). Les durées et les 29 éléments ont été retrouvés sans le moteur, par lecture de `index.html`.

### Aperçu

- `snapshot --at`, `check --at` et `render --composition` couvrent des instants choisis ou une sous-composition (relevé le 1er janvier 2027, non rejoué depuis).
- `render --start=1 --end=2` répond `Unknown flag: --start`, code 1 (même relevé). Le détail est dans le [rapport #128](apercu-progression-128-2027-01-01.md).

### Animation

- Le moteur pilote une timeline GSAP, ou tout objet de `window.__timelines` capable de se positionner. Le schéma animé du ticket 59 utilise cette seconde voie, sans GSAP (`ff59-insert-anime/REPORT.md:15` dans l'Atelier).
- Ce schéma est intégré au Film 59 (`REPORT.md:13-15` de ce film).
- La vitesse constante existe : `data-playback-rate` est présent dans le Moteur (relevé le 1er janvier 2027, non rejoué depuis).
- Aucune occurrence de `motion-blur` ni de `motionBlur`, et aucune rampe de vitesse, n'ont été trouvées dans le Moteur (même relevé, non rejoué depuis). Cela concorde avec le Journal, qui annonce le flou calculé par le moteur à partir de 0.8.45 et les rampes en 0.8.51.

## Limites de FrameForge, pas du moteur

Ces points comptent pour T1. Changer de moteur ne les corrigerait pas à lui seul.

- **Aucune coupe.** La capture est une seule vidéo lue en continu (`build_from_fiche.py:188-192`). Le dépôt le dit aussi : « n'a aucune fonction de coupe » (`research/synchronisation-et-lecteur-2026-12-26.md:17`).
- **Insert à une seule place.** Un film accepte un seul insert, après toutes les scènes filmées (`check_manifest.py:523-531`).
- **Durée du titre calculée.** Elle dépend du premier sous-titre, avec une fin au plus tôt à 1,4 s, sans champ direct (`build_from_fiche.py:48` et `131-134`).
- **Annulation.** Elle repose sur Git ou sur une copie du dossier.

**Conséquence vérifiée.** Une composition modifiée directement diverge de la fiche, et la Chaîne la refuse. Essai rejoué sur une copie temporaire du Film 59, sans le moteur, avec `build_from_fiche.py --check` :

| État de `index.html` | Réponse | Code |
|---|---|---|
| Intact | `{"status": "PASS", "stale": []}` | 0 |
| Titre porté de 1,2 à 2 s | `{"status": "FAIL", "stale": ["index.html"]}` | 1 |
| Insert déplacé de 52,875 à 32 s | `{"status": "FAIL", "stale": ["index.html"]}` | 1 |

Le garde refuse aussi, par lecture du code, une composition dont l'empreinte a changé (`film_guard.py:185-186`) ou qui ne sort pas de la fiche (`film_guard.py:210-214`).

Il ne suffit donc pas de reporter les changements dans la fiche : elle n'a pas de champ pour la coupe ni de champ direct pour la durée du titre, et elle refuse l'insert intermédiaire.

## Ce que l'amont annonce jusqu'à 0.10.84

Ces lignes décrivent des annonces, pas des résultats locaux.

### Commandes de montage, dans l'ordre

Le Journal n'annonce pas toutes les opérations d'un coup. La Doc CLI décrit l'état de 0.10.84. Elle ne prouve pas que chaque opération fonctionnait dès son annonce.

| Version | Annonce | Ligne du Journal |
|---|---|---|
| 0.8.51 | liste des pistes et des clips | 11909 |
| 0.8.58 | premières commandes d'édition, sans liste détaillée | 11734 et 11738 |
| 0.8.59 | édition de timeline par des agents | 11714 |
| 0.8.78 | commande `history` : lister, annuler, restaurer | 11243 |
| 0.8.144 | annulation d'un lot entier par son reçu | 9557 |
| 0.8.174 | correctif : supprimer une plage ne retire plus tout le clip | 8818 |
| 0.9.16 | le contrôle des chevauchements d'un lot porte sur son état final, pas sur chaque étape | 6515 |
| 0.10.76 | `trim --start` coupe dans le clip ; avant, il le déplaçait | 436 |
| 0.10.77 | déplacer, rogner, scinder et dupliquer un SVG temporisé | 411 |
| 0.10.82 | inventaire JSON des scènes liées, avec le fichier à modifier | 178 |

Une version intermédiaire ne peut donc pas remplacer 0.10.84 dans T1 sans vérifier ces correctifs.

**Ce qui intéresse le montage non visuel** (Doc CLI, lignes 2230 à 2303) : un plan sans écriture (`--plan`), une sortie JSON, des lots appliqués en entier ou pas du tout, une annulation par reçu et un refus sans écriture quand un déplacement chevauche un voisin.

**Ce que la documentation ne dit pas** dans cette section : si la suite du film avance après la suppression d'une plage, et ce qui se passe quand un identifiant est présent deux fois.

### Flou de mouvement : plusieurs mécanismes distincts

| Mécanisme | Version | Mise en œuvre | Source |
|---|---|---|---|
| Composant `motion-blur` | annoncé en 0.6.82, refondu en 0.8.45 | catalogue | Journal, ligne 17940, puis section « Catalog » de 0.8.45 |
| Échantillonnage au rendu | 0.8.45 | moteur, réglage `motionBlur` du rendu | Journal, lignes 12159 et 12160 |
| Flou à la capture | 0.8.185, puis rendus et Studio en 0.8.186 | moteur, attribut `data-motion-blur` de la composition | Journal, lignes 8520 et 8486 |

Le composant du catalogue est antérieur à 0.8.33 : un effet de flou n'est donc pas forcément hors de portée de la référence. Son emploi avec 0.8.33 n'a pas été essayé, et il faudrait le télécharger.

En 0.8.45, le mécanisme d'échantillonnage ne floutait pas le mouvement propre à une vidéo et refusait un rendu où le moteur injecte des images vidéo (Journal, ligne 12183). Les films de FrameForge reposent sur une capture vidéo : ce mécanisme pourrait donc ne pas leur convenir à cette version (déduction). Les limites en 0.10.84 sont UNVERIFIED.

### Autres apports candidats

| Apport | Appartenance | Version et ligne du Journal | Intérêt pour FrameForge, par lecture |
|---|---|---|---|
| Rendu d'une fenêtre de temps | CLI | 0.8.222, ligne 7213 ; étendu aux autres formats en 0.9.97, ligne 3845 | T2, voir #128 |
| Rampes de vitesse | moteur | 0.8.51, lignes 11904 et 11905 | T3, sur un plan non probant seulement |
| Fonds WebGPU | catalogue | 0.8.144, lignes 9577 à 9580 | aucun besoin identifié |
| Exemple 3D par lancer de rayons | catalogue | 0.9.16, ligne 6530 | aucun besoin identifié |
| Export du mixage audio seul | CLI | 0.10.49, ligne 1524 ; Doc CLI, lignes 961 à 965 | écoute rapide avant rendu, à essayer |
| Profil ProRes pour MOV | CLI | 0.8.210, ligne 7619 | aucun : le garde exige du H.264 (`film_guard.py:267-271`) |
| Sources HDR converties pour un format SDR | moteur | 0.8.210, ligne 7625 ; 0.9.17, ligne 6473 | aucun besoin identifié pour des captures d'écran |
| x264 plus rapide en qualité standard | moteur | 0.10.40, ligne 1940 | gain sur Apple Silicon UNVERIFIED |
| Débit GPU plus élevé sur macOS | moteur | 0.10.80, ligne 275 | aucun à ce jour : l'Enveloppe n'utilise pas `--gpu` |
| Reprise après incident | moteur | 0.10.82, lignes 124 et 125 | limité, voir ci-dessous |
| Capture BeginFrame plus régulière | moteur | 0.10.84, ligne 30 | non établi sur Mac, voir ci-dessous |
| Sous-titres qui se chevauchent | CLI, `check` | 0.10.82, ligne 165 | faible, voir ci-dessous |

- **Audio.** L'export du mixage ne remplace ni la synthèse Libra-TTS ni la mesure du MP4 livré, que `measure_audio.py` et `recette.py` font déjà avec FFmpeg. Il pourrait seulement avancer une écoute.
- **Reprise.** Deux mécanismes existent. Le moteur retente la partie touchée, d'après les lignes 124 et 125 du Journal. L'option `--resume` réutilise des segments, à condition de relancer depuis le même emplacement de projet (Doc CLI, lignes 2835 à 2850). L'Enveloppe rend dans une copie temporaire nouvelle à chaque fois (ligne 143) : `--resume` n'y servirait pas sans changement. C'est une déduction.
- **BeginFrame.** La Doc CLI décrit cette capture pour Linux et, sur option, pour Windows (lignes 2789 à 2803). Elle n'y cite pas macOS. Aucun bénéfice ne doit être attendu sur les deux Mac sans essai.
- **Sous-titres.** Le contrôle annoncé vise les mises en page `flex` et `grid`. Les sous-titres de la Chaîne sont en position absolue (`build_from_fiche.py:37-42`), et `check_manifest.py` refuse déjà deux sous-titres affichés en même temps. Les disparitions relèvent de #123.

### Points de vigilance

- **Isoler l'historique demande quatre précautions.** Fixer `HYPERFRAMES_HISTORY_ROOT` ne suffit pas : le marqueur de session reste dans le projet, et un serveur d'aperçu actif écrit dans son propre emplacement (Doc CLI, lignes 2341 à 2359). Pour un essai :
  1. travailler sur une copie jetable du projet ;
  2. fixer `HYPERFRAMES_HISTORY_ROOT` dans le dossier d'essai ;
  3. ne lancer aucun serveur d'aperçu ;
  4. fixer `HYPERFRAMES_NO_PREVIEW_DISCOVERY=1`.
- Isoler aussi le cache avec `HYPERFRAMES_CACHE_DIR` (Doc CLI, ligne 2969). L'efficacité de l'ensemble reste UNVERIFIED : comparer la liste des fichiers du dossier personnel avant et après.
- Le catalogue se télécharge. Il est exclu sans accord et examen des licences.
- L'accessibilité du Studio n'est pas établie. Aucun essai ne doit en dépendre.

## Risque principal : le bac à sable

Quatre faits à garder ensemble :

1. **0.10.10 échoue** sous le bac à sable réseau, avec `SIGTRAP`. Elle démarre si l'on désactive le bac à sable de Chrome (`research/hyperframes-qualification-2026-12-04.md:10-15`).
2. **0.10.79 échoue aussi** sous le profil du garde (`research/sous-titres-123-2026-12-30.md:41`).
3. **Le Journal annonce pourtant** le rendu dans un bac à sable macOS dès 0.8.169 (lignes 8948 et 8952). La version 0.9.41 annonce ensuite le maintien du bac à sable de Chrome pour les rendus locaux (ligne 5794).
4. **La référence n'est pas plus stricte.** D'après le rapport du 4 décembre, `HYPERFRAMES_CHROME_SANDBOX=0` « remet Chromium dans la configuration de 0.8.33 » (ligne 11). La protection réseau du garde s'applique dans les deux cas.

L'annonce amont ne suffit donc pas. Pour 0.10.84, la compatibilité est **UNVERIFIED**.

Règle retenue ici, conforme à l'issue : un démarrage ne compte que sous le profil exact du garde, sans désactiver le bac à sable de Chrome. Le quatrième fait montre que cette règle est plus exigeante que la référence actuelle. La changer relève d'Alex.

La décision #87 reste en vigueur : pas de migration, à rouvrir si un film neuf a besoin d'une fonction ou d'une correction absente de 0.8.33.

## Protocole rédigé, pas encore exécutable

### Conditions à lever

1. **Film** choisi et autorisé par Alex. Les identifiants, les temps et la table de contrôle en dépendent.
2. **Accord d'installation** de 0.10.84 en copie isolée. La version est datée du 31 décembre 2026 et npm impose ici trois jours d'ancienneté (`npm config get min-release-age` répond `3`).
3. **#126 terminé** : il touche la première référence et la synchronisation après coupe.
4. **Statut de T1 par rapport à la fiche** décidé par Alex. Voir « Compatibilité avec la fiche et le garde ».
5. **Démarrage de 0.10.84** sous le profil du garde.
6. **Espace disque** relevé à nouveau.
7. **Paquet 0.8.33** de nouveau dans le cache npm : sans lui, la Chaîne ne peut pas produire la référence.
8. **Comparateur T2** adapté à un extrait. `comparer_rendus.py` attend deux films complets accompagnés de leur fiche.

### Préparation commune

1. Figer le script, la fiche, les médias, les voix et leurs empreintes.
2. Installer 0.10.84 dans un dossier jetable, avec son propre verrou npm. Ne modifier ni `~/.npmrc` ni la version du garde.
3. Refaire le relevé « Référence effective », avec le Chromium réellement lancé par chaque version.
4. Appliquer les quatre précautions d'isolement de l'historique.
5. **Porte d'entrée** : lancer `check`, puis un rendu de 5 secondes, sous le profil exact du garde. En cas de `SIGTRAP`, conclure BLOCKED et arrêter la candidate. Aucun contournement.
6. Vérifier que chaque version rend le même film neuf de façon stable, par deux rendus chacune. Ne pas exiger des images identiques entre versions.

### T1 : montage non visuel

Trois demandes, écrites avant l'essai avec les identifiants et les temps exacts :

- couper une attente nommée, sans voix ni action probante, et l'annoncer dans le film, car `INTENT.md` exclut toute coupe silencieuse ;
- déplacer l'insert pédagogique entre deux scènes ;
- porter la durée du titre à une valeur donnée, puis annuler ce changement.

#### Compatibilité avec la fiche et le garde

La fiche ne permet ni la coupe ni l'insert intermédiaire. Elle ne change la durée du titre qu'en déplaçant le premier sous-titre, jamais indépendamment. L'essai se fait donc en deux temps :

1. **Édition, hors garde.** Chaque méthode modifie une copie de la composition générée. La référence 0.8.33 écrit les attributs dans le fichier. La candidate utilise `timeline`. Les deux rendus gardent le profil réseau du garde. Le résultat est un essai : ni témoin, ni film approuvable.
2. **Report dans la fiche.** Pour chaque demande, noter si la fiche sait l'exprimer, et le temps de report. Si elle ne le sait pas, noter « non intégrable » et ne pas modifier les contrôles pour la faire passer.

Un T1 réussi en édition ne livre donc pas à lui seul un film de la Chaîne. Alex doit dire si cela suffit, ou si la fiche doit évoluer d'abord.

L'ordre des deux méthodes est tiré au sort.

#### Relevé lisible avec VoiceOver

Une ligne de texte par clip, toujours dans le même ordre : identifiant, nature, début, fin, durée, piste, source. Aucun tableau ni dessin de barres. Ce modèle se produit déjà sans le moteur, à partir de la composition. Commande rejouée depuis le dépôt :

```bash
git show b97335c:experiments/2026-11-23-macbook-pro/ff59-film-fenetres-modales-recap/index.html | python3 -c '
import sys
from html.parser import HTMLParser
NATURES = {"video": "vidéo", "audio": "voix", "div": "texte"}
class Releve(HTMLParser):
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-start" not in a or a.get("id") == "root":
            return
        debut, duree = float(a["data-start"]), float(a["data-duration"])
        source = a.get("src") or a.get("data-composition-src") or "aucune"
        nature = "insert" if "data-composition-src" in a else NATURES[tag]
        nom, piste = a["id"], a["data-track-index"]
        print(f"{nom}, {nature}, de {debut:.3f} s à {debut + duree:.3f} s, durée {duree:.3f} s, piste {piste}, source {source}")
Releve().feed(sys.stdin.read())'
```

Elle écrit 29 lignes. Les quatre premières :

```text
form-capture, vidéo, de 0.000 s à 52.875 s, durée 52.875 s, piste 0, source capture.mp4
insert1, insert, de 52.875 s à 66.000 s, durée 13.125 s, piste 5, source compositions/recapitulatif.html
title, texte, de 0.200 s à 1.400 s, durée 1.200 s, piste 7, source aucune
voice1, voix, de 1.800 s à 8.950 s, durée 7.150 s, piste 1, source voice1.wav
```

Pour l'essai, ajouter la scène et les premiers mots du texte, et produire le même relevé depuis `timeline --json` pour la candidate. Le confort de lecture avec VoiceOver reste UNVERIFIED.

#### Cible ambiguë

1. Une demande qui peut désigner deux clips n'est pas exécutée.
2. L'agent répond par une question qui cite chaque candidat : identifiant, scène, début et premiers mots.
3. La personne choisit un identifiant. L'agent relit la demande complète avant d'écrire.
4. La clarification compte comme une intervention humaine, pas comme une erreur. Une écriture faite sans la demander est une erreur de ciblage.

#### Repères et transcription après édition

Le SRT, le VTT et la transcription sont générés par la Chaîne depuis la fiche. Rien dans la Doc CLI lue n'indique que `timeline` les mette à jour. Méthode :

1. Avant l'édition, écrire à la main la table des temps attendus. Pour une coupe de `a` à `b`, tout repère situé à partir de `b` avance de `b − a` ; les repères antérieurs ne bougent pas. Aucun repère ne doit tomber entre `a` et `b`.
2. Pour l'insert déplacé, calculer de la même façon le décalage des scènes placées après lui.
3. Appliquer la table aux copies du SRT et du VTT. Le texte ne change pas. La transcription garde les mêmes phrases ; leur ordre ne change que si l'insert déplacé porte une voix.
4. Comparer les repères obtenus à la table, puis au son décodé.

`comparer_rendus.py` ne peut pas servir seul ici. Si la durée diffère de plus de 0,08 s, ou si le nombre d'images ou les débuts de scène diffèrent, il ne compare plus ni les images ni le son, seulement les fichiers texte (lignes 149 à 213).

#### Critères

| Critère | Seuil |
|---|---|
| Bonne cible | 3 demandes sur 3, aucune erreur de clip |
| Position et durée | écart d'une image au plus, soit 1/30 s, environ 33,3 ms |
| Éléments hors demande | textes, sources et durées inchangés ; seuls les décalages de la table sont admis |
| Voix | aucun mot coupé, écart de synchronisation de 40 ms au plus |
| Repères et transcription | SRT et VTT conformes à la table, phrases inchangées |
| Annulation | fichiers identiques à l'octet à l'état précédent |
| Aide visuelle | aucune pour réussir de façon autonome |
| Gain utile | au moins 30 % de temps en moins sur la médiane de trois passages, sans erreur ajoutée |

Relever aussi le nombre de commandes, les interventions humaines et le temps de report dans la fiche.

#### Cas négatifs

Dans tous les cas, aucun fichier ne doit changer après un refus. La colonne de droite distingue ce que la documentation annonce de ce que FrameForge exige.

| Cas | Résultat exigé | Ce que dit la Doc CLI |
|---|---|---|
| Identifiant absent | refus | non précisé |
| Identifiant présent deux fois | refus ou question | non précisé |
| `-0.5` sur un clip qui commence à 3 s | accepté : le clip commence à 2,5 s | décalage relatif valide, lignes 2288 à 2291 |
| `-0.5` sur un clip qui commence à 0,2 s | refus : le début serait à −0,3 s | non précisé |
| Déplacement sur un voisin de la même piste | refus | refus, code 2, lignes 2302 et 2303 |
| Titre prolongé sur le premier sous-titre | refus par notre contrôle | non précisé ; les pistes sont différentes |
| Coupe dans une phrase | refus par notre contrôle | non précisé |
| Lot dont la dernière opération est incorrecte | refus du lot entier | « all or nothing », ligne 2278 |
| `history undo` après une modification extérieure | refus | refus, code 2, lignes 2363 à 2366 |
| `timeline undo` après une modification extérieure | refus | non précisé |

Le signe moins n'est donc pas une erreur en soi : il exprime un décalage. Seul un début obtenu avant zéro doit être refusé.

**Oracle indépendant.** Un script séparé lit les temps attendus dans la table préparée à la main. Il compare les images décodées, le son décodé et les sous-titres, sans lire le reçu ni le JSON de la commande testée.

### T2 : aperçu partiel

Suivre le [rapport #128](apercu-progression-128-2027-01-01.md) pour les protections, les refus et les mesures, et y reprendre les résultats sans refaire les essais. Ajouter seulement la comparaison entre versions :

- fenêtre de 5 à 10 secondes contenant la correction et ses raccords ;
- comparaison à la même plage du rendu complet de la même version. L'extrait commence à 0 (Doc CLI, ligne 2542) : l'instant du film vaut l'instant de l'extrait plus le début de la fenêtre ;
- même nombre d'images, écart temporel d'une image au plus et sous-titres identiques ;
- écart d'image de 16 sur 255 au plus, pour la pire case et la pire couleur d'une image réduite à 96 × 54 cases. Un détail plus petit qu'une case peut passer (`comparer_rendus.py:10-13`). Ce seuil reste à confirmer sur un extrait ;
- décalage du son de 40 ms au plus ;
- gain utile si le temps total baisse d'au moins 50 %, préparation comprise.

| Critère ajouté | Mesure | Seuil |
|---|---|---|
| Premier diagnostic utile | temps entre le lancement et le premier message qui nomme un défaut, ou qui déclare la fenêtre contrôlée ; cache froid, puis chaud | au plus la moitié du même délai par la voie complète, mesuré le même jour |
| Localisation avec VoiceOver | trois écarts placés exprès ; le rapport donne pour chacun la scène, l'instant du film, l'instant de l'extrait, la nature, la mesure et le seuil | Alex retrouve la scène et l'instant des trois, sans l'image |

« Rendu en cours » n'est pas un diagnostic utile. Le rapport #128 estime l'attente actuelle à environ 150 secondes pour 66 secondes de film : c'est une addition de relevés anciens, pas une référence mesurée.

**Aperçu présenté comme témoin.** Le refus n'est établi que si la durée s'écarte de plus de 0,08 s de celle de la fiche (`witness_reference.py:113-116`). L'étude #128 corrigée rapporte deux acceptations de fichiers synthétiques : 3,93 s pour 4 s attendues, et un brouillon très compressé de durée complète (`c8eca68`, lignes 68 à 78 de son rapport). La garantie de refus à l'entrée est donc en **FAIL**. Un vrai rendu `--quality draft` reste UNVERIFIED. « Un aperçu ne peut jamais devenir un témoin » est une exigence, pas un acquis.

**Cas négatifs.** Fin avant le début, fenêtre vide, temps hors du film, interruption, sortie existante, aperçu court présenté comme témoin, brouillon de durée complète présenté comme témoin.

### T3 : animation pédagogique

Produire un témoin avec 0.8.33. Ajouter ensuite deux nouveautés au plus, seulement si le script les justifie.

**Gestes probants.** Avant l'essai, lister les intervalles où l'on voit un geste ou son résultat. Dans ces intervalles : aucune rampe de vitesse, aucun flou, aucun élément posé par-dessus, aucune transition. Ailleurs, toute accélération est annoncée (`INTENT.md`, décisions sur la temporalité).

| Critère | Mesure | Seuil |
|---|---|---|
| Sens sans l'image | restitution par la personne qui écoute | les trois idées prévues |
| Sens avec l'image | même questionnaire | au moins égal au témoin |
| Lisibilité | `composition_check.py`, puis lecture des images | aucun débordement ; contraste accepté au seuil de l'outil, 3 pour 1, qui ne prouve pas une conformité RGAA |
| Information | retrait de la couleur, puis du mouvement | rien n'est perdu |
| Geste probant | images décodées des intervalles listés, comparées au témoin | 16 sur 255 au plus, mesuré comme en T2, même nombre d'images |
| Polices | familles déclarées, fichiers et licences listés ; rendu sous le profil réseau, cache de polices vide | aucune police téléchargée ni remplacée |
| Cohérence éditoriale | grille écrite avant l'essai : même vocabulaire, même habillage, même rythme que le reste du film, un mouvement par idée | aucun écart non justifié |
| Effets indésirables | question ouverte, puis liste : distraction, gêne, vertige, texte flou, clignotement | aucun signalement bloquant ; au plus trois flashs par seconde |
| Fabrication | temps de création, puis temps d'une retouche | 25 % de plus que le témoin au plus, pour chacun |
| Dépendances | inventaire des éléments ajoutés | aucun réseau, licence et provenance connues pour chacun |

Le contrôle des polices n'est pas théorique. 0.8.33 a déjà remplacé des polices par Inter et l'a téléchargée avant qu'une déclaration locale ne l'évite (`ff59-essai-motion-design/RAPPORT.md:37-40` dans l'Atelier).

**Oracle indépendant.** Une personne qui ignore quelle version est nouvelle compare les deux scènes avec la grille. Une seule personne ne permet pas de conclure pour un public.

**Cas négatifs.** Animation retirée, couleur retirée, son seul, effet appliqué sur un texte à lire, effet posé sur un geste probant, police absente. L'idée principale doit rester compréhensible et la preuve visible, sinon la variante est refusée.

### Mesures communes

- Temps de conception, de retouche et de rendu, relevés séparément.
- Nombre de commandes et d'interventions humaines ou visuelles.
- Mémoire et espace temporaire maximaux.
- Deux rendus par version, puis recette complète du film.
- VoiceOver, NVDA et écoute : essais humains, UNVERIFIED jusqu'à leur réalisation.

## Sujets à proposer à Alex

Les pages de démonstration du formulaire et de la réservation sont écrites pour le projet, sous licence MIT, avec des données fictives (`LOT-CONFIDENTIALITY-AND-RIGHTS-2026-11-23.md` dans l'Atelier, section « Droits »). Chaque film reste un brouillon local : sa diffusion demande un accord distinct (`PUBLICATION-POLICY.md`).

### Sujet A, recommandé : une erreur de champ qui s'entend

- **Durée visée** : 45 à 60 secondes.
- **Message** : une erreur doit être décrite et reliée à son champ.
- **Matériaux** : `form.html` dans `ff10-second-web-demo-transfer/form-pilot/`, et la scène originale proposée par `research/grammaire-editoriale-etude-106-2026-12-26.md:118-123`.
- **À préparer** : une variante de la page avec l'erreur non reliée, puis reliée. La page actuelle n'a pas d'attribut `aria-describedby`.
- **Intérêt pour les essais** : une attente à couper, un schéma cause-effet à déplacer et un titre à ajuster.
- **Contrainte non satisfaite par 0.8.33** : aucune démontrée pour l'animation. Le placement de l'insert au milieu est bloqué par la Chaîne, pas par le moteur.

### Sujet B : réserver une salle sans voir l'écran

- **Durée visée** : 60 à 75 secondes.
- **Message** : une bonne consigne donne le nom, le rôle, l'état et le résultat.
- **Matériaux** : `booking.html` dans `ff04-room-booking-film-v2/`, et les formulations de `research/consignes-sans-image-2026-12-30.md`, essai 1.
- **Intérêt pour les essais** : comparer une consigne visuelle et une consigne utilisable à l'écoute.
- **Contrainte non satisfaite par 0.8.33** : aucune démontrée.

### Sujet C : fermer une fenêtre et retrouver sa place

- **Durée visée** : 45 à 60 secondes.
- **Message** : après Échap, le focus revient au bouton de départ.
- **Matériaux** : `modales.html` dans `ff47-film-fenetres-modales/`, et l'essai 2 de la même étude sur les consignes.
- **Réserve** : deux films du dépôt traitent déjà des fenêtres modales. Ce sujet est le moins neuf.
- **Contrainte non satisfaite par 0.8.33** : aucune démontrée.

## Espace disque : un relevé à refaire

Ce n'est pas un blocage établi.

- **Premiers relevés.** La première version de ce rapport notait de 9,5 à 3,7 Gio libres le 1er janvier, avant 14 h. Aucune trace vérifiable n'en a été gardée.
- **Relevé de 14 h 11, le même jour.** `df -k ~` donne 34 840 836 Kio disponibles, soit 33,2 Gio. La valeur change d'une minute à l'autre.
- **Besoin estimé.** Pour une capture sur disque, le calcul du moteur conduit à environ 11,6 Gio libres pour 45 secondes, 17 Gio pour 66 secondes et 23,2 Gio pour 90 secondes. Le détail est dans le rapport #128. C'est une estimation théorique : le chemin de capture réel et l'occupation n'ont pas été observés.

À ce relevé, un rendu isolé passerait selon l'estimation. Plusieurs versions et rendus doivent coexister : refaire le relevé juste avant chaque essai et prévoir davantage.

## Décision par essai

| Essai | Exécution | Résultats | Décision d'étape |
|---|---|---|---|
| T1, montage | BLOCKED | UNVERIFIED | WATCH : commande `timeline` absente de 0.8.33, gain non mesuré |
| T2, aperçu | BLOCKED | UNVERIFIED | WATCH : voir #128, gain non mesuré |
| T3, animation | BLOCKED | UNVERIFIED | REUSE_EXISTING pour la capacité : 0.8.33 a déjà produit un schéma animé. Sa pertinence pour le film neuf est UNVERIFIED |

## Ce qui changerait le verdict

Ces orientations sont des hypothèses, pas des résultats.

- **Vers une qualification dans #87** : 0.10.84 démarre sous le profil exact du garde, T1 atteint ses seuils sur le film choisi et les protections restent intactes.
- **Vers EXTRACT_ONLY** : T1 montre qu'un plan sans écriture, des identifiants stables ou une annulation suffisent, et qu'ils peuvent être ajoutés à la fiche sans migrer.
- **Vers REUSE_EXISTING** : la fiche actuelle permet les retouches utiles avec un effort comparable.
- **Vers NO_CHANGE** : Alex n'a pas besoin de couper, déplacer ou annuler dans ses prochains films.

## Livrables de l'issue encore attendus

Ils dépendent du choix du film et des accords d'Alex. Aucun n'est commencé.

| Livrable | Statut |
|---|---|
| Film neuf choisi et autorisé, avec son script | BLOCKED, choix d'Alex |
| Comparaison avant et après | BLOCKED, film et installation |
| Tableau des mesures T1, T2 et T3 | BLOCKED, essais non exécutés |
| Matrice bénéfice, risque et effort | BLOCKED, aucun bénéfice mesuré |
| Revue humaine indépendante du film | BLOCKED, pas de film |

La qualification complète demandée par l'issue reste donc ouverte. Ce rapport n'en couvre que la partie documentaire.

## Ce qui reste non vérifié

- Tout comportement réel de 0.10.84, y compris l'isolement de son historique.
- Les sorties de 0.8.33 relevées le 1er janvier et non rejouées ici. Le chemin habituel de la Chaîne ne le permet plus hors ligne ; l'étude #128 corrigée signale une autre copie locale.
- Le Chromium réellement lancé par 0.8.33 avec Node 26.15.1.
- L'utilité du montage par commandes pour Alex, et la lecture du relevé avec VoiceOver.
- La compréhension des trois sujets par une personne qui les découvre.
- Les gains de temps, de mémoire et de qualité annoncés par l'amont.
- Le sort d'un vrai rendu `--quality draft` présenté comme témoin.
- Attendu : reproduction sur le MacBook Pro si le besoin est démontré, en séparant moteur, machine et système.
- Attendu : liste des tests de #126 à réutiliser, avec leurs résultats attendus, dont les repères sonores de chaque côté d'une coupe.
- Attendu : contre-essai de reprise et de retour à l'état initial après incident.
- Attendu : lecture des échecs de la recette complète sur un T1 hors garde.
- L'attribution de la voix `ff_siwis` en cas de diffusion, notée « non établie » dans le relevé de droits.

## Relecture indépendante

Deux relectures par Codex, le 1er janvier 2027. Verdict reçu : **FAIL** les deux fois. Le verdict global, WATCH, a été jugé défendable les deux fois.

Les points de la seconde relecture sont corrigés dans cette version, ou inscrits comme attendus dans la section précédente. Vérification de clôture par Codex, bornée à ces points : PASS, aucun point ouvert.
