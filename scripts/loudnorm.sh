#!/usr/bin/env bash
# Normalize a rendered Reel's audio to -14 LUFS (Instagram's playback level), video copied untouched.
# Usage: loudnorm.sh <in.mp4> <out.mp4>
set -euo pipefail
ffmpeg -v error -y -i "$1" -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$2"
echo "$2"
