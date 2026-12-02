# Contre-revue mesurée de ffmpeg-skill — FrameForge #68

2 décembre 2026 · Mac Studio · macOS 27.0 (26A428) · FFmpeg et ffprobe 9.0.2 (Lavf63.1.102).

**Verdict global `EXTRACT_ONLY`.** Retenir les mesures de niveau et de crête sur le MP4 final, ainsi que l’idée d’un repère temporel contextualisé pour #78. Le résultat des refus historiques des parties 1 et 4 reste `UNVERIFIED`, faute de leurs fichiers. L’export PNG alpha n’a pas de débouché dans la chaîne actuelle.

La contre-revue utilise le code FrameForge figé à `53b9977b72de53abdbb4412b635f692502246cf2` et les médias du film unique du 30 novembre, lus à leur emplacement d’origine. Ce film est en attente d’approbation éditoriale. Les parties 2 et 3 sont figées techniquement. Pour les parties 1 et 4, la copie assemblée utilise les témoins. Les empreintes des MP4 mesurés, des captures, des fiches et des références ont été revérifiées après les mesures. Les sorties FFmpeg, les relevés par intervalle, les planches de vérification et le script de rapprochement sont dans `/tmp/frameforge-68-mesures.Y5CkJA/`. Aucun outil ffmpeg-skill n’a été exécuté.

## 1. Refus des parties 1 et 4 et recouvrement avec #67

**`EXPERIMENT` · refus historiques `UNVERIFIED`.** Aucun fichier refusé retrouvé dans les dossiers des parties, leurs sous-dossiers de prises, la sauvegarde locale de médias consultée ou les dossiers temporaires. La version antérieure conservée de la partie 4 est un témoin. Les deux assemblages contiennent les témoins correspondants. Le lanceur enlève normalement son dossier temporaire `.ff10-isolated-*` en sortant, puisque le contrôle du MP4 précède son dépôt. La fiche de fabrication documente le refus mais ne conserve pas le fichier ni la sortie brute du garde.

Sur chaque MP4 disponible, commandes exécutées en lecture seule. `p` désigne le répertoire de la partie, `f` le fichier mesuré et les redirections pointent vers le répertoire des preuves.

```sh
ffprobe -v error -show_entries format=duration,start_time:format_tags=encoder:stream=index,codec_type,codec_name,pix_fmt,nb_frames,avg_frame_rate,r_frame_rate,start_time,duration,sample_rate,channels -of json "$f" > probe.json
ffmpeg -nostdin -hide_banner -v error -threads 3 -i "$f" -map 0:v:0 -an -threads 2 -f framemd5 - > image.framemd5
ffmpeg -nostdin -hide_banner -v error -i "$f" -map 0:a:0 -c:a pcm_s16le -ac 2 -ar 48000 -f hash -hash sha256 - > pcm.sha256
ffmpeg -nostdin -hide_banner -v error -i "$f" -map 0 -c copy -f framemd5 - > paquets.framemd5
grep -v '^#software:' paquets.framemd5 | shasum -a 256
ffmpeg -nostdin -hide_banner -v error -i "$f" -map 0:v:0 -c copy -f hash -hash sha256 -
jq -r '.expected_pcm_sha256,.expected_packets_sha256,.expected_video_stream_sha256' "$p/output-reference.json"
```

| Partie | MP4 mesuré, SHA-256 abrégé | Images décodées | SHA-256 de `image.framemd5` | SHA-256 PCM | SHA-256 paquets sans `#software` |
|---|---|---:|---|---|---|
| 1 | Témoin `385803a9d28ded46` | 6 330 | `bf81c05b4a017be7` | `63d5f4b401e4b808` | `9438f80ad65210b2` |
| 2 | Figé `c66cea2358329dac` | 2 820 | `7e50a508c773a1a7` | `dfbf95149c470ef0` | `02a2a12a39c17670` |
| 3 | Figé `dc830528ee391ff3` | 4 170 | `16259833efa24a54` | `9f3fe4767b167e2e` | `598b7f35f505a7d5` |
| 4 | Témoin v2 `86bb36f5f2cc35a8` | 9 390 | `67837926ce8dc958` | `31ef18426738978a` | `d301b46dc87a304d` |

Les quatre résultats pour le flux vidéo encodé, le PCM et les paquets correspondent à leur `output-reference.json`. Les parties 2 et 3 et leurs témoins sont identiques octet pour octet (`cmp -s "$f" "$temoin"`, code 0). Le SHA de `image.framemd5` atteste ici le relevé complet sur cette version de FFmpeg. Pour comparer entre versions, contrôler séparément les valeurs MD5 par image, les horodatages et leur base de temps, et ignorer la ligne de logiciel.

Le garde contrôle le flux vidéo et le PCM normalisé avant les paquets. Si le refus consigné a bien été émis par ce chemin, les deux premiers contrôles avaient donc passé sur ces rendus. Cela oriente vers une différence de paquets, de flux compressé ou de chronologie, que l’empreinte PCM seule ne distingue pas. **Lacune démontrée :** le rapport du refus ne localise ni le flux ni le premier paquet en écart, et l’artefact manque pour trancher entre différence d’emballage et différence temporelle réelle. SSIM et PSNR restent `NOT_APPLICABLE` sur les paires disponibles identiques et `UNVERIFIED` sur les fichiers refusés. Le constat #67 concerne un autre film et un écart d’images déjà montré entre les deux Mac. Le correctif #73 écarte déjà l’en-tête de version du lecteur dans l’empreinte de paquets.

Critère pour le prochain refus préservé dans un dossier privé temporaire. Relever les empreintes des deux fichiers, comparer la suite et les PTS vidéo et audio, ainsi que le PCM et son alignement. À images différentes et alignées, relever SSIM et PSNR par plage touchée. Un témoin contre lui-même fournit le contrôle d’identité. Toute évolution du garde est à évaluer avec une altération réelle de PTS, un cas d’emballage seul et les références figées, via PR. [#67](https://github.com/Alexmacapple/frameforge/issues/67) · [#73](https://github.com/Alexmacapple/frameforge/issues/73) · [#10](https://github.com/Alexmacapple/frameforge/issues/10)

## 2. Intervalles de noir, d’image fixe et de silence — #78

**`REUSE_EXISTING` pour la détection proposée dans la PR #79, encore ouverte. `EXTRACT_ONLY` pour restituer les plages utiles à l’écoute et à la relecture.** Paramètres de détection de `content_check.py` de la PR #79 à `7ded00adad6fd8d35b2d19ed9c47dd0ed41ecb10`. Le script de la PR a été lu. Les filtres ont été lancés directement.

```sh
ffmpeg -nostdin -hide_banner -threads 3 -filter_threads 2 -i "$f" -map 0:v:0 -vf 'blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=0.5' -f null - 2> image.log
ffmpeg -nostdin -hide_banner -threads 3 -filter_threads 1 -i "$f" -map 0:a:0 -af 'silencedetect=noise=-50dB:d=0.2,ebur128=peak=true' -f null - 2> audio.log
ffmpeg -nostdin -hide_banner -threads 2 -filter_threads 1 -i "$p/capture.mp4" -map 0:v:0 -vf 'blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=0.5' -f null - 2> capture.log
ffmpeg -nostdin -hide_banner -threads 1 -filter_threads 1 -i "$p/$clip" -af 'silencedetect=noise=-50dB:d=0.15' -f null - 2> "clips/$clip.log"
python3 /tmp/frameforge-68-mesures.Y5CkJA/rapprocher.py
```

| Partie | Noirs | Plages d’image fixe ou quasi fixe | Plus longue | Silences | Silence maximal dans un créneau de voix |
|---|---:|---|---:|---|---:|
| 1 | 0 | 97, dont 6 sur carton et 91 sur capture | 4,43 s | 82, dont 24 entre phrases et 58 dans les clips | 38,4 % (s08) |
| 2 | 0 | 50, dont 1 sur carton et 49 sur capture | 5,20 s | 38, dont 11 entre phrases et 27 dans les clips | 27,2 % (s32) |
| 3 | 0 | 59 sur capture, dont 2 à faible mouvement | 4,77 s | 49, dont 15 entre phrases et 34 dans les clips | 29,5 % (s39) |
| 4 | 0 | 162, dont 8 sur carton et 154 sur capture, dont 5 à faible mouvement | 5,37 s | 115, dont 37 entre phrases et 78 dans les clips | 40,9 % (s52) |

Les 284 silences sont couverts par les interstices déclarés dans `provenance-manifest.json` ou par les pauses des WAV replacés à leur temps de montage. Le rapprochement autorise 60 ms aux bords et accepte au plus 50 ms de reliquat. Les 368 plages d’image se répartissent en 15 plages de carton temporisées, 346 plages fixes présentes dans les captures et 7 séquences de faible mouvement vérifiées sur des vues avant, pendant et après. Les horaires des cartons proviennent de la composition ou des repères de scène utilisés par `capture.cjs`. Les 7 vérifications visuelles portent sur les scènes s45 et s46, puis s60, s61, s66, s77 et s78. Les relevés `preuves/{1,2,3,4}/plages.tsv` donnent les deux bornes, le classement, la scène et la preuve pour chaque plage.

**652 faux positifs sur 652 signalements si chaque plage brute était traitée comme un défaut, zéro défaut détecté après contextualisation.** Ce décompte porte sur les filtres locaux à ces seuils, avec des silences d’au moins 0,2 s. Le seuil de silence de l’amont est de 0,5 s. Les seuils de panne de la PR #79 (80 % du créneau de voix, une image fixe sur 90 % du film ou noir sur 50 %) n’auraient ajouté aucun refus pour ces trois mesures. La partie 2 est quasi fixe pendant 97,5 % de sa durée, en 50 plages de 5,20 s au plus. Une somme de temps fixe serait un signal trompeur pour le chapitre Outlook. Ce corpus ne permet pas de mesurer les faux négatifs. Le témoin muet réellement refusé par la PR #79 est documenté séparément dans cette PR.

**Lacune démontrée :** `content_check.py` calcule déjà les silences et résume les noirs et gels, mais ne rend pas les bornes, ce qui empêche de retrouver directement une anomalie dans un lecteur. En amont, `scripts/check.py::_spans_at` affiche les cinq premières plages dans une chaîne de texte, et `AnalysisTests.test_check_content_rows` de `tests/test_analysis.py` vérifie les trois formats. Critère si #78 retient l’idée. Rendre les bornes numériques sur l’horloge du film et l’identifiant de scène dans un relevé lisible au clavier et avec VoiceOver. Vérifier une phrase absente, un noir et un gel fabriqués à des instants connus, un carton, une pause attendue et une capture Outlook fixe. La revue d’accessibilité et ces essais restent `UNVERIFIED`. [#78](https://github.com/Alexmacapple/frameforge/issues/78) · [PR #79](https://github.com/Alexmacapple/frameforge/pull/79) · [Amont #845](https://github.com/kajisho5/ffmpeg-skill/pull/845)

## 3. Niveau et crête vraie des MP4 disponibles

**`EXTRACT_ONLY` pour mesurer et tracer le MP4 final. `REUSE_EXISTING` pour les clips Libra. `REJECT` pour les reprises automatiques du limiteur amont.**

Le filtre `ebur128=peak=true` figure dans la commande audio ci-dessus. La mesure complémentaire d’un seul canal utilise la commande suivante.

```sh
ffmpeg -nostdin -hide_banner -i "$f" -map 0:a:0 -af 'pan=mono|c0=c0,ebur128=peak=true' -f null - 2> ebur-mono.log
```

| MP4 mesuré | Niveau intégré stéréo (LUFS) | Crête vraie (dBTP) | Dynamique LRA (LU) | Canal gauche seul (LUFS) |
|---|---:|---:|---:|---:|
| Partie 1, témoin | −19,6 | −3,7 | 9,0 | −22,6 |
| Partie 2, figée | −19,5 | −5,8 | 8,8 | −22,5 |
| Partie 3, figée | −19,6 | −4,3 | 10,4 | −22,6 |
| Partie 4, témoin v2 | −19,5 | −5,4 | 10,6 | −22,5 |
| Copie assemblée `d353ef2f6b04d9c0` | −19,5 | −3,7 | 10,0 | −22,6 |

Tous les fichiers sont sous −1 dBTP, plafond actuellement appliqué aux clips Libra. Le MP4 assemblé garde 2,7 dB de marge par rapport à ce repère. Aucune non-conformité de crête observée. Le niveau du canal gauche est près de −23 LUFS et la lecture stéréo est de 2,9 à 3,0 LU plus élevée. Les canaux décodés ne sont pas strictement identiques, ce que montre `pan=mono|c0=c0-c1` (écart max non nul pour chaque fichier). Le résultat justifie de préciser le format de mesure lorsque l’on compare la cible du clip au niveau du MP4. Aucun plafond ni cible de livraison n’est établi par cette contre-revue.

**Lacune démontrée :** `synthesize_libra.py::level` vérifie le WAV réécrit à −1 dBTP, mais le garde du MP4 compare les empreintes et propriétés techniques sans mesurer la crête et le niveau du mix AAC livré. En amont, `scripts/audio.py::true_peak_step` mesure la sortie avec une tolérance de 0,1 dB. `main` fait jusqu’à trois écritures si le dépassement est mesurable, et peut laisser un fichier refusé sur disque. Un résultat impossible à mesurer peut sortir en code 0 avec `verified: false`. `tests/test_audio.py::test_a_true_peak_limiter_driven_hard_holds_its_ceiling` couvre le cas corrigé par reprise. Une mesure de recette ici peut rapporter `UNVERIFIED` si la mesure échoue, `FAIL` si un plafond explicitement retenu est dépassé et l’empreinte du MP4 contrôlé dans les deux cas. Fixtures proposées après arbitrage : échantillon net sous le seuil, inter-échantillon au-dessus après AAC, piste illisible. Le test doit échouer si la mesure du MP4 est sautée. [Amont #844](https://github.com/kajisho5/ffmpeg-skill/pull/844) · [#75](https://github.com/Alexmacapple/frameforge/issues/75)

## 4. Séquence PNG avec alpha

**`REJECT` pour la chaîne actuelle.** La sortie de `ffprobe` ci-dessus donne `yuv420p` à `30/1` pour les quatre parties et l’assemblage. Les 22 710 images du MP4 assemblé sont opaques. Le preset `png-sequence` exige une source dont l’alpha est utilisé. Il produit les images numérotées puis un manifeste avec nombre, cadence, timecode initial si présent et SHA-256 par fichier. Le contrôle alpha compare la moyenne du plan alpha par image, à une tolérance près. Une permutation d’images de même alpha moyen peut passer ce contrôle. Un fichier image manquant ou corrompu après export demanderait une réouverture et une comparaison explicite avec le manifeste. La cadence est une valeur déclarée, sans calendrier de PTS par image. Le code promeut le dossier avant de signaler un éventuel échec de vérification et conserve alors les images.

Vérification statique au SHA de la 4.39.0, plus examen de `ffprobe` sur le corpus. `scripts/export.py::_png_sequence`, `scripts/_common/alpha.py::alpha_compare` et `tests/test_delivery.py::test_export_png_sequence_keeps_alpha_frame_by_frame_in_a_new_folder` couvrent un clip synthétique de 25 images, alpha, nommage, empreinte du premier PNG et refus d’une source opaque, d’un dossier occupé ou d’un chemin contenant `%`. **Aucune lacune FrameForge démontrée.** `film_guard.py` et les reçus répondent à la preuve actuelle sur MP4. #10 porte sur la reprise et la comparaison de versions, avec tolérances. Un flux PNG nécessiterait un besoin séparé d’échange alpha et une preuve de cadence, d’ordre et d’intégrité à la réouverture. [Amont #847](https://github.com/kajisho5/ffmpeg-skill/pull/847) · [#10](https://github.com/Alexmacapple/frameforge/issues/10)

## Versions amont relues

Les commandes `gh api repos/kajisho5/ffmpeg-skill/commits/v<VERSION> --jq .sha` et `gh api repos/kajisho5/ffmpeg-skill/releases/tags/v<VERSION> --jq .body` ont donné les références suivantes. Les correctifs #832 et #839 ont été relus via `gh api repos/kajisho5/ffmpeg-skill/pulls/<NUMÉRO>/files`. Les arbres 4.26.0 et 4.39.0 ont été lus depuis les archives au SHA, sous licence MIT.

| Version | SHA figé | Résultat |
|---|---|---|
| 4.26.0 | `53b1be1ec390801d841da8e6e7bd28c9dd002dad` | Assemblage direct par défaut dans `join.py`. `REJECT` pour la dépendance au montage amont. |
| 4.37.3 | `dfe62322bb7302a49ad162d0543a89e08928da25` | La sélection du canal 0 évite une comparaison erronée d’une enveloppe de gain au mix complet. `REJECT` pour la chaîne actuelle, qui n’utilise pas d’enveloppe de gain par canal. |
| 4.38.0 | `2d5abe18aa211786783a1688da26e36931cd08f0` | Dépréciation de Python 3.10, encore utilisable en 4.x. `REJECT` comme piste fonctionnelle. |
| 4.38.1 | `0155fa7039fbe9d0b3ed82056cc0994eda06b4de` | Repères des détections, voir §2. |
| 4.38.2 | `3d17e37df66c6d4ecc12ec03a93d56b55c83d828` | Mesure de sortie et reprises du limiteur, voir §3. |
| 4.39.0 | `e710a9a822c13cba25374fc2529f2322eeab501b` | Séquence PNG alpha, voir §4. Dernière version publiée selon l’API GitHub, le 1ᵉʳ décembre 2026 à 18:56:15 UTC. |

La commande `setup` amont peut écrire dans les dossiers de plusieurs agents et installer FFmpeg si l’exécutable ne fonctionne pas. L’installation complète resterait coûteuse à maintenir pour les garanties retenues, qui s’appuient sur le FFmpeg déjà utilisé par FrameForge. [4.26.0](https://github.com/kajisho5/ffmpeg-skill/releases/tag/v4.26.0) · [4.37.3](https://github.com/kajisho5/ffmpeg-skill/releases/tag/v4.37.3) · [4.38.0](https://github.com/kajisho5/ffmpeg-skill/releases/tag/v4.38.0) · [4.39.0](https://github.com/kajisho5/ffmpeg-skill/releases/tag/v4.39.0)
