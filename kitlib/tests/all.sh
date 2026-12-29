#!/bin/sh
# runs the test files of a change: all.sh = the areas touched since the last commit (pick.py says which and why; care.py save runs the same); all.sh full = every area, once on the final state of a large change;
# all.sh guard keep = these areas, while repairing; all.sh kitlib/scan.py = the areas that file touches. Up to 14 files at a time (45 at once made browsers and FFmpeg give up; MEDIA_TESTS=6: fewer), the long ones in parts; prints only what failed.
# Exit codes: 0 all green or nothing to run, 1 something failed, 2 no such area, or pick.py could not say. The page of the dashboard: ui.py
cd "$(dirname "$0")" || exit 2
O=$(mktemp -d); T0=$(date +%s)
one() { n=$1; shift; echo "python -X utf8 $*" | tr '\n' ' ' >"$O/$n.again"; while [ "$(jobs -rp | wc -l)" -ge "${MEDIA_TESTS:-14}" ]; do sleep 0.3; done; ( python -X utf8 "$@" >"$O/$n" 2>&1; echo $? >"$O/$n.code" ) & }
P=$*
case "$P" in
  full) P="*" ;;
  ""|*/*) python -X utf8 pick.py "$@" >"$O/pick" || exit 2; P=$(head -1 "$O/pick" | tr -d '\r'); echo "areas: ${P:-none}"; sed 1d "$O/pick"; [ "$P" ] || exit 0 ;;
esac
set -f; L=; for p in $P; do L="$L test_$p.py"; done; set +f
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
