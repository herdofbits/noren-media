# noren-media

Noren Japan Travel's media repo (branch `media`): finished Reels, the Reel studio, and the agents that run social.

- Business context lives in the claude.ai Project "Noren Japan Travel". Read `claude/roles/core.md`, then the brief for the role you are acting as, with the Projects tool. Don't rely on this file for business facts.
- Agents: `.claude/agents/social.md` (makes and schedules), `.claude/agents/reviewer.md` (grades cuts cold, never builds).
- Skills: `reel-build` (how a Reel is made here), `reel-review` (the rubric).
- Layout: `reels/` finished cuts (public via raw.githubusercontent for Metricool), `reels-src/` one spec JSON per Reel, `studio/` Remotion project, `scripts/` prep, transcribe, build_props, qa, `catalog/` old 38-file catalog.
- Never commit source footage or `studio/public/`. Commit specs, scripts and finished cuts only.
- Push: `git -c push.negotiate=true push origin media`.
