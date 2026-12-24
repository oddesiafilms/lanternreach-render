#!/bin/bash
# pieces.sh SCENE FROM TO SAMPLES : draws the pictures on this machine, four runs side by side
S=$1; A=$2; B=$3; N=$4; W=${W:-1920}; H=${H:-1080}; R=/home/claude/lr/real; O=/tmp/pieces; mkdir -p $O
case $S in out) D=$R; X=./out;; gate) D=$R; X=./fr_gatefilm;; hall*) D=$R; X=./h5;; room*|burst) D=$R/run; X=../h11;; fin) D=$R; X=./fr_finale;; intro) D=$R; X=./fr_intro;; *) echo "no scene $S"; exit 1;; esac
P=${P:-$(nproc)}; n=$((B-A)); [ $P -gt $n ] && P=$n; date
for ((i=0;i<P;i++)); do a=$((A+n*i/P)); b=$((A+n*(i+1)/P)); (cd $D && $X video $W $H $N $a $b "$O/$S@$a@$b.tmp.mp4" > /tmp/log$i 2>&1) & done; wait; date
bad=0; for ((i=0;i<P;i++)); do a=$((A+n*i/P)); b=$((A+n*(i+1)/P)); f="$O/$S@$a@$b"; c=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$f.tmp.mp4" 2>/dev/null | tr -dc 0-9)
  if [ "$c" = "$((b-a))" ]; then mv "$f.tmp.mp4" "$f.mp4"; echo "$S $a $b ok"; else echo "$S $a $b has '$c' pictures"; tail -3 /tmp/log$i; bad=1; fi; done; rm -f $O/*tmp*; exit $bad
