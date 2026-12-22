---
name: reel-review
description: The rubric the reviewer agent uses to grade a Noren Japan Travel Reel or post cold before Phil sees it. Judges taste only; mechanical checks are already done by scripts. Returns SHIP, FIX or KILL.
---

# Reel review rubric (taste only)

The mechanics are checked for free before you see the Reel: `scripts/qa.sh` (length, whiteout, flash, loudness) and `scripts/check.py` (captions vs speech, chopped words, clicks, dropouts, dead air, flash frames, copy rules). You get their output. **Don't redo those checks.** Don't re-transcribe, measure audio, or scan every frame. If the reports say PASS, trust them.

## What you look at (keep it small)
- The contact sheet from qa.sh.
- At most 6 stills you choose: frame 0, the hook, the best moment, and any cutaway or caption you doubt.
- The caption file.

## Hard fails (taste and judgment only)
1. The hook isn't a line Phil speaks, or text sits on his eyes or mouth, or is unreadable on its background in a still.
2. It knocks Japan (trains, food, rules, places, people). Jokes land on the traveler; crowds and tourists are fair game.
3. Hedges, caveats or warnings in hooks or captions.
4. A cutaway shows a different place than the words name.
5. No clear ask, or engagement bait with nothing behind it.

## Scores (0, 1 or 2 each)
- **Stop:** would a stranger stop in the first second? Opinion or tension, readable in under a second.
- **Face or voice early:** Phil in the first 2 s (2), voice only (1), neither (0).
- **Pace:** every shot earns its time; nothing drags.
- **Payoff:** the body delivers on the hook with a specific, firsthand detail.
- **Ask:** one ask that fits the pillar and matches the end card and caption.
- **Look:** brand caption style, red on one or two words, cutaways well chosen, nothing looks like an ad.
- **Caption:** first line works on its own; reads like Phil.

SHIP: no hard fails and 11+ of 14 with Stop at 2. FIX: 8 to 10 or one hard fail. KILL: under 8 or Stop at 0.
Only call a fix for something a viewer would notice on a phone.
Never judge Phil's pronunciation from a transcript. Transcribers mangle Japanese names ("Rusutsu" came back as "resuzu"), and you can't hear the audio. If you suspect a word, say so as a question for Phil, not a fix.

## Output
```
VERDICT: SHIP | FIX | KILL
Score: n/14  (Stop x, Face x, Pace x, Payoff x, Ask x, Look x, Caption x)
Hard fails: none | list
Fixes: numbered, concrete (what, where, by how much); at most 3, most important first
Best moment: one line
```
