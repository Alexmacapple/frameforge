# Coupes audio, protection des sources et transitions

[Étude nº 124](https://github.com/Alexmacapple/frameforge/issues/124) du 30 décembre 2026 sur la [révision de départ](https://github.com/Alexmacapple/frameforge/tree/0dc827e7fac8b396f4200beda866e168f4b50802). Les numéros d’images commencent à zéro. Les instants sont exprimés depuis le début du film.

## Décisions

1. **C1 · Renforcer la vérification après une coupe.** L’éclair de la seconde scène est à 2,500 s. Si des paquets manquent au point de coupe, le son arrive à 2,180 s avec le moteur actuel et à 2,187 s avec le candidat. Vérifier deux repères synchronisés, un de chaque côté de la coupe, même pour une scène dont la modification est autorisée.
2. **C2 · Réutiliser la protection existante.** Les trois tentatives d’écrire sur la piste WAV sont refusées par le garde avant tout rendu. Les deux commandes de la version candidate testées sur des vidéos sonores refusent également les collisions.
3. **C3 · Retenir le refus explicite d’une couche perdue.** Avec le chemin de composition forcé, le moteur actuel livre un fondu dont la couche cyan manque à 1,500 s. La version candidate nomme la scène et l’image et s’arrête. Garder une comparaison visuelle indépendante, notamment si l’élément manque déjà dans la composition.

Ces propositions se limitent à la qualification. Aucun changement de moteur, de garde ou de film approuvé. Seuls des médias synthétiques et des copies jetables ont été utilisés. Aucun essai humain, aucune validation VoiceOver, aucune autorisation de diffusion.

## Contrôles déjà disponibles

- [Nº 6, narration et gestes](https://github.com/Alexmacapple/frameforge/issues/6) et [nº 8, recette audiovisuelle](https://github.com/Alexmacapple/frameforge/issues/8) — les repères déclarés, les durées, le décodage et la comparaison de la narration contrôlent des propriétés différentes. Un fichier décodable peut contenir un son au mauvais instant.
- [Nº 10, reproductibilité](https://github.com/Alexmacapple/frameforge/issues/10) — [la comparaison des rendus](../experiments/2026-11-23-macbook-pro/film-chain/comparer_rendus.py) localise les écarts d’une scène inchangée. Une référence altérée dès sa création limite ce contrôle.
- [Nº 11, montage de rushes](https://github.com/Alexmacapple/frameforge/issues/11) — la démarche reprend le principe des mires hors navigateur du [pilote synthétique](../experiments/2026-11-23-macbook-pro/ff11-two-rushes-no-browser/REPORT.md). La décision de ne pas traiter de rushes réels reste en vigueur.
- [Nº 68, outils FFmpeg](https://github.com/Alexmacapple/frameforge/issues/68) — les protections des écritures et de la cadence sont déjà présentes. [L’étude des mutations nº 104](mutations-gardes-etude-104-2026-12-26.md) et [celle des captures nº 101](snapshot-elements-etude-101-2026-12-26.md) restent closes.

## Conditions communes

Mac Studio arm64 sous macOS 27.2.1, Node 26.15.1, npm 11.21.3, Python 3.12.14, NumPy 2.4.4 et FFmpeg 9.0.2. Les deux versions npm sous licence Apache-2.0 ont été préparées dans deux dossiers isolés. Les [notes amont](https://github.com/heygen-com/hyperframes/releases/tag/v0.10.79) distinguent le défaut de coupe encore connu des deux protections ajoutées. Les rendus ont été effectués sur des mires isolées. Les profils d’exécution des outils en ligne de commande et le contrôle de dépôt sont décrits séparément. Chaque essai dispose de sa propre référence et de ses propres seuils. Un contrôle absent est signalé comme non vérifié.

Depuis la racine du dépôt, ces commandes préparent les outils de reproduction en dehors du projet. Les extraits de commande utilisent Bash.

```bash
export CHAIN="$PWD/experiments/2026-11-23-macbook-pro/film-chain"
export HYPERFRAMES_NO_TELEMETRY=1
export ATELIER="$(mktemp -d)"
cd "$ATELIER"
for v in 0.8.33 0.10.79; do
  mkdir "$v"
  (cd "$v" && echo '{"name":"essai-frameforge","private":true}' >package.json &&
   npm install --no-audit --no-fund --save-exact --ignore-scripts "hyperframes@$v" &&
   ./node_modules/.bin/hyperframes --version)
done
```

Versions affichées dans les deux dossiers respectifs.

```text
0.8.33
0.10.79
```

## C1 — Le son arrive trop tôt après une coupe dans une lacune audio

**FAIL sur les deux moteurs.** Un éclair est attendu à 2,500 s. Quand la coupe tombe dans un trou de 600 ms entre deux paquets audio, le signal sonore correspondant arrive environ 320 ms trop tôt sur 0.8.33 et 313 ms trop tôt sur 0.10.79. Les deux MP4 durent pourtant quatre secondes et leurs horodatages de sortie sont réguliers.

### Ce que corrige la version candidate

La [PR amont nº 11059](https://github.com/heygen-com/hyperframes/pull/11059), intégrée au [commit 6632a849](https://github.com/heygen-com/hyperframes/commit/6632a8495a361587704be29dda11f400d619c904), améliore la coupe d’un WebM à une image clé. La [contre-revue amont](https://github.com/heygen-com/hyperframes/pull/11059#pullrequestreview-6519169107) distingue le cas où les paquets audio manquent. La [version 0.10.79](https://github.com/heygen-com/hyperframes/releases/tag/v0.10.79) le signale encore. Notre essai confirme cette distinction.

### Montage, critères initiaux et témoin supplémentaire

Une source WebM de 8 s, 320 × 180 pixels, VP9 et Opus à 48 kHz, contient deux éclairs blancs de trois images accompagnés d’impulsions de 40 ms à 0,500 et 5,500 s. Le montage reprend les deux premières secondes, puis les secondes 5 à 7, fin exclue. Les deux plans sont nommés `avant` et `apres`. Aucune parole ni aucun sous-titre.

1. **Silence codé.** La piste audio reste continue.
2. **Lacune.** Seuls les paquets audio dont le début tombe entre 4,700 et 5,300 s sont retirés sans recaler les suivants. Les paquets voisins démarrent à 4,694 et 5,314 s, avec une durée de 20 ms. En tenant compte des horodatages de décodage, les impulsions des deux sources restent à 0,500542 et 5,500542 s.
3. **Témoin PCM.** Comme le premier export WebM 0.8.33 était déjà en avance de 20 ms, un témoin additionnel commun emploie la même vidéo muette et une piste WAV séparée. Les critères restent inchangés.
4. **Avance volontaire.** Sur cette seule piste WAV, la seconde impulsion passe de 5,500 à 5,300 s. Les images sont identiques.

Le contrôle indépendant décode chaque MP4 avec FFmpeg et reconstitue les instants à partir des PTS de chaque trame et de la position de chaque échantillon dans la trame. Il exige 120 images à 30 images/s et deux pistes de 4 s à une image près. Les éclairs commencent aux images 15 et 75, numérotées depuis zéro, à une image près. Le centre de 64 × 64 pixels doit dépasser 160 sur 255 en moyenne. Les premiers échantillons dépassant 8 % de la pleine échelle sont regroupés par proximité de 20 ms. Les deux débuts sonores doivent tomber à 10 ms près des temps attendus et à une image près des éclairs. Ces seuils sont propres à la mire.

### Mesures

Les huit commandes de rendu se sont terminées avec le code 0. Chaque piste dure 4,000 s et chaque MP4 a 120 images. Les deux éclairs commencent toujours à 0,500 et 2,500 s. Le tableau donne les deux débuts sonores mesurés.

| Source | HyperFrames 0.8.33 | HyperFrames 0.10.79 |
|---|---|---|
| WebM continu | FAIL · 0,480020 et 2,480021 s | PASS · 0,500021 et 2,501021 s |
| WebM avec lacune | FAIL · 0,480020 et 2,180021 s | FAIL · 0,500021 et 2,186521 s |
| WAV témoin | PASS · 0,500021 et 2,500021 s | PASS · 0,500021 et 2,500021 s |
| WAV avec avance de 200 ms | FAIL · 0,500021 et 2,300021 s | FAIL · 0,500021 et 2,300021 s |

### Ce que détecte FrameForge

La fonction [comparer de comparer_rendus.py](https://github.com/Alexmacapple/frameforge/blob/0dc827e7fac8b396f4200beda866e168f4b50802/experiments/2026-11-23-macbook-pro/film-chain/comparer_rendus.py#L137-L215) a été exécutée avec deux fiches minimales, deux scènes débutant à 0 et 2 s et une transcription vide. Le contrôle porte sur cette fonction. Une recette complète de film narré serait inadaptée à ces mires.

- **Scène inchangée.** Les quatre comparaisons à l’identique passent. Les quatre comparaisons dégradées échouent comme prévu. L’écart sonore après coupe vaut −13,8 dBFS pour le WebM 0.8.33 et −10,7 dBFS pour les trois autres comparaisons, au-dessus du seuil de −34 dBFS. L’écart d’image vaut zéro.
- **Scène déclarée modifiée.** Pour ces mêmes quatre dégradations, le comparateur consigne l’écart et renvoie PASS. Il a constaté le changement demandé. Interpréter ce PASS comme une synchronisation correcte laisserait passer les quatre erreurs. De même, comparer le WebM 0.8.33 continu à lui-même masque l’avance déjà présente dans la référence.

**Proposition minimale.** Réutiliser la comparaison pour les scènes inchangées. Pour chaque coupe où la position du son doit être conservée, ajouter au contrôle audio de [recette.py](https://github.com/Alexmacapple/frameforge/blob/0dc827e7fac8b396f4200beda866e168f4b50802/experiments/2026-11-23-macbook-pro/film-chain/recette.py#L136-L167) un repère vérifiable de chaque côté, y compris si la scène est modifiée. Consigner l’instant prévu, l’instant mesuré et la tolérance définie pour le film. Une dérive établie impose FAIL. Sans repère exploitable, garder UNVERIFIED. Le gain mesuré avec le WebM continu ne résout pas la lacune. Aucune migration proposée.

### Rejeu et coût

Mac Studio, Node 26.15.1, Python 3.12.14, NumPy 2.4.4, FFmpeg et ffprobe 9.0.2. Les révisions sont [0.8.33](https://github.com/heygen-com/hyperframes/commit/6e3308be4f2ab886597fcee7c5896a5f842ec4b6) et [0.10.79](https://github.com/heygen-com/hyperframes/commit/dab047359998ab4202982707096d40d4f28e1cd0). Le premier passage a pris 49,55 s au total pour les huit rendus, hors génération et mesures. Un second passage dans un dossier vierge a reproduit les huit séries de repères et les douze résultats du comparateur à l’identique. Aucun réglage humain de la synchronisation, aucun test VoiceOver et aucune écoute. L’incidence perceptive reste UNVERIFIED.

**Décision · REUSE_EXISTING pour la comparaison des scènes inchangées.** La tolérance d’une scène déclarée modifiée respecte le contrat du comparateur. La proposition de contrôle de synchronisation reste distincte. Un repère peut être une impulsion prévue au montage ou un début de parole précisément daté dans une piste isolée. Avec une voix continue ou plusieurs sons superposés sans repère fiable, ne pas conclure automatiquement. La seule lacune étudiée dure 600 ms et contient le point de coupe. Le résultat ne prédit pas l’effet d’une autre durée ou position.

[Protocole reproductible et sorties des huit rendus](rejeu-coupe-124-2026-12-30.md).

## C2 · Empêcher le remplacement de la source sonore

**Décision · REUSE_EXISTING.** Le [garde de dépôt](https://github.com/Alexmacapple/frameforge/blob/0dc827e7fac8b396f4200beda866e168f4b50802/experiments/2026-11-23-macbook-pro/ff10-hyperframes-guarded-integration/guarded_hyperframes_v2.py#L132-L136) refuse déjà une destination existante. Il protège aussi une piste WAV désignée par un autre nom. Cette conclusion suppose de conserver le refus de toute destination existante. Les deux commandes amont vérifient, elles, l’identité avec la source. Les variantes de casse du nom et les chemins encore inexistants ne sont pas évalués.

La [modification amont du 27 décembre](https://github.com/heygen-com/hyperframes/commit/08a19592a67c638be4cd7aea2319f5c6c9ce510c) porte sur deux commandes de mesure vidéo. Il faut distinguer leur comportement de celui du garde FrameForge.

### Ce qui a été fait

Sur des copies neuves, successivement avec 0.8.33 et 0.10.79, comparer quatre destinations. La première est un nouveau fichier dans un autre dossier. Les trois autres désignent la source elle-même, directement, par lien symbolique et par lien physique. Avant chaque appel, contrôler que ces trois noms désignent bien le même fichier que la source de l’essai. Conserver le chemin, le numéro de fichier, le SHA-256 initial, puis vérifier le code de sortie, le motif, l’empreinte finale et le décodage intégral. Aucune variation de la source n’est admise. Une sortie distincte doit être décodable et porter du son pour les commandes vidéo avec audio.

| Outil | Destination neuve | Trois collisions | Interprétation |
|---|---|---|---|
| HyperFrames 0.8.33, les deux commandes | Code 1, commande inconnue | Même refus | UNVERIFIED. Fonction absente, aucune protection démontrée par ces appels. |
| 0.10.79, extraction avec son | Code 0, 30 images et audio, 1 s | Trois refus explicites, code 1 | PASS |
| 0.10.79, normalisation | Code 0, 60 images et audio, 2 s | Trois refus explicites, code 1 | PASS |
| FrameForge, retouche locale des images 10 à 19 | Brouillon de 60 images avec son | Trois refus, code 2 | PASS |
| FrameForge, garde de dépôt avec source WAV | Dépôt du témoin décodable | Trois refus avant rendu | PASS |

L’essai supplémentaire sur **l’entrée audio seule M4A** échoue dès le témoin distinct en 0.10.79. La commande exige une piste vidéo. Cette précondition empêche de qualifier les collisions M4A. Les quatre sources sont restées intactes. Aucun résultat positif n’est déduit de ces refus.

Pour le WAV, le test réutilise `DepositTests` de `test_rendu_garde.py`. Le moteur est remplacé par la copie prévue dans ce test. L’écriture et le contrôle de la destination sont réels. Les quatre empreintes WAV avant et après valent `91209c78bdff457e62ce7c1f1ccd04a785e36fb1173144a2638d6018d78648c7`. Un témoin négatif distinct a remplacé une copie du MP4 par une seconde de vidéo toujours décodable. Le changement d’empreinte l’a fait rejeter. Aucun remplacement n’a été observé pour les commandes testées.

### Reproduire sur des copies jetables

La commande suivante reproduit le sous-ensemble vidéo du test, soit seize appels. Elle ne rejoue ni la variante M4A, ni la retouche locale, ni la substitution du moteur dans le test WAV. Lancer chaque cas dans un dossier neuf, avec `HF` pointant sur l’exécutable de la version essayée. Initialiser `CAS` à `distinct`, `direct`, `symbolique` ou `physique` et `OP` à `extrait` ou `normalisation`. Les deux appels à FFmpeg de génération et de décodage sont indépendants du moteur.

```bash
set -eu
cd "$(mktemp -d)"
mkdir sorties
ffmpeg -v error -nostdin -n -f lavfi -i color=blue:s=320x180:r=30:d=2 \
  -f lavfi -i 'aevalsrc=0.1*eq(mod(n\,24000)\,0):s=48000:d=2' \
  -c:v libx264 -qp 0 -pix_fmt yuv420p -c:a aac source.mp4
out=sorties/extrait.mp4
case "$CAS" in
  distinct) ;;
  direct) out=source.mp4 ;;
  symbolique) ln -s ../source.mp4 "$out" ;;
  physique) ln source.mp4 "$out" ;;
  *) exit 2 ;;
esac
if [ "$CAS" != distinct ]; then test source.mp4 -ef "$out"; fi
shasum -a 256 source.mp4 > avant.sha
code=0
case "$OP" in
  extrait) "$HF" measure extract source.mp4 --from 0.2 --to 1.2 --audio --out "$out" || code=$? ;;
  normalisation) "$HF" measure probe source.mp4 --normalize "$out" || code=$? ;;
  *) exit 2 ;;
esac
echo "Code $code"
shasum -a 256 -c avant.sha
ffmpeg -v error -xerror -i source.mp4 -map 0 -f null -
if [ "$CAS" = distinct ] && [ "$code" = 0 ]; then
  ffmpeg -v error -xerror -i "$out" -map 0:v -map 0:a -f null -
fi
```

Motifs observés, dans l’ordre du tableau.

```text
Unknown command measure
--out and the input refer to the same file
--normalize and the input refer to the same file
la sortie ou son reçu existe déjà
output_already_exists
```

Le lot de 28 appels, y compris les refus pour commande absente, l’entrée M4A et quatre appels à la retouche locale, a pris 17,20 secondes hors test WAV. Aucun média utilisateur à restaurer. Le point de vigilance pour une future commande reste de comparer la destination aux entrées avant d’écrire, puis de vérifier les empreintes avant dépôt.

<details>
<summary>Vérifier le refus du garde sur une source WAV synthétique</summary>

Avec la variable `CHAIN` définie précédemment, le test crée ses fichiers factices dans des répertoires temporaires neufs. La commande de rendu est remplacée par une copie locale.

```bash
PYTHONPATH="$CHAIN" python3 -B - <<'PY'
"""Contrôle du garde de dépôt sur une vraie piste synthétique, moteur remplacé par la copie prévue par le test du projet."""
import subprocess as sp, hashlib, os
from test_rendu_garde import DepositTests
def ff(*args):
    sp.run(['ffmpeg','-v','error','-nostdin','-xerror',*args],check=True)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
for mode in ('distinct','direct','symbolique','physique'):
    t=DepositTests()
    t.setUp()
    try:
        src=t.project/'voice.wav'
        src.unlink()  # Seul le fichier fictif généré par setUp est remplacé.
        ff('-f','lavfi','-i',r'aevalsrc=0.1*eq(mod(n\,24000)\,0):s=48000:d=2',str(src))
        before=digest(src)
        t.output.parent.mkdir(exist_ok=True)
        if mode=='direct': t.output=src
        if mode=='symbolique': t.output.symlink_to('../voice.wav')
        if mode=='physique': os.link(src,t.output)
        if mode=='distinct':
            verdict=t.render()['status']
            assert verdict=='PASS' and digest(t.output)==digest(t.made)
            ff('-i',str(t.output),'-f','null','-')
        else:
            assert os.path.samefile(src,t.output)
            try: t.render()
            except ValueError as err:
                verdict=str(err)
                assert verdict=='output_already_exists'
            else: raise AssertionError('collision acceptée')
        ff('-i',str(src),'-f','null','-')
        assert digest(src)==before
        print(mode,verdict,'WAV intact',before)
    finally:
        t.doCleanups()
PY
```

```text
distinct PASS WAV intact 91209c78bdff457e62ce7c1f1ccd04a785e36fb1173144a2638d6018d78648c7
direct output_already_exists WAV intact 91209c78bdff457e62ce7c1f1ccd04a785e36fb1173144a2638d6018d78648c7
symbolique output_already_exists WAV intact 91209c78bdff457e62ce7c1f1ccd04a785e36fb1173144a2638d6018d78648c7
physique output_already_exists WAV intact 91209c78bdff457e62ce7c1f1ccd04a785e36fb1173144a2638d6018d78648c7
```

</details>

## C3 — Une couche disparaît pendant une transition

**EXTRACT_ONLY pour le refus explicite d’une panne, REUSE_EXISTING pour la comparaison à un témoin sain.** Sur le chemin de rendu par couches, HyperFrames 0.8.33 livre un MP4 où la couche B manque sur une image. La version 0.10.79 arrête l’export et nomme l’image et la scène. Si la couche manque dès la composition, les deux versions exportent un film incomplet. Le comparateur de FrameForge détecte les trois écarts quand un bon témoin existe.

### Conditions et mesures

Le [correctif 16e819f de la PR 11079](https://github.com/heygen-com/hyperframes/commit/16e819f1225a4f52096fce48dd0b2bd9394d1d45) appartient à [0.10.79](https://github.com/heygen-com/hyperframes/releases/tag/v0.10.79). Il concerne une couche visible que le moteur ne parvient pas à dessiner. Le protocole distingue cette panne d’un élément oublié à la conception.

Essais du 30 décembre 2026 sur Mac Studio M1 Ultra, macOS 27.2.1, Node 26.15.1, Chrome Headless Shell 159.0.8154.6, FFmpeg 9.0.2 et NumPy 2.4.4. Vidéos synthétiques de 640 × 360 pixels à 30 images/s pendant 3 secondes. Les contrôles portent sur les 90 images décodées, numérotées à partir de zéro, et sur les horodatages à moins d’une demi-image. Son témoin de 600 Hz à 48 kHz, sans parole ni sous-titres. Le PCM décodé est identique au témoin de la version pour chaque mutation livrée.

**Essai A · Panne du décodeur.** Fondu de la moitié gauche rouge vers la moitié droite cyan entre les images 30 et 60 incluses, de 1 à 2 s. Les carrés de contrôle de 120 pixels de côté commencent en (100, 120) et (420, 120). Au milieu du fondu, rouge à gauche, vert et bleu à droite doivent dépasser 60 sur 255 en moyenne. Un écart de plus de 30 par composante par rapport au témoin signale un défaut. Seuils fixés avant l’essai. À 1,500 s, image 45, le décodeur de la seule scène `scene-b` a reçu un tampon vide au lieu de sa capture PNG. Les traitements d’erreur sont inchangés.

| Version | Témoin et copie sans panne | Copie avec panne unique | Verdict sur la protection |
|---|---|---|---|
| 0.8.33 | Code 0, deux MP4 identiques | Code 0. L’image 45 seule perd la couche cyan. La zone droite passe de RVB (1, 128, 128) à (0, 0, 0). Le rouge reste à 127. | FAIL |
| 0.10.79 | Code 0, deux MP4 identiques | Code 1, arrêt sur l’image 45 de `scene-b`, aucun MP4 de sortie | PASS, vérification du fichier sans objet |

En 0.8.33, le journal indique `skipping overlay for transition scene`, puis `artifact validated`. L’avertissement apparaît aussi sur la sortie d’erreur sans option de débogage. En 0.10.79, le journal indique `Could not render frame 45, scene "scene-b"`. Chaque copie en panne a exécuté exactement une injection. Durées locales indicatives des copies saines puis en panne, respectivement 7,53 et 7,64 s en 0.8.33, 5,88 et 3,31 s en 0.10.79. L’arrêt anticipé ne mesure pas un gain de vitesse.

**Limite importante.** La comparaison impose le calcul par couches côté Node. Avec les options habituelles du garde, `--workers=2 --no-best-effort`, la mire minimale de 0.8.33 bascule sur le calcul dans la page. Aucun appel au décodeur ciblé et le témoin ne reproduit pas le fondu. Ce rejeu est **UNVERIFIED** pour la panne. La version 0.10.79 revient au calcul par couches et refuse encore l’export. Le test suivant utilise les deux exécutables intacts avec les options habituelles, hors enveloppe de production.

**Essai B · Omission dans la composition.** L’écran rouge devient cyan à 1,5 s. Un aplat jaune de transition doit rester visible de 1 s incluse à 2 s exclue. Dans le carré central (260, 120), côté 120, les moyennes rouge et verte doivent dépasser 190 et le bleu rester sous 50. Seul l’élément `#pont` est retiré. Dans les deux versions, les témoins présentent les 30 images jaunes attendues, de 30 à 59. Les deux films modifiés n’en présentent aucune. Les quatre rendus sortent avec le code 0 en 3,16 à 3,69 s. **FAIL pour le respect du scénario**. Aucune panne interne du moteur ne peut être déduite de ce cas.

### Ce que voit FrameForge

Sur des fiches synthétiques minimales, [le contrôle du contenu](https://github.com/Alexmacapple/frameforge/blob/0dc827e7fac8b396f4200beda866e168f4b50802/experiments/2026-11-23-macbook-pro/film-chain/content_check.py) accepte les témoins et les trois MP4 incomplets. [La création de référence](https://github.com/Alexmacapple/frameforge/blob/0dc827e7fac8b396f4200beda866e168f4b50802/experiments/2026-11-23-macbook-pro/film-chain/witness_reference.py#L155-L174) en mode `--from` écrit une référence pour chacun, même après disparition de la couche. Ce constat est limité à la création de référence à partir d’un fichier. Aucune approbation humaine ni recette complète de film n’a eu lieu.

[La comparaison des rendus](https://github.com/Alexmacapple/frameforge/blob/0dc827e7fac8b396f4200beda866e168f4b50802/experiments/2026-11-23-macbook-pro/film-chain/comparer_rendus.py#L140-L179), sans déclarer de scène changée, refuse les trois mutations avec un témoin sain. Les témoins sans mutation passent. Les valeurs d’écart sont 128 sur 255 pour A, puis 254 et 255 sur 255 pour B.

**Correction minimale proposée.** Dans le garde et la création du premier témoin en 0.8.33, refuser le message précis d’abandon de couche avant de retenir la sortie. Restituer le numéro d’image, le temps calculé à la cadence réelle et l’identifiant de scène. Pour un import `--from` sans journal ni témoin sain, laisser la présence des couches attendues non vérifiée. Pour une nouvelle version, comparer au témoin sain déjà disponible. Une omission silencieuse exige un repère de scène indépendant au premier rendu. Le contrôle par empreinte ne peut rendre fiable une référence initialement incomplète. Aucun changement de production effectué.

### Rejeu ciblé

Dans deux dossiers npm isolés, utiliser l’exécutable épinglé à chaque version. Pour A, déclarer deux éléments `.scene.clip`, `scene-a` puis `scene-b`, démarrant à 0 et 1 s, de durées 2,1 et 2 s. Couvrir chaque moitié opposée de noir. Déclarer `window.__hf.transitions = [{time:1,duration:1,fromScene:"scene-a",toScene:"scene-b",ease:"linear"}]`. Sur des copies jetables du CLI, intercepter uniquement le premier argument du décodage de la couche. Remplacer `domPng` par `Buffer.alloc(0)` quand la variable de test `FF_C3` vaut 1, `Math.abs(time-1.5)<0.00001` et que la scène B est sélectionnée. En 0.8.33, le point de contrôle est `decodePng(domPng)` dans `captureSceneIntoBuffer`, avec `sceneIds.has("scene-b")`. En 0.10.79, c’est `decodeLayerPng(domPng, width, height)` dans `compositeHdrFrame`, avec `elementFilter?.has("scene-b")`.

Pour B, créer deux éléments `.clip` de 1,5 s de durée, puis ajouter au témoin seul une troisième piste avec `<div class="clip" id="pont" data-start="1" data-duration="1" data-track-index="3"></div>`, jaune de x = 200 à 439 sur toute la hauteur. Chaque variante dispose d’un dossier distinct. `cli` désigne le fichier `bin/hyperframes.mjs` correspondant et `CHAIN` le dossier `film-chain`. Utiliser un dossier neuf par variante. Pour générer le son, créer au préalable le sous-dossier `source`. La variable `d` désigne le dossier de comparaison et `ref` celui du témoin sain. Le dossier de comparaison comprend un manifeste indiquant la durée de 3 s, les scènes à 0 et 1 s, une transcription vide et aucune piste de sous-titres.

```bash
export HYPERFRAMES_NO_TELEMETRY=1
ffmpeg -v error -f lavfi -i 'sine=frequency=600:sample_rate=48000:duration=3' -c:a pcm_s16le source/repere.wav
# A, répéter sur les copies avec FF_C3=0 puis FF_C3=1.
node "$cli" render source -o film.mp4 --fps 30 --workers 1 --quality standard --no-page-side-compositing --debug
# B, répéter avec et sans le pont, CLI intacts.
node "$cli" render source -o film.mp4 --workers=2 --no-best-effort
# Contrôler chaque MP4 livré et comparer à sa référence saine.
ffprobe -v error -select_streams v -show_entries frame=best_effort_timestamp_time -of json film.mp4
ffmpeg -nostdin -v error -xerror -i film.mp4 -map 0:v -fps_mode passthrough -pix_fmt rgb24 -f rawvideo - > images.rgb
python3 -B "$CHAIN/content_check.py" "$d" "$d/film.mp4"
python3 -B "$CHAIN/witness_reference.py" "$d" --from "$d/film.mp4"
python3 -B "$CHAIN/comparer_rendus.py" "$ref" "$d" --rapport "$d/comp.json"
```

Extrait des sorties réelles pour A en 0.8.33, sur la copie en panne.

```text
{"status": "PASS", "reasons": []}
scene-b : image différente (128 sur 255)
```

SHA-256 du MP4 témoin A en 0.8.33, `559f012369d3d7ae975b9e7ecfef405fa716da8392a103c7babd6c57abd6f490`. Avec la panne, `d36e03eb58d9938439a10ac53c6b26356794daeb12281156603cdbcd84057a40`. Les preuves locales sous `C3/` comprennent `resultats.log`, `witness.log`, `bis.log` et les journaux `VERSION-VARIANTE/render.log`. Les fichiers vidéo restent locaux.

## Contre-revue et portée

Fable et Antigravity ont relu les protocoles et les résultats sur dossier. La relecture a notamment conduit à distinguer la protection du garde et celle des commandes vidéo, la comparaison à un témoin sain et la création de ce premier témoin. Les mesures proviennent des essais locaux. La validation perceptive et l’usage effectif avec VoiceOver restent non vérifiés.
