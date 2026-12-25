#!/usr/bin/env bash
# Joins the 120 one-second pieces, adds the score, encodes the film once.  join.sh <folder> <score.wav> <out.mp4> <crf>
set -euo pipefail
cd "$1"; L=list.txt; : > $L; n=0; for c in $(seq 0 119); do f=$(printf 'sec_%03d.mp4' "$c"); if [ -f "$f" ]; then echo "file '$f'" >> $L; n=$((n+1)); else echo "missing $f"; fi; done; [ "$n" = 120 ] || [ "${PARTIAL:-0}" = 1 ] || { echo "only $n of 120 pieces"; exit 1; }; cd - >/dev/null
ffmpeg -y -loglevel error -f concat -safe 0 -i "$1/$L" -i "$2" -map 0:v -map 1:a -frames:v 2880 -c:v libx264 -preset slow -crf "$4" -maxrate 38M -bufsize 60M -profile:v high -level 4.2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 24 -c:a aac -b:a 320k -t 120 -movflags +faststart "$3"
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration -show_entries format=duration,size -of default=nw=1 "$3"
