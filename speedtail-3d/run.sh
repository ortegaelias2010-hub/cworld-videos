#!/bin/bash
# startet nach einem Absturz von selbst weiter
for k in 1 2 3 4 5 6; do [ -f fin/fertig ] && break; ../bl/bin/python anim.py fin 1 14 720 1280 all >> fin.log 2>&1; echo "exit $?" >> fin.log; done
