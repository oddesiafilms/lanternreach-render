#!/bin/bash
# builds the helper programs and writes out the parts of the scene that never move
set -e; cd "$(dirname "$0")"; F="-O3 -march=native -ffast-math -w -pthread"; mkdir -p data
for s in sea hall; do for p in export post; do g++ $F -o src/$s/$p src/$s/$p.cpp; done; src/$s/export static data > /dev/null 2>&1; done; src/hall/export frame data 0 > /dev/null 2>&1; mv data/hdyn.bin data/hdoors.bin; ls data | wc -l
