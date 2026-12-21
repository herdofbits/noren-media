#!/usr/bin/env python3
"""Talking-head Reel: cut list + word timings -> studio props.
Usage: build_props.py spec.json > props.json
spec = {
  "src": "clips/x.mp4", "words": "/path/words.json",
  "cuts": [[src_start, src_end], ...],         # seconds in the proxy, in order
  "hook": {"text": "...", "red": ["TOKYO"], "until_cut": 0},  # hook card over cut N; no captions under it
  "red": ["NEW", "YORK"], "max_words": 4,
  "punch": 1.08,                                # alternate zoom on jump cuts
  "captionY": 1450, "hookY": 380, "endCard": {...}, "fix": {"touristed": "touristed"}
}
Captions are built from the spoken words inside each cut, so on-screen text stays word for word."""
import json, sys
spec = json.load(open(sys.argv[1]))
words = json.load(open(spec['words']))['words']
fix = spec.get('fix', {})
maxw = spec.get('max_words', 4)
clips, caps, at = [], [], 0.0
hook = spec.get('hook')
for i, (s, e) in enumerate(spec['cuts']):
    dur = round(e - s, 3)
    clips.append({'src': spec['src'], 'at': round(at, 3), 'dur': dur, 'start': s,
                  'zoom': spec.get('punch', 1.08) if i % 2 else 1.0})
    if hook and i <= hook.get('until_cut', 0):
        at += dur; continue
    ws = [w for w in words if w['start'] >= s - 0.05 and w['end'] <= e + 0.05]
    cur = []
    for j, w in enumerate(ws):
        cur.append(w)
        nxt = ws[j + 1] if j + 1 < len(ws) else None
        if w['w'][-1:] in '.,?!' or len(cur) >= maxw or nxt is None or nxt['start'] - w['end'] > 0.35:
            text = ' '.join(fix.get(x['w'], x['w']) for x in cur)
            if not caps or caps[-1]['text'][-1:] in '.?!' or cur[0] is ws[0]:
                text = text[:1].upper() + text[1:]
            st = at + max(0, cur[0]['start'] - s)
            en = at + min(dur, (nxt['start'] if nxt else e) - s)
            caps.append({'text': text, 'start': round(st, 3), 'end': round(en, 3), 'red': spec.get('red', [])})
            cur = []
    at += dur
if hook:
    end = sum(e - s for s, e in spec['cuts'][:hook.get('until_cut', 0) + 1])
    caps.insert(0, {'text': hook['text'], 'start': 0, 'end': round(end, 3), 'red': hook.get('red', []), 'style': 'hook'})
props = {'clips': clips, 'captions': caps, 'captionY': spec.get('captionY', 1450), 'hookY': spec.get('hookY', 380)}
if spec.get('endCard'): props['endCard'] = spec['endCard']
json.dump(props, sys.stdout, indent=1, ensure_ascii=False)
