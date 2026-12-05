# Retouche du chapitre Outlook le 4 décembre 2026

## Résultat attendu

Dans « Coller dans Outlook et faire un envoi de test », encadrer la ligne « Coller à partir d’autres applications » pendant l’instruction de narration qui la concerne. À 45 s, la capture d’origine montre trois lignes avec la même valeur et un cadre bleu autour de la recherche. Dans le brouillon, un cadre ocre désigne la deuxième ligne sans couvrir le texte ni modifier l’action observée.

La fenêtre va de l’image 1 272 incluse à l’image 1 446 exclue, soit de 42,400 s à 48,200 s à 30 images/s. Le SRT situe l’instruction de 42,373 s à 48,193 s. Le film source, son audio, la synchronisation et toutes les images hors fenêtre doivent être préservés.

## Exécution

- MacBook Pro, FFmpeg et ffprobe 9.0.2. HyperFrames reste épinglé à 0.8.33 dans le projet. La génération du brouillon retouché part du MP4 existant.
- Révision locale de départ `384ff3822d2ebd3d5967b753ec35afe01f90bdaa`. Révision retouchée dans l’arbre de travail, script d’assemblage SHA-256 `b3beca218d645a91f319a2ece9d94013f8923fdde44e489903f3603da7671bdf`. [Script](../experiments/2026-11-23-macbook-pro/film-chain/retouche_locale.py)
- Source SHA-256 `bf2fbfc14d2aa8cb70d6327343f9d41c26bb7f1a4e131d72ee1603dbaa046530`. Brouillon SHA-256 `524b4d50ff4eef967976aff673f7da10222853d0ffd833bdc02532076cc8e446`.
- Preuves conservées localement avec `avant.png` et `apres.png` à 45 s, `bornes-scene.png` aux images 1 271, 1 272, 1 445 et 1 446, ainsi que le reçu JSON et les journaux.

```sh
atelier=experiments/2026-11-23-macbook-pro
source="$atelier/film-unique-chapitres/Tutoriels/Vidéos/05 Coller dans Outlook et faire un envoi de test.mp4"
preuve=/chemin/vers/le/dossier/de/recette
ffmpeg -v error -ss 42.4 -i "$source" -frames:v 174 -an \
  -vf 'drawbox=x=819:y=349:w=669:h=43:color=0x9E4200:t=4' \
  -c:v libx264 -preset ultrafast -qp 0 -threads 4 -pix_fmt yuv420p -movflags +faststart \
  "$preuve/scene-outlook.mp4"
python3 "$atelier/film-chain/retouche_locale.py" "$source" "$preuve/scene-outlook.mp4" \
  "$preuve/05 Outlook - retouche.mp4" --debut-image 1272 --fin-image-exclue 1446
```

Le script sonde les pistes, décode la source et l’extrait, puis bâtit la séquence attendue avec leurs empreintes SHA-256 et leurs horodatages. Après assemblage, il redécode le MP4 et compare cette séquence, les paquets AAC et le PCM décodé avant de déposer le brouillon. [Contrôle et dépôt](../experiments/2026-11-23-macbook-pro/film-chain/retouche_locale.py#L140)

## Recette

| Statut | Contrôle | Résultat observé |
| --- | --- | --- |
| PASS | Cadence et durée par ffprobe | 2 962 images à 30 images/s et 98,733333 s dans les deux fichiers |
| PASS | Images décodées | 174 images modifiées dans la fenêtre et 2 788 images identiques hors fenêtre. Toutes les images du brouillon ont l’empreinte et l’horodatage attendus. |
| PASS | Audio et textes | Paquets AAC et PCM identiques, fichiers SRT, VTT et TXT identiques octet pour octet. |
| PASS | Aspect de la retouche | Cadre visible autour de la deuxième ligne à 45 s. Présence aux deux bornes intérieures et absence aux deux bornes extérieures, contrôlées sur la planche. |
| PASS | Lecture locale | Chrome 158.0.8127.107 et WebKit Playwright 27.2 ont chacun affiché une image de la scène après un saut à 45 s. |
| PASS | Métadonnées du MP4 | Métadonnées de conteneur et de pistes examinées avec ffprobe. Elles décrivent le conteneur, l’encodeur, les pistes et leur langue indéfinie. |
| FAIL attendu | Omission de la retouche réelle | Même extrait généré en omettant le filtre `drawbox`. Code 2, « aucune image de la scène retouchée ne diffère de la source ». Aucun MP4 ni reçu. |
| FAIL attendu | Assemblage qui ignore l’extrait | Sur un MP4 court, le test désactive le filtre d’assemblage. Le contrôle bloque la sortie à la première image attendue, index 4. |
| PASS | Régression | 43 tests passés avec `python3 -m unittest -v test_retouche_locale test_guard_main test_content_check` depuis `film-chain`. |
| PASS | Revue visuelle du chapitre | Planches sur toute la durée, à raison d’une image toutes les deux secondes, et 73 images relevées aux transitions et aux extrémités. Vérification en pleine résolution des plans d’envoi et de réception. Les adresses sont masquées et le message utilise un service et un nom signalés comme fictifs. |
| UNVERIFIED | Validation humaine avant diffusion | L’écoute humaine du chapitre et l’autorisation de diffusion restent à obtenir. |
| NOT_APPLICABLE | Publication et qualification HyperFrames 0.10.10 | Hors périmètre de cet essai local. |

Le MP4 sans perte pèse 37,1 Mo, contre 5,0 Mo pour la source. Il utilise le profil H.264 High 4:4:4 Predictive avec des pixels YUV 4:2:0. Le reçu porte le statut `DRAFT`.

La revue confirme deux limites éditoriales héritées de la source. Le bouton « Coller malgré tout » est cité dans la narration, son absence à l’image est signalée dans le bandeau. La vérification des liens est expliquée sur le plan des messages reçus, et leurs destinations sont documentées dans le bandeau. Le geste d’ouverture des liens n’est pas montré.

## Contre-revue du 5 décembre 2026 sur le Mac Studio

Trois contrôles du script pouvaient être retirés sans faire échouer un test : la comparaison de l’audio, celle du format d’image et la vérification des entrées après l’assemblage. Un test couvre désormais chacun d’eux, avec un audio réencodé, une étiquette de plage de couleurs modifiée sans changement des images décodées et un extrait modifié pendant l’assemblage. Chaque test échoue quand son contrôle est neutralisé. Le reçu nomme aussi la version de FFmpeg.

| Statut | Contrôle | Résultat observé |
| --- | --- | --- |
| PASS | Tests | 47 réussites et un test ignoré faute de films témoins locaux, avec la commande de la recette. |
| PASS | Contrôles neutralisés | Le test correspondant échoue pour l’audio, le format d’image et l’entrée modifiée. |
| PASS | Reproduction sur le Mac Studio | FFmpeg 9.0.2 produit le même brouillon `524b4d50ff4e…` à partir de la même source et de la même commande. Le reçu indique 174 images modifiées et aucune hors scène sur 2 962. |
| FAIL attendu | Omission de la retouche réelle | Code 2, « aucune image de la scène retouchée ne diffère de la source ». Aucun MP4 ni reçu. |
