#!/bin/sh
# every test file at the same time, the long ones in two halves; prints only what failed
cd "$(dirname "$0")" || exit 2
O=$(mktemp -d); T0=$(date +%s)
one() { n=$1; shift; ( python -X utf8 "$@" >"$O/$n" 2>&1; echo $? >"$O/$n.code" ) & }
for f in test_*.py; do
  case $f in
    test_flow.py|test_look.py|test_film.py|test_manga.py)
      N=$(grep -o 'def test_[a-z_0-9]*' $f | cut -c5- | sed 's/^/T./')
      one "$f-1" $f $(echo "$N" | awk 'NR%2==1'); one "$f-2" $f $(echo "$N" | awk 'NR%2==0') ;;
    *) one "$f" $f ;;
  esac
done
wait; bad=0
for c in "$O"/*.code; do n=$(basename "$c" .code); if [ "$(cat "$c")" = 0 ]; then echo "ok   $n $(grep -h '^Ran' "$O/$n")"; else bad=1; echo "FAIL $n"; grep -E '^(FAIL|ERROR|[A-Za-z_.]*(Error|No)\b)' "$O/$n" | cut -c1-400; fi; done
echo "$(( $(date +%s) - T0 )) s"; exit $bad
