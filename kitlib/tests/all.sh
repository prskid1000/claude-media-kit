#!/bin/sh
# every test file, up to 14 at a time (45 at once made browsers and FFmpeg give up), the long ones in three parts; prints only what failed. all.sh guard keep: only these, while repairing; all of them before a save
cd "$(dirname "$0")" || exit 2
O=$(mktemp -d); T0=$(date +%s)
one() { n=$1; shift; echo "python -X utf8 $*" | tr '\n' ' ' >"$O/$n.again"; while [ "$(jobs -rp | wc -l)" -ge 14 ]; do sleep 0.3; done; ( python -X utf8 "$@" >"$O/$n" 2>&1; echo $? >"$O/$n.code" ) & }
P=${*:-"*"}; set -f; L=; for p in $P; do L="$L test_$p.py"; done; set +f
for f in $L; do
  [ -f "$f" ] || { echo "no $f"; exit 2; }
  case $f in
    test_flow.py|test_look.py|test_film.py|test_manga.py|test_cutting.py|test_studio.py|test_setup.py)
      N=$(awk '/^class /{split($2,c,"("); k=c[1]} /^ +def test_/{split($2,m,"("); print k "." m[1]}' $f)
      one "$f-1" $f $(echo "$N" | awk 'NR%3==1'); one "$f-2" $f $(echo "$N" | awk 'NR%3==2'); one "$f-3" $f $(echo "$N" | awk 'NR%3==0') ;;
    test_ops.py)   # the operations in six, the rest of it in one
      N=$(awk '/^ +def test_/{split($2,m,"("); print "T." m[1]}' $f)
      for t in $(echo "$N" | grep operations_); do one "$f-${t##*_}" $f $t; done; one "$f-rest" $f $(echo "$N" | grep -v operations_) ;;
    *) one "$f" $f ;;
  esac
done
wait
# what failed runs once more, one after the other: a full PC breaks tests that are right. The line says so, a real fault fails again
for a in "$O"/*.again; do n=$(basename "$a" .again); c="$O/$n.code"; [ -f "$c" ] || { echo "ended without a word" >>"$O/$n"; echo 1 >"$c"; }; if [ "$(cat "$c")" != 0 ]; then cp "$O/$n" "$O/$n.first"; sh "$O/$n.again" >"$O/$n" 2>&1; echo $? >"$c"; fi; done; bad=0
for c in "$O"/*.code; do n=$(basename "$c" .code); if [ "$(cat "$c")" = 0 ]; then echo "ok   $n $(grep -h '^Ran' "$O/$n")$([ -f "$O/$n.first" ] && echo " SECOND TRY, first: $(grep -hE '^(FAIL|ERROR|[A-Za-z_.]*Error)' "$O/$n.first" | head -2 | cut -c1-200 | tr '\n' ' ')")"; else bad=1; echo "FAIL $n"; grep -E '^(FAIL|ERROR|[A-Za-z_.]*(Error|No)\b)' "$O/$n" | cut -c1-400; fi; done
echo "$(( $(date +%s) - T0 )) s"; exit $bad
