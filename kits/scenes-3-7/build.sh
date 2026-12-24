#!/bin/bash
# Builds scenes 3 to 7 into out/src. The files in src are left alone.
cd "$(dirname "$0")" || exit 1; rm -rf out/src; mkdir -p out; cp -r src out/src; R="$PWD/out/src"
grep -rlZ '/home/claude/lr/' "$R" | xargs -0 sed -i "s#/home/claude/lr/#$R/#g; s#/home/claude/lr\\b#$R#g"
cd "$R" || exit 1; O="-O3 -march=native -ffast-math -std=c++17 -w"; SO="-fPIC -shared -fvisibility=hidden"; bad=0
b(){ echo "building $1"; shift; "$@" || bad=1; }
b "scenes 3 to 6" g++ $O -pthread -o hall/hall11 hall/hall11.cpp
b "ending, observatory" g++ $O $SO -pthread -Ihall -o fin/obs.so fin/obs.cpp
b "ending, castle" g++ $O $SO -I. -o fin/ext.so fin/ext.cpp
b "ending" g++ -O2 -o fin/finale fin/finale.cpp -ldl
if [ -n "$EMBREE" ]; then E="-I$EMBREE/include -L$EMBREE/lib -Wl,-rpath,$EMBREE/lib"; Q="-lembree4 -ltbb -lpthread"; mkdir -p real/run
  b "new look, rooms" g++ -DHALLMODE $O $E -o real/h11 real/hall_r11.cpp $Q
  b "new look, ending, observatory" g++ -DHALLMODE $O $SO $E -o real/fr_obs.so real/fr_obs.cpp $Q
  b "new look, ending, castle" g++ $O $SO $E -o real/fr_ext.so real/fr_ext.cpp $Q
  b "new look, ending" g++ -O2 -o real/fr_finale real/fr_finale.cpp -ldl
fi
[ $bad = 0 ] && echo "all built" || { echo "something did not build"; exit 1; }
