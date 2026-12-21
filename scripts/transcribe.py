#!/usr/bin/env python3
"""Word-timed transcript -> caption chunks for the studio.
Usage: transcribe.py <media> [--model small.en] [--max-words 4] > words.json
Prints JSON: {"words":[{w,start,end}], "chunks":[{text,start,end}]}.
Chunks break on punctuation, pauses over 0.35 s, or max words. Captions must match
Phil's voiceover word for word, so edit text only to fix mishearings."""
import json, sys, argparse, subprocess
import numpy as np
from faster_whisper import WhisperModel
ap = argparse.ArgumentParser()
ap.add_argument('media'); ap.add_argument('--model', default='small.en')
ap.add_argument('--max-words', type=int, default=4)
a = ap.parse_args()
m = WhisperModel(a.model, device='cpu', compute_type='int8')
# Decode with ffmpeg (avoids PyAV version clashes).
pcm = subprocess.run(['ffmpeg','-v','error','-i',a.media,'-ac','1','-ar','16000','-f','s16le','-'],
                     check=True, capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
segs, _ = m.transcribe(audio, word_timestamps=True, vad_filter=True, beam_size=5)
words = [{'w': w.word.strip(), 'start': round(w.start, 2), 'end': round(w.end, 2)}
         for s in segs for w in s.words]
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    brk = (w['w'][-1:] in '.,?!' or len(cur) >= a.max_words or nxt is None
           or nxt['start'] - w['end'] > 0.35)
    if brk:
        chunks.append({'text': ' '.join(x['w'] for x in cur), 'start': cur[0]['start'], 'end': cur[-1]['end']})
        cur = []
json.dump({'words': words, 'chunks': chunks}, sys.stdout, indent=1, ensure_ascii=False)
