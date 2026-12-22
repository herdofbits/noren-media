#!/usr/bin/env python3
"""Talking-head Reel: cut list + word timings -> studio props.
Usage: build_props.py spec.json > props.json   (run from studio/)
spec = {
  "sources": {"a": {"src": "clips/x.mp4", "words": "reels-src/x.words.json"}, ...},
  "cuts": [["a", start, end, {"fadeOut": 1}], ...],  # seconds in that proxy, in order; optional per-cut fades (frames)
  "hook": {"text": "...", "red": ["TOKYO."], "until_cut": 0},  # hook over cuts 0..N, no captions under it
  "red": ["NEW", "YORK."], "max_words": 4, "punch": 1.08,
  "captionY": 1450, "hookY": 1250, "endCard": {...}, "fix": {"Ryokan": "ryokan"},
  "snap": true                               # move cut points to real silence (default on);
                                             # unreliable on windy or lake audio: set false and hand-set cuts
}
Whisper word times run short at word ends, so every cut is snapped: the end moves forward to
the first 60 ms of quiet (up to 0.35 s), the start moves back to the last quiet before speech
(up to 0.25 s). Captions come from the spoken words inside each cut, so text stays word for word."""
import json, os, subprocess, sys
import numpy as np

spec = json.load(open(sys.argv[1]))
root = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[1])))  # repo root
fix, maxw = spec.get('fix', {}), spec.get('max_words', 4)
SR, HOP = 16000, 0.01

def load(src):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join('public', src), '-ac', '1',
                          '-ar', str(SR), '-f', 's16le', '-'], check=True, capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    n = int(HOP * SR); k = len(x) // n
    rms = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    return db, np.percentile(db, 90) - 30   # quiet = 30 dB under speech level

srcs = {}
for key, v in spec['sources'].items():
    db, th = load(v['src'])
    words = json.load(open(os.path.join(root, v['words'])))['words']
    srcs[key] = dict(v, db=db, th=th, words=words)

def snap_end(s, t):
    db, th = s['db'], s['th']; i = int(t / HOP); lim = i + int(0.35 / HOP)
    while i < min(lim, len(db) - 6):
        if (db[i:i + 6] < th).all(): return i * HOP + 0.03
        i += 1
    return t + 0.12

def snap_start(s, t):
    db, th = s['db'], s['th']; i = int(t / HOP); lim = max(0, i - int(0.25 / HOP))
    while i > lim:
        if (db[i - 4:i] < th).all(): return max(0, i * HOP - 0.03)
        i -= 1
    return max(0, t - 0.08)

FPS = 30
clips, caps, at, at_f = [], [], 0.0, 0
hook = spec.get('hook')
for i, cut in enumerate(spec['cuts']):
    key, s0, e0 = cut[:3]
    opt = cut[3] if len(cut) > 3 else {}
    S = srcs[key]
    s, e = (snap_start(S, s0), snap_end(S, e0)) if spec.get('snap', True) else (s0, e0)
    # Whole frames, placed back to back, so no gap or overlap frame can appear at a cut.
    dur_f = max(1, round((e - s) * FPS))
    dur = dur_f / FPS; at = at_f / FPS
    clips.append({'src': S['src'], 'at': at, 'dur': dur, 'start': round(s, 3),
                  'zoom': spec.get('punch', 1.08) if i % 2 else 1.0,
                  'fadeIn': opt.get('fadeIn', 0), 'fadeOut': opt.get('fadeOut', 0),
                  **({'volume': opt['volume']} if 'volume' in opt else {})})  # hard cuts keep the room tone continuous; add a 1-frame fade only if a cut clicks
    if hook and i <= hook.get('until_cut', 0):
        at_f += dur_f; continue
    ws = [w for w in S['words'] if s0 - 0.02 <= (w['start'] + w['end']) / 2 <= e0
          and w['w'] not in opt.get('drop', [])]  # word midpoint inside the cut; opt drop removes stray edge words
    cur = []
    for j, w in enumerate(ws):
        cur.append(w)
        nxt = ws[j + 1] if j + 1 < len(ws) else None
        if w['w'][-1:] in '.,?!' or len(cur) >= maxw or nxt is None or nxt['start'] - w['end'] > 0.35:
            text = ' '.join(t for t in (fix.get(x['w'], x['w']) for x in cur) if t)
            if not caps or caps[-1]['text'][-1:] in '.?!':
                text = text[:1].upper() + text[1:]
            st = at + max(0, cur[0]['start'] - s)
            en = at + min(dur, (nxt['start'] if nxt else e) - s)
            caps.append({'text': text, 'start': round(st, 3), 'end': round(en, 3), 'red': spec.get('red', [])})
            cur = []
    at_f += dur_f
# Merge one-word fragments split by a cut into the next line ("of" + "tourists.").
m = []
for c in caps:
    if c.get('style') == 'title': m.append(c); continue
    lone_prev = m and len(m[-1]['text'].split()) == 1 and m[-1]['text'][-1:] not in '.?!,'
    lone_next = m and len(c['text'].split()) == 1 and m[-1]['text'][-1:] not in '.?!,' and len(m[-1]['text'].split()) < 6
    if (lone_prev or lone_next) and c.get('style') != 'hook' and c['start'] - m[-1]['end'] < 0.1:
        m[-1] = dict(m[-1], text=m[-1]['text'] + ' ' + c['text'], end=c['end'])
    else:
        m.append(c)
caps = m
if hook:
    end = sum(c['dur'] for c in clips[:hook.get('until_cut', 0) + 1])
    caps.insert(0, {'text': hook['text'], 'start': 0, 'end': round(end, 3), 'red': hook.get('red', []), 'style': 'hook'})
# Cutaways: muted b-roll laid over the talking head while his voice keeps running.
# spec "broll": [{"src": "clips/x.mp4", "start": s, "cut": i, "offset": s, "dur": s}] (offset from cut i's start)
cut_at = [c['at'] for c in clips]
cut_dur = [c['dur'] for c in clips]
for b in spec.get('broll', []):
    bat_f = round((cut_at[b['cut']] + b.get('offset', 0)) * FPS)
    if b['dur'] == 'rest':   # cover the rest of the cut exactly, so no A-roll frames flash through
        bd_f = round((cut_at[b['cut']] + cut_dur[b['cut']]) * FPS) - bat_f
    else:
        bd_f = round(b['dur'] * FPS)
    clips.append({'src': b['src'], 'at': bat_f / FPS, 'dur': bd_f / FPS, 'start': b.get('start', 0),
                  'volume': 0, 'zoom': b.get('zoom', 1.0)})
# Title cards: on-screen words that aren't speech (a place name over a cutaway), shown over a whole cut.
for t in spec.get('titles', []):
    caps.append({'text': t['text'], 'start': cut_at[t['cut']], 'end': cut_at[t['cut']] + cut_dur[t['cut']],
                 'red': t.get('red', [t['text'].upper()]), 'style': 'title', 'box': t.get('box', True)})
for b in spec.get('broll', []):
    if b.get('boxCaptions'):
        a0 = cut_at[b['cut']] + b.get('offset', 0)
        a1 = cut_at[b['cut']] + cut_dur[b['cut']] if b['dur'] == 'rest' else a0 + b['dur']
        for c in caps:
            if c.get('style') not in ('hook', 'title') and c['start'] < a1 - 0.05 and c['end'] > a0 + 0.05:
                c['box'] = True
if spec.get('titleY'): pass
props = {'clips': clips, 'captions': caps, 'titleY': spec.get('titleY', 860), 'captionY': spec.get('captionY', 1450), 'hookY': spec.get('hookY', 1250)}
if spec.get('endCard'): props['endCard'] = spec['endCard']
json.dump(props, sys.stdout, indent=1, ensure_ascii=False)
