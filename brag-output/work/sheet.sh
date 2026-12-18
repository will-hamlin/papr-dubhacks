#!/bin/bash
# sheet.sh out.png cols file...  -> contact sheet at half size
out=$1; cols=$2; shift 2; n=$#; rows=$(( (n + cols - 1) / cols ))
args=(); for f in "$@"; do args+=(-i "$f"); done
ffmpeg -v error -y "${args[@]}" -filter_complex "$(for i in $(seq 0 $((n-1))); do printf '[%d:v]scale=675:540[v%d];' $i $i; done)$(for i in $(seq 0 $((n-1))); do printf '[v%d]' $i; done)xstack=inputs=$n:layout=$(for i in $(seq 0 $((n-1))); do printf '%d_%d' $(( (i%cols)*675 )) $(( (i/cols)*540 )); [ $i -lt $((n-1)) ] && printf '|'; done):fill=black[o]" -map '[o]' "$out"
