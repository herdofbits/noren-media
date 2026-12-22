#!/usr/bin/env python3
"""Automated checks for a finished Reel. Free computer time, so the reviewer agent only judges taste.
Usage: check.py <reel.mp4> <spec.json> <caption.md>   (run from the repo root or studio/)
Rebuilds the props from the spec, then checks:
  1. Words: re-transcribes the render and diffs it against the on-screen captions.
  2. Cuts: at every spoken cut, word still running at the cut, room-tone dropouts, clicks.
  3. Dead air: gaps over 0.4 s between spoken words (end card excluded).
  4. Flash frames: 1-2 frame blips that differ from both neighbours (A-roll leaking at a cutaway).
  5. Copy: banned words, em-dashes, emoji, hashtag count, "ski" alone, end-card ask vs caption.
Prints PASS/FAIL lines and exits 1 on any FAIL."""
import difflib, json, os, re, subprocess, sys
import numpy as np

reel, spec_p, cap_p = (os.path.abspath(a) for a in sys.argv[1:4])
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
studio = os.path.join(repo, 'studio')
fails = []
def ok(msg): print('PASS', msg)
def bad(msg): print('FAIL', msg); fails.append(msg)

props = json.loads(subprocess.run([sys.executable, os.path.join(repo, 'scripts/build_props.py'), spec_p],
                                  cwd=studio, check=True, capture_output=True, text=True).stdout)
spec = json.load(open(spec_p))
FPS, SR = 30, 16000

# ---- audio
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', reel, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                     check=True, capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
def db(seg): return 20 * np.log10(np.sqrt((seg ** 2).mean() + 1e-12))
win = int(0.01 * SR)
env = np.array([db(x[i:i + win]) for i in range(0, len(x) - win, win)])  # 10 ms steps
speech = np.percentile(env, 90)

aroll = [c for c in props['clips'] if c.get('volume', 1) != 0]
body_end = max(c['at'] + c['dur'] for c in aroll)

# 1. words
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get('WHISPER_MODEL', 'small.en'), device='cpu', compute_type='int8')
segs, _ = m.transcribe(x, word_timestamps=True, vad_filter=False, beam_size=5)
heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
norm = lambda t: [re.sub(r"[^a-z0-9']", '', w.lower()) for w in re.split(r'[\s-]+', t) if re.sub(r"[^a-z0-9']", '', w.lower())]
shown = ' '.join(c['text'] for c in props['captions'] if c.get('style') not in ('hook', 'title'))  # titles aren't speech
hook = next((c['text'] for c in props['captions'] if c.get('style') == 'hook'), '')
want, got = norm(hook + ' ' + shown), norm(' '.join(w for w, _, _ in heard))
sm = difflib.SequenceMatcher(a=want, b=got, autojunk=False)
diffs = [(op, ' '.join(want[i1:i2]), ' '.join(got[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
# Whisper style differences that aren't real (contractions, U.S. spelling) are tolerated when short.
real = [d for d in diffs if not (len(d[1].split()) <= 1 and len(d[2].split()) <= 2 and sm.ratio() > 0.9)]
print(f'INFO heard: {" ".join(w for w, _, _ in heard)}')
if real: bad('words differ from captions: ' + '; '.join(f'screen "{a}" vs heard "{b}"' for _, a, b in real))
else: ok(f'captions match speech (similarity {sm.ratio():.2f})')

# 2. cuts
for c in aroll[1:]:
    t = c['at']; i = int(t / 0.01)
    pre = env[max(0, i - 3):i]; post = env[i:i + 3]
    if len(pre) and pre.max() > speech - 8 and len(post) and post.max() < speech - 20:
        bad(f'cut at {t:.2f}s: speech still at full level right before the cut (word likely chopped)')
    s0 = int(t * SR)
    seg = x[max(0, s0 - 800):s0 + 800]
    jump = np.abs(np.diff(seg)).max() if len(seg) > 1 else 0
    ref = np.percentile(np.abs(np.diff(x[:int(body_end * SR)])), 99.9)
    if jump > 3 * ref: bad(f'cut at {t:.2f}s: click (sample jump {jump / ref:.1f}x normal)')
silent = env < -70
run = 0
for i, s in enumerate(silent):
    t = i * 0.01
    if s and t < body_end - 0.3: run += 1
    else:
        t0 = t - run * 0.01
        if run >= 8 and t0 > 0.05: bad(f'room-tone dropout of {run * 10} ms at {t0:.2f}s')
        elif run >= 2 and t0 > 0.05: print(f'WARN short room-tone dip of {run * 10} ms at {t0:.2f}s (inaudible on a phone under 80 ms)')
        run = 0
if not [f for f in fails if 'cut at' in f or 'dropout' in f]: ok(f'{len(aroll) - 1} spoken cuts clean (no chopped words, clicks or dropouts)')

# 3. dead air
titles = [(c['start'], c['end']) for c in props['captions'] if c.get('style') == 'title']
gaps = [(a[2], b[1]) for a, b in zip(heard, heard[1:]) if b[1] - a[2] > 0.4 and b[1] < body_end
        and not any(t0 - 0.3 <= a[2] and b[1] <= t1 + 0.6 for t0, t1 in titles)]  # a title card is a planned beat
for g in gaps: bad(f'dead air {g[1] - g[0]:.2f}s at {g[0]:.2f}s')
if not gaps: ok('no gaps over 0.4 s between words')

# 4. flash frames
W, H = 32, 56
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', reel, '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'],
                     check=True, capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = lambda a, b: np.abs(f[a] - f[b]).mean()
flash = []
cuts_v = [i for i in range(1, len(f)) if d(i - 1, i) > 25]   # visual hard cuts
for a, b in zip(cuts_v, cuts_v[1:]):
    if b - a <= 2: flash.append((a, b - a))   # two hard cuts within 2 frames = a 1-2 frame blip
for i, k in flash: bad(f'flash: {k} frame(s) at {i / FPS:.2f}s differ from both sides')
if not flash: ok('no flash frames at cuts or cutaways')

# 5. copy
cap = open(cap_p).read()
body = cap.split('Caption:', 1)[-1].split('Location:', 1)[0]
banned = ['curated', 'bucket list', 'elevate', 'unforgettable', 'seamless', 'wanderlust', 'off the beaten path', 'once in a lifetime']
texts = {'caption': body, 'screen': hook + ' ' + shown + ' ' + (props.get('endCard') or {}).get('text', '')}
for name, t in texts.items():
    for b in banned:
        if b in t.lower(): bad(f'{name}: banned word "{b}"')
    if '\u2014' in t or '\u2013' in t: bad(f'{name}: em or en dash')
    if re.search(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]', t): bad(f'{name}: emoji')
    if re.search(r'\bski\b(?!\s*(pass|resort|trip|season|lift|day|week|town|area|run|slope))', t, re.I) and 'skiers and riders' not in t.lower():
        print(f'WARN {name}: "ski" alone; make sure it doesn\'t shut out snowboarders')
tags = re.findall(r'#\w+', body)
if len(tags) != 4: bad(f'caption has {len(tags)} hashtags (want 4)')
ec = (props.get('endCard') or {}).get('text', '')
if ec and norm(ec)[:4] != norm(body)[0:0] and ' '.join(norm(ec)) not in ' '.join(norm(body)):
    bad(f'end card ask "{ec}" is not in the caption')
if not [x for x in fails if x.startswith(('caption', 'screen', 'end card'))] and len(tags) == 4: ok('copy rules')

print('RESULT', 'FAIL' if fails else 'PASS', f'({len(fails)} issue(s))')
sys.exit(1 if fails else 0)
