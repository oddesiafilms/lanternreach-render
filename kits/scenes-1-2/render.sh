#!/bin/bash
# Lanternreach scenes 1 and 2 at 1920x1080. Safe to stop and start again: finished pieces are kept.
cd "$(dirname "$0")"; W=${W:-1920}; H=${H:-1080}; NS1=${NS1:-4}; NS2=${NS2:-6}; STEP=${STEP:-10}
mkdir -p out/parts; command -v g++ >/dev/null && command -v ffmpeg >/dev/null || { echo "needs g++ and ffmpeg"; exit 1; }
[ -x src/s1 ] || (cd src && g++ -O3 -march=native -ffast-math -o s1 main11.cpp) || exit 1
[ -x src/hall/s2 ] || (cd src/hall && g++ -O3 -march=native -ffast-math -pthread -o s2 hall5.cpp) || exit 1
[ -f src/hall/hall5.bake ] || { echo "working out the hall's lighting, about a minute"; (cd src/hall && ./s2 still 64 36 1 1.0 /tmp/warm.ppm 2>/dev/null); }
# scene 1: picture frames 0-655 (the program counts from -60). scene 2: frames 0-525
: > out/jobs.txt
for ((a=0;a<656;a+=STEP)); do b=$((a+STEP)); ((b>656)) && b=656; printf "1 %d %d s1_%04d.mp4\n" $((a-60)) $((b-60)) $a; done >> out/jobs.txt
for ((a=0;a<526;a+=STEP)); do b=$((a+STEP)); ((b>526)) && b=526; printf "2 %d %d s2_%04d.mp4\n" $a $b $a; done >> out/jobs.txt
ROOT=$PWD; export ROOT W H NS1 NS2; TOTAL=$(wc -l < out/jobs.txt); export TOTAL
one(){ s=$1; a=$2; b=$3; f=$4; o=$ROOT/out/parts/$f; [ -f "$o" ] && return 0; t=$ROOT/out/parts/tmp_$f; if [ $s = 1 ]; then (cd $ROOT/src && ./s1 video $W $H $NS1 $a $b $t 2>/dev/null); else (cd $ROOT/src/hall && ./s2 video $W $H $NS2 $a $b $t 2>/dev/null); fi; [ -f "$t" ] && mv "$t" "$o"; echo "$(date +%T) $(ls $ROOT/out/parts/s?_*.mp4 2>/dev/null | wc -l)/$TOTAL pieces done"; }
export -f one; rm -f out/parts/tmp_*
xargs -P "$(nproc)" -L 1 bash -c 'one "$@"' _ < out/jobs.txt
N=$(ls out/parts/s?_*.mp4 | wc -l); [ "$N" = "$TOTAL" ] || { echo "only $N of $TOTAL pieces, run this again"; exit 1; }
W=$W H=$H python3 join.py && echo "FINISHED: out/Lanternreach scenes 1 and 2 1080p.mp4"
