# Recette inter-Mac de HyperFrames — issue 67

Mesures du 2 décembre 2026 à la révision FrameForge `5c23590383fdad30c1142b38dde1557596a7ded6`. La recette porte sur des copies de travail. Le candidat vise les nouveaux brouillons en conteneur. Le chemin de rendu des références natives reste en place.

## Baseline

- Film 47, rendu natif. 1 468 images différentes sur 1 620 entre Mac, avec le même PCM. Cette différence est distincte des deux défauts observés ensuite dans le conteneur.
- Film 59, conteneur épinglé, un appel de capture par image. Deux durées de paquets AAC à 8 s peuvent devenir 1 023 et 1 025 ticks quand une piste précise arrive en tête. Dans les deux variantes audio, les images du récapitulatif divergent aussi entre les deux hôtes. Le scénario mesuré donne 20 images décodées en écart. Dans un essai à deux processus, cinq JPEG divergeaient déjà avant FFmpeg. Le PCM concorde.

## Candidat

Sur Linux ARM64, garder les versions de Chromium et de FFmpeg déterminées par le conteneur. Les deux modifications suivantes ont été essayées sur le paquet compilé de HyperFrames 0.8.33, issu du tag au SHA `6e3308be4f2ab886597fcee7c5896a5f842ec4b6`.

- Dans `packages/engine/src/services/audioMixer.ts`, les graphes du mix maître et du mix de groupe utilisent `asetpts=round(N/SR/TB)` avant le découpage final. L'arrondi évite la troncature d'une valeur immédiatement inférieure à l'entier attendu. Le test intégral exerce le mix maître. [Source du filtre](https://github.com/heygen-com/hyperframes/blob/6e3308be4f2ab886597fcee7c5896a5f842ec4b6/packages/engine/src/services/audioMixer.ts)
- Dans `packages/engine/src/services/screenshotService.ts`, le test de la capture CDP appelle deux fois `Page.captureScreenshot` avec les mêmes paramètres et garde la seconde réponse. Au même instant, une sonde qui inverse l'ordre des modes JPEG retrouve les écarts uniquement sur la première capture. Une première capture limitée à un pixel laisse deux JPEG divergents en essai complet et ne suffit pas. [Service de capture au tag](https://github.com/heygen-com/hyperframes/blob/6e3308be4f2ab886597fcee7c5896a5f842ec4b6/packages/engine/src/services/screenshotService.ts)

## Reproduction et contrôle

L'essai utilise le manifeste OCI ARM64 `sha256:5f32707bcd34131980c37d7a0af0e4a6c599bdcdd5ef0523fd03e779896d51f0` chargé localement sur les deux Mac. Il contient FFmpeg 6.1.1. Le fichier `dist/cli.js` de HyperFrames présente, avant modification, le SHA-256 `af57f08331c602ce6b5903945bc2b55a565d6b1ab839a26a0fcefbfa620d033f`. L'essai requiert qu'Alex approuve la façon de distribuer ou reconstruire cette image avant de la référencer dans le parcours courant.

Sur chaque machine, vérifier les fichiers d'entrée contre leurs empreintes. Copier les entrées dans un dossier de rendu dédié avec une sortie distincte. Essayer à une capture, puis appliquer les deux changements uniquement dans le conteneur d'essai. Garder l'ordre audio naturel. Le rendu utilise le même conteneur hors réseau, 4 CPU, 6 Gio de mémoire, 1 Gio de mémoire partagée et la même commande.

```sh
hyperframes render /tmp/projet --output=/sortie/film.mp4 --workers=2 --no-best-effort
ffmpeg -v error -i film.mp4 -map 0:v:0 -an -f framemd5 images.framemd5
ffmpeg -v error -i film.mp4 -map 0:a:0 -vn -ac 2 -ar 48000 -c:a pcm_s16le -f hash -hash sha256 pcm.txt
ffprobe -v error -select_streams a:0 -show_packets -show_data_hash sha256 -show_entries packet=pts,dts,duration,size,data_hash -of json film.mp4 > paquets.json
```

| Cas avec candidat | Résultat sur les deux Mac |
| --- | --- |
| Film 59, composition d'origine, 18 entrées | Même MP4 `1474c3cd51f44695cb933697d86a748d163e9da79233ab8ba4ce3dd5bcd50d19`. Les listes des 1 980 JPEG d'entrée sont identiques. Les images décodées, leurs PTS, le PCM et la liste des 3 095 paquets AAC concordent. Les deux durées à 8 s sont de 1 024. |
| Réservation, cas ordinaire, 12 entrées | Même MP4 `83059618cd907254b847b6ff126299c2de377533e6b17a2842d2b3493c2a2ec0`, identique au témoin à une seule capture. Images, PTS, PCM et liste des paquets concordent. |

## Périmètre de la suite

L'appel supplémentaire a augmenté le temps mesuré sur le film 59. Sur le Studio, la phase de capture est passée d'environ 90 à 145 s sur deux essais séparés. Le résultat ne généralise pas aux autres modes de capture ni au mixage par groupe. Le build TypeScript complet et les tests amont restent à faire avant une intégration dans HyperFrames. Les captures et médias de preuve restent locaux.
