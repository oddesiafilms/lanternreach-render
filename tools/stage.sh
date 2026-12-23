#!/bin/bash
# Runs part of a kit's own render.sh, unchanged, so the picture settings always come from the kit.
#   stage.sh prepare KIT          build the programs and work out the lighting, render nothing
#   stage.sh render  KIT N OF     render every OF-th piece, starting from piece N (counting from 0)
set -e
MODE=$1; KIT=$2; export SHARD_N=${3:-0} SHARD_OF=${4:-1}
D="$(cd "$(dirname "$0")/.." && pwd)/kits/$KIT"; [ -f "$D/render.sh" ] || { echo "no kit called $KIT"; exit 1; }
grep -q '^xargs ' "$D/render.sh" && grep -q '^N=' "$D/render.sh" || { echo "this kit's render.sh is laid out differently, stage.sh needs updating"; exit 1; }
if [ "$MODE" = prepare ]; then sed '/^xargs /,$d' "$D/render.sh" > "$D/.stage.sh"
else sed -e '/^N=/,$d' -e '/^xargs /i awk "(NR-1)%$SHARD_OF==$SHARD_N" out/jobs.txt > out/jobs.tmp \&\& mv out/jobs.tmp out/jobs.txt; TOTAL=$(wc -l < out/jobs.txt); export TOTAL; echo "this machine has $TOTAL pieces"' "$D/render.sh" > "$D/.stage.sh"; fi
bash "$D/.stage.sh"
if [ "$MODE" = render ]; then
  while read -r s a b f; do [ -f "$D/out/parts/$f" ] || { echo "piece $f is missing"; exit 1; }
    n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$D/out/parts/$f" | tr -dc 0-9); [ "$n" = "$((b-a))" ] || { echo "piece $f has $n frames, should be $((b-a))"; exit 1; }
  done < "$D/out/jobs.txt"; echo "all pieces on this machine are complete"
fi
