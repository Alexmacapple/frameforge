# Sous-titres du film de réservation dans VLC et QuickTime, 5 décembre 2026

## Décision de départ (#37)

Alex ne connaît pas encore le lecteur de destination. Il a demandé un test dans VLC et dans QuickTime. Ce document vaut donc pour #38 dans ces deux lecteurs, pas pour une destination de diffusion.

## Cadre

- Mac Studio, macOS 27.0, VLC 3.0.21, QuickTime Player 10.5.
- Film : `ff04-room-booking-film/media/room-booking.mp4`, SHA-256 `9c834228ae4db81d…`, 15 s, 1920 × 1080.
- Sous-titres : `captions.srt` (`cc834f992c379cb2…`) et `captions.vtt` (`ad8c416311aee507…`), dernier changement en `406607d`.
- Copies locales dans le dossier temporaire de la session, renommées `room-booking.srt` et `room-booking.vtt` à côté du film. Aucun média n’a été transmis.
- Cinq instants par essai : le milieu de chaque phrase (2,95 s, 6,60 s, 11,10 s) et deux instants entre les phrases (4,90 s, 8,40 s).
- Captures de la fenêtre du lecteur avec `screencapture -l`. Les scripts sont dans `research/sous-titres-vlc-quicktime-2026-12-05/`. Ils écrivent dans le dossier temporaire de la session. Les 19 captures PNG restent locales sur le Mac Studio, dans ce même dossier de l’arbre principal : le dépôt exclut les `*.png`.

## Résultats

| Statut | Lecteur et fichier | Constat |
| --- | --- | --- |
| PASS | VLC, SRT à côté du film | Chargé automatiquement. Chaque phrase s’affiche pendant qu’on l’entend et rien entre les phrases. « Érable », « vidéoprojecteur », « réservation » et les apostrophes de « L'option » sont corrects. |
| PASS | VLC, VTT à côté du film | Mêmes constats. |
| FAIL | QuickTime, SRT ou VTT externe | QuickTime ne lit pas de sous-titres externes. Le menu Présentation > Sous-titres ne propose que « Aucun », grisé. Ouvrir le VTT affiche « QuickTime Player ne peut pas ouvrir les fichiers au format "Format WebVTT" » (`qt-refus-vtt.png`). Ouvrir le SRT n’a aucun effet. |
| PASS | QuickTime, copie avec piste de sous-titres intégrée | Copie locale produite avec `ffmpeg -i room-booking.mp4 -i room-booking.srt -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=fra`. Présentation > Sous-titres > Activés. Minutage, accents et apostrophes corrects. Ce fichier n’est pas un livrable de la chaîne. |

## Points à décider

1. **Texte doublé.** Le film porte déjà ses sous-titres incrustés dans une bande noire. Quand on active le SRT ou le VTT, le texte apparaît deux fois, dans les deux lecteurs. Dans VLC, le texte externe, plus grand, chevauche le bord supérieur de la bande. Il faut décider si les fichiers externes accompagnent ce film incrusté, en recommandant de ne pas les activer, ou une version sans incrustation.
2. **Phrase 3 en SRT dans VLC.** Elle tient sur deux lignes et dépasse au-dessus de la bande. En VTT, VLC l’affiche sur une ligne, en plus petit.
3. **QuickTime.** Si QuickTime doit servir, la chaîne devra produire une piste de sous-titres intégrée (`mov_text`). Les fichiers SRT et VTT seuls ne suffisent pas.

## Limites

- Les captures sont prises à l’arrêt sur image, à 5 instants. Elles ne prouvent pas le minutage à l’image près au début et à la fin de chaque phrase.
- Personne n’a écouté pendant le test. La concordance avec la voix repose sur les horodatages de la fiche, déjà relus à l’écoute pour #36.
- Le test ne vaut pas pour un lecteur web, une plateforme de diffusion ou un autre système.
