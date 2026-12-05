#!/bin/bash
# Captures QuickTime de la copie à piste de sous-titres intégrée, aux mêmes instants que VLC.
S=/private/tmp/claude-501/s/769917194583/scratchpad/st38
osascript -e 'tell application "QuickTime Player" to activate' \
  -e 'tell application "System Events" to tell process "QuickTime Player" to perform action "AXRaise" of window "room-booking-st-fr.mp4"' \
  -e 'delay 1' \
  -e 'tell application "System Events" to tell process "QuickTime Player" to click menu item "Activés" of menu 1 of menu item "Sous-titres" of menu 1 of menu bar item 5 of menu bar 1'
id=$("$S/fenetres" "QuickTime Player" | awk -F'\t' '$4 == "room-booking-st-fr.mp4" {print $1; exit}')
for t in 2.95 4.90 6.60 8.40 11.10; do
  osascript -e "tell application \"QuickTime Player\" to set current time of document \"room-booking-st-fr.mp4\" to $t"
  sleep 2
  screencapture -x -o -l "$id" "$S/qt-integre-$t.png" && echo "capture $t"
done
