#!/bin/bash
# ein Prozess: startet nach Absturz neu, raeumt liegengebliebene Sperren weg, bis alle Bilder da sind
N=$(../bl/bin/python -c "import flug;print(len(flug.todo()))")
for k in $(seq 1 12); do
  [ $(ls fin8/*.json 2>/dev/null | wc -l) -ge $N ] && break
  for l in $(find fin8 -name '*.lock' -mmin +8 2>/dev/null); do [ -f "${l%.lock}.json" ] || rm "$l"; done
  ../bl/bin/python anim8.py fin8 24 720 1280 $1 >> fin8_$1.log 2>&1; echo "exit $?" >> fin8_$1.log
  sleep 60
done
[ $(ls fin8/*.json | wc -l) -ge $N ] && touch fin8/fertig
