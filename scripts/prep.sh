#!/usr/bin/env bash
# Cut a section of a source clip into an SDR, 1080x1920, 30 fps H.264 proxy for the studio.
# Handles HLG/PQ HDR (Pixel, iPhone) by tone mapping, rotation, and landscape sources (centre crop).
# Usage: prep.sh <src path or URL> <start s> <duration s> <out.mp4> [crop_y 0..1, default 0.5]
set -euo pipefail
SRC="$1"; SS="$2"; T="$3"; OUT="$4"; CY="${5:-0.5}"
TRC=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$SRC" | head -1)
if [[ "$TRC" == "arib-std-b67" || "$TRC" == "smpte2084" ]]; then
  TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
else
  TM=""
fi
# Fill 1080x1920: scale to cover, crop with vertical focus CY.
FIT="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)/2:(ih-1920)*${CY}"
ffmpeg -v error -y -ss "$SS" -i "$SRC" -t "$T" \
  -vf "${TM}${FIT},fps=30,setsar=1" \
  -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
echo "$OUT"
