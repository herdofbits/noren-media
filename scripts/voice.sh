#!/usr/bin/env bash
# Finish a Reel that has Phil's voice: his voice chain, then exact loudness. Video is copied untouched.
# Chain = version B, picked by Phil 2026-11-12: EQ and light compression, no pitch change.
# Two-pass loudnorm to -14 LUFS (one pass drifted to -16 on some Reels). Run once per render: a second pass doubles the EQ.
# Usage: voice.sh <in.mp4> <out.mp4>
set -euo pipefail
# The +3 dB top shelf was set for a dull recording. On a bright one (5 to 10 kHz above -20 dB of the
# voice) it makes the s sounds harsh, so swap it for a cut and a stronger de-esser.
B=$(ffmpeg -v error -i "$1" -ac 1 -ar 48000 -f s16le - | python3 -c "
import sys,numpy as np
x=np.frombuffer(sys.stdin.buffer.read(),np.int16)/32768;n=2048
p=np.abs(np.fft.rfft(np.array([x[i:i+n]*np.hanning(n) for i in range(0,len(x)-n,n)])))**2;e=p.sum(1);p=p[e>np.percentile(e,50)].mean(0);q=np.fft.rfftfreq(n,1/48000)
print(int(round(10*np.log10(p[(q>=5000)&(q<10000)].sum()/p.sum()))))")
if [ "$B" -gt -20 ]; then TOP="treble=g=-9:f=6500,deesser=i=0.7:m=0.8:f=0.3"; echo "bright recording ($B dB): de-essed"; else TOP="treble=g=3:f=8000,deesser=i=0.2"; fi
CHAIN="highpass=f=80,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=1:g=5,$TOP,acompressor=threshold=-20dB:ratio=3:attack=8:release=150:makeup=2"
N="loudnorm=I=-14:TP=-1.5:LRA=11"
J=$(ffmpeg -hide_banner -i "$1" -af "$CHAIN,$N:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
GAIN=$(python3 -c "print(round(-14-($(g input_i)),2))")
# The limiter takes some level off peaky takes, so measure the result and correct the gain.
for k in 1 2 3; do
  ffmpeg -v error -y -i "$1" -c:v copy -af "$CHAIN,volume=${GAIN}dB,alimiter=limit=0.78:attack=3:release=60:level=false" -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$2"
  J=$(ffmpeg -hide_banner -i "$2" -af "$N:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
  OUT=$(g input_i); GAIN=$(python3 -c "print(round($GAIN+(-14-($OUT)),2))")
  python3 -c "import sys;sys.exit(abs(-14-($OUT))>0.4)" && break
done
echo "loudness $OUT LUFS, peak $(g input_tp) dBTP"
