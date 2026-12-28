---
name: reel-build
description: How to build a Noren Japan Travel Instagram Reel in this repo, from source footage to a QA-checked MP4 in reels/. Use for every Reel: talking-head cuts from Phil's takes, b-roll with captions, photo pans.
---

# Building a Reel

Rules live in the Project's `claude/roles/social.md` (pillars, copy, audio, footage rules). This skill is the method.

## 1. Pick and find the footage
- Search the media Sheets listed in `claude/media-library.md` by topic before scanning anything. Long talking takes have transcripts (e.g. `claude/fuji-take-transcript.md`); pick segments from those.
- Note the Drive id and the seconds you want.

## 2. Prep proxies (SDR, 1080x1920, 30 fps)
```
cd studio
../scripts/prep.sh "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t" <start_s> <dur_s> public/clips/<name>.mp4 [crop_y]
```
- Tone-maps HLG/PQ automatically and fills 9:16 (landscape is centre-cropped; crop_y 0..1 moves the crop).
- Take a few seconds of handle on each side.
- Photos: copy the `.RAW-01.COVER.jpg` (never `.dng`; HEIC via pillow-heif) into `public/clips/`.

## 3. Words
```
python3 ../scripts/transcribe.py public/clips/<name>.mp4 > /tmp/<name>-words.json
```
Gives word timings. On-screen text must be Phil's words exactly; only fix mishearings (spec `fix`).

## 4. Spec
Talking head: write `reels-src/<slug>.json` for `scripts/build_props.py` (see the docstring): the cuts in source seconds, the hook (spoken line, shown from 0.0 over cut 0), red keywords, `captionY` 1450 and `hookY` 1350 so text sits on the chest, not the face, and the end card with the one ask.
- Cut every filler ("I think", "you know", false starts). No gap over 0.4 s. Jump cuts alternate zoom 1.0 / 1.08 automatically.
- Whisper word times can be off by up to 0.3 s. Set every cut point from the audio itself (20 ms RMS around the boundary), not from the words file. Outdoor takes (lake, wind) defeat the auto-snap: set `"snap": false` and hand-set cuts. When a word runs straight into the next one, end the cut in the shallow dip and use `{"fadeOut": 0}`; drop a stray edge word from the captions with `{"drop": ["that"]}`.
- Cutaways: add `broll` entries to the spec (`cut`, `offset`, `dur`, `src`, `start`). Use `"dur": "rest"` for the last cutaway in a cut so it covers to the frame. `boxCaptions: true` on any pale or busy shot. Cutaways must show the place the words name; never put one place's footage under another place's name.
- End the last spoken cut with `{"fadeOut": 6}` so the voice doesn't drop to silence at the end card.
- Japanese names end on a soft vowel (Ru-su-tsu, ryo-kan) that sits 10 to 15 dB under the rest of the word. Find the true end in the audio before cutting, or you clip the last syllable.
- The caption may say more than the video, but it must not promise something the video doesn't say.
- B-roll or photo Reels: write the props JSON directly (`studio/src/types.ts`): clips with `at`/`dur`, `type: image` with `panFrom`/`panTo` for photos, captions at the default `captionY` 1100, `hookY` 720.
```
python3 ../scripts/build_props.py ../reels-src/<slug>.json > /tmp/<slug>-props.json
```

## 5. Render
```
npx remotion render src/index.ts Reel ../reels/<slug>.mp4 --props=/tmp/<slug>-props.json
```
Cuts are hard (no fades) so the room tone stays continuous; an audio fade at a cut leaves an audible dropout. Then finish the audio, always, before QA:
- **Phil's voice in it (talking head or voiceover):** `../scripts/voice.sh ../reels/<slug>.mp4 ../reels/<slug>.v.mp4 && mv ../reels/<slug>.v.mp4 ../reels/<slug>.mp4`. This is his voice chain (version B, picked 2026-11-12: EQ and compression, no pitch change) plus -14 LUFS, and it de-esses bright recordings by itself. Run it once per render, never twice, and don't add EQ or compression earlier in the build.
- **No voice (native sound, ASMR):** `../scripts/loudnorm.sh` only.
- `qa.sh` fails a Reel that is more than 1 LUFS off -14.
About 7 s of render per second of Reel in the cloud workspace. Check a few stills (`ffmpeg -ss <t> -i ... -frames:v 1`) before a full re-render whenever you change layout.

## 6. QA
```
../scripts/qa.sh ../reels/<slug>.mp4 <max_s> 
```
If QA shows a lone whiteout frame and the source clip is clean at that point, it is a render glitch: re-render. Max 15 s (aim 14.5) for anything meant for trending audio; otherwise 20. Zero whiteout frames. Then open the contact sheet and look.

Then the free automated checks; fix every FAIL before any agent review:
```
python3 scripts/check.py reels/<slug>.mp4 reels-src/<slug>.json reels-src/<slug>.caption.md
```
It diffs captions against a fresh transcription of the render, finds chopped words, clicks, room-tone dropouts, dead air and flash frames, and lints the copy.

## 7. Review, then deliver
- Send the file, caption, contact sheet and both reports to the `reviewer` agent. At most 2 rounds; after that the cut goes to Phil with the notes.
- Commit the cut and its spec (`git add reels/<slug>.mp4 reels-src/<slug>.json`), push to `media`. Metricool URL: `https://raw.githubusercontent.com/herdofbits/noren-media/media/reels/<slug>.mp4`.
- Write the caption, alt text, 4 hashtags, location tag, cover frame time, and the DM keyword reply if there is one.

## Brand look (set in studio/src/brand.ts; don't inline)
Jost 800 white with a navy #17263B stroke; key word red #BC002D with a white stroke, at most one or two per Reel. End card navy with Shippori Mincho B1, gold rule, gold handle. Gold text is never used over snow.
