---
name: reel-review
description: The rubric the reviewer agent uses to grade a Noren Japan Travel Reel or post cold before Phil sees it. Returns SHIP, FIX or KILL.
---

# Reel review rubric

Inputs: the MP4, its spec or props, the caption. Run `scripts/qa.sh <file>`; look at its contact sheet and at a still at every caption change.

## Hard fails (any one means FIX; two or more means KILL)
1. Too long: 15 s or more if meant for trending audio; over 20 s otherwise.
2. Any whiteout frame, black flash, frozen frame or audio pop at a cut, or loudness quieter than -16 LUFS.
3. On-screen text that differs from what Phil says (talking head). Hook text must be a line he speaks.
4. Text over his eyes or mouth, outside the safe area (bottom 380 px, right 150 px), or unreadable on its background.
5. Copy breaks: curated, bucket list, elevate, unforgettable, seamless, wanderlust, off the beaten path, once in a lifetime; emoji; em-dash; "ski" alone where it shuts out snowboarders; "Epic" in a name; region names where "Japan" works; price at the top of the funnel; a date in the hook that will go stale.
6. Knocks Japan (its trains, food, rules, places or people). Jokes must land on the traveler. Crowds and tourists are fair game.
7. Hedges, caveats or warnings in hooks or captions.
8. A third-party watermark, or footage on the banned list (moving chairlift clip, Spot the AI).
9. No clear ask, or engagement bait with nothing behind it.

## Scores (0, 1 or 2 each)
- **Stop:** would a stranger stop scrolling in the first second? Opinion or tension, readable in under a second.
- **Face or voice early:** Phil in the first 2 s (score 2), voice only (1), neither (0).
- **Pace:** no dead air over 0.4 s, no filler words, every shot earns its time.
- **Payoff:** the body delivers on the hook; there's a specific, firsthand detail.
- **Ask:** one ask that fits the pillar (send, save or a DM keyword), matching the end card and the caption.
- **Look:** brand caption style, red used for one or two words, clean end card, nothing looks like an ad.
- **Caption:** first line works on its own; 4 common hashtags; no hashtag soup.

SHIP needs no hard fails and 11 or more of 14, with Stop at 2. FIX: 8 to 10, or one hard fail. KILL: under 8, or Stop at 0.

## Output
```
VERDICT: SHIP | FIX | KILL
Score: n/14  (Stop x, Face x, Pace x, Payoff x, Ask x, Look x, Caption x)
Hard fails: none | list
Fixes (only if FIX): numbered, concrete: what, where (time), by how much
Best moment: one line
```
