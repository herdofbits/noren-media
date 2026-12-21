#!/usr/bin/env bash
# QA a finished Reel. Prints duration, whiteout and black frames, loudness, and writes a contact sheet.
# Usage: qa.sh <reel.mp4> [max_seconds, default 20] [sheet.jpg]
set -uo pipefail
F="$1"; MAX="${2:-20}"; SHEET="${3:-${F%.mp4}-sheet.jpg}"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")
echo "duration: $D s (max $MAX)"; awk "BEGIN{exit !($D>=$MAX)}" && echo "FAIL: too long"
W=$(ffmpeg -v error -i "$F" -vf "signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 | grep -o 'YAVG=[0-9.]*' | awk -F= '$2>222{n++} $2<16{b++} END{print n+0, b+0}')
echo "whiteout frames (YAVG>222): ${W% *}   black frames (YAVG<16): ${W#* }"
[ "${W% *}" -gt 0 ] && echo "FAIL: whiteout frames"
# Flash frames: a single frame far darker or brighter than both neighbours (gaps at cuts render as navy).
ffmpeg -v error -i "$F" -vf "signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 | grep -o 'YAVG=[0-9.]*' | cut -d= -f2 | awk '{y[NR]=$1} END{for(i=2;i<NR;i++){a=y[i-1];b=y[i+1];m=(a<b?a:b);M=(a>b?a:b); if((y[i]<0.6*m) || (y[i]>1.6*M && y[i]>60)) {printf "FAIL: flash frame %d (%.3f s) YAVG %.1f vs %.1f/%.1f\n", i-1, (i-1)/30, y[i], a, b; n++}} if(!n) print "flash frames: none"}' 
L=$(ffmpeg -v info -i "$F" -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | tail -1 | awk "{print \$2}")
[ -n "$L" ] && echo "integrated loudness: ${L} LUFS (target about -14)"
N=8; ffmpeg -v error -y -i "$F" -vf "fps=$N/$D,scale=270:-1,tile=${N}x1" -frames:v 1 "$SHEET" && echo "sheet: $SHEET"
