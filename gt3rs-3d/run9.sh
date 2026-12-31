#!/bin/bash
cd "$(dirname "$0")"; N=$(../bl/bin/python -c "import plan9;print(len(plan9.todo()))")
for k in $(seq 1 12); do
  [ $(ls fin9/*.ok 2>/dev/null | wc -l) -ge $N ] && break
  for l in $(find fin9 -name '*.lock' -mmin +10 2>/dev/null); do [ -f "${l%.lock}.ok" ] || rm "$l"; done
  ../bl/bin/python anim9.py fin9 20 864 1536 $1 >> fin9_$1.log 2>&1; echo "exit $?" >> fin9_$1.log; sleep 30
done
[ $(ls fin9/*.ok | wc -l) -ge $N ] && touch fin9/fertig
