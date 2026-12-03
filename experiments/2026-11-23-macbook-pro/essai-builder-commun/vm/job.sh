#!/bin/bash
# usage : job.sh fichier.ps1 [delai] : pousse le job dans la VM, attend sa sortie, l'affiche.
UT=/Applications/UTM.app/Contents/MacOS/utmctl
f="$1"; t="${2:-60}"; n="j$(date +%s%N | cut -c1-13)"
{ echo '. C:\Users\Public\ff\lib.ps1'; cat "$f"; } > ${TMPDIR:-/tmp}/ff-$n.ps1
$UT file push pac-windows "C:\\Users\\Public\\ff\\jobs\\$n.ps1" < ${TMPDIR:-/tmp}/ff-$n.ps1 || exit 2
rm -f ${TMPDIR:-/tmp}/ff-$n.ps1
for i in $(seq 1 $t); do
  out=$($UT file pull pac-windows "C:\\Users\\Public\\ff\\jobs\\$n.out" 2>/dev/null)
  if printf "%s" "$out" | grep -q "^FIN "; then echo "$out"; printf "%s" "$out" | grep -q "^FIN OK" && exit 0 || exit 3; fi
  sleep 1
done
echo "DELAI DEPASSE $n"; exit 1
