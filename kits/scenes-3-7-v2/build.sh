#!/bin/bash
# builds the helper programs, writes out what never moves, and works out the cloth (the hall's kit next door must be built too)
set -e; cd "$(dirname "$0")"; F="-O3 -march=native -ffast-math -w -pthread"; mkdir -p data; cp bodies/* data/
[ -f ../scenes-1-2-v2/data/static.bin ] && [ -x ../scenes-1-2-v2/src/hall/export ] || bash ../scenes-1-2-v2/build.sh
python3 src/mkend.py; for p in export post libx postlib towx posttow endx endpost; do g++ $F -I../scenes-1-2-v2/src/sea -o src/$p src/$p.cpp; done; src/export static data; src/export sim data; src/libx static data; src/towx static data; ls data | wc -l
