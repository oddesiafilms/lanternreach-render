#!/usr/bin/env bash
# Renders the whole film on one computer, one second at a time. Stop it whenever you like: finished seconds are kept.
# usage: scripts/render_local.sh [width] [samples] [output folder]
set -euo pipefail
W="${1:-1920}"; S="${2:-12}"; O="${3:-out}"; mkdir -p "$O"
[ -f "$O/score.wav" ] || ./zerohour audio --out "$O/score.wav"
for c in $(seq 0 119); do f="$O/$(printf 'sec_%03d.mp4' "$c")"; [ -f "$f" ] || ./zerohour render --frames $((c*24)) $((c*24+24)) --w "$W" --spp "$S" --crf 8 --out "$f"; done
scripts/join.sh "$O" "$O/score.wav" "$O/ZERO HOUR.mp4" 17
