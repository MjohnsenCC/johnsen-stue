#!/bin/bash
# renders the five photo viewpoints two at a time and lays them next to the photos: five.sh <tag> [extra query]
cd "$(dirname "$0")"; W=${WORK:-$(cd ../.. && pwd)/work}; S=${3:-756x1008}; P=../../.venv/bin/python; [ -x $P ] || P=python3
( for c in w nw n; do node shot.mjs $W/r_$c.png $S "tools/dev/cams.html?cam=$c$2" 2>&1 | grep -v ReadPixels; done ) & ( for c in s e; do node shot.mjs $W/r_$c.png $S "tools/dev/cams.html?cam=$c$2" 2>&1 | grep -v ReadPixels; done ) & wait
$P cmp.py $W/$1_a.jpg w,nw 500 & $P cmp.py $W/$1_b.jpg n,s 500 & $P cmp.py $W/$1_c.jpg e 760 & wait
