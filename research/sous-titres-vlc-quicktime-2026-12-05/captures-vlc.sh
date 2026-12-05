#!/bin/bash
# Captures de la fenêtre VLC à des instants donnés, film et sous-titres externes du même nom.
S=/private/tmp/claude-501/s/769917194583/scratchpad/st38
VLC=/Applications/VLC.app/Contents/MacOS/VLC
for fmt in srt vtt; do
  for t in 2.95 4.90 6.60 8.40 11.10; do
    "$VLC" --no-video-title-show --start-time="$t" --stop-time="$(python3 -c "print($t+0.2)")" --play-and-pause "$S/$fmt/room-booking.mp4" >"$S/vlc-$fmt-$t.log" 2>&1 &
    pid=$!
    sleep 6
    id=$("$S/fenetres" VLC | awk -F'\t' '$4 ~ /^room-booking/ {print $1; exit}')
    if [ -z "$id" ]; then echo "$fmt $t : fenêtre introuvable"; else
      screencapture -x -o -l "$id" "$S/vlc-$fmt-$t.png" && echo "$fmt $t : capture $S/vlc-$fmt-$t.png"
    fi
    kill "$pid"; wait "$pid" 2>/dev/null
    sleep 1
  done
done
