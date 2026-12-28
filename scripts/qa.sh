#!/usr/bin/env bash
# QA a finished Reel. Prints duration, whiteout and black frames, loudness, and writes a contact sheet.
# Usage: qa.sh <reel.mp4> [max_seconds, default 20] [sheet.jpg]
set -uo pipefail
F="$1"; MAX="${2:-20}"; SHEET="${3:-/tmp/$(basename "${F%.mp4}")-sheet.jpg}"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")
echo "duration: $D s (max $MAX)"; awk "BEGIN{exit !($D>=$MAX)}" && echo "FAIL: too long"
Y=$(mktemp)
ffmpeg -v error -i "$F" -vf "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=$Y" -f null - 
NF=$(grep -c 'YAVG=' "$Y")
echo "frames measured: $NF"
[ "$NF" -eq 0 ] && echo "FAIL: QA could not read frame brightness"
W=$(grep -o 'YAVG=[0-9.]*' "$Y" | cut -d= -f2 | awk '$1>222{n++} $1<16{b++} END{print n+0, b+0}')
echo "whiteout frames (YAVG>222): ${W% *}   black frames (YAVG<16): ${W#* }"
[ "${W% *}" -gt 0 ] && echo "FAIL: whiteout frames"
# Flash frames: one frame far darker or brighter than both neighbours (a gap at a cut renders as navy).
grep -o 'YAVG=[0-9.]*' "$Y" | cut -d= -f2 | awk '{y[NR]=$1} END{for(i=2;i<NR;i++){a=y[i-1];b=y[i+1];m=(a<b?a:b);M=(a>b?a:b); if((y[i]<0.6*m) || (y[i]>1.6*M && y[i]>60)) {printf "FAIL: flash frame %d (%.3f s) YAVG %.1f vs %.1f/%.1f\n", i-1, (i-1)/30, y[i], a, b; n++}} if(!n) print "flash frames: none"}'
rm -f "$Y"
L=$(ffmpeg -v info -i "$F" -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | tail -1 | awk "{print \$2}")
[ -n "$L" ] && echo "integrated loudness: ${L} LUFS (target -14)"
[ -n "$L" ] && awk "BEGIN{exit !($L < -15 || $L > -13)}" && echo "FAIL loudness is off target: run scripts/voice.sh (voice) or scripts/loudnorm.sh (no voice)" || true
N=8; ffmpeg -v error -y -i "$F" -vf "fps=$N/$D,scale=270:-1,tile=${N}x1" -frames:v 1 "$SHEET" && echo "sheet: $SHEET"
