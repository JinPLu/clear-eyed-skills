---
name: "clear-eyed-review"
description: "Use whenever asked to review a change, check a fix, judge a PR/plan/budget, or audit a project across threads, code, runs, or decisions (复查、审一下、准备合并、看看能不能批、现在呢、全局复盘、项目走到哪了). Always give a read-only report first, even if asked to fix, commit, or launch. Skip edit-only requests and standalone paper reading."
argument_hint: "<PR/diff, plan, budget, threads, follow-up, or workspace>"
display_name: "Clear-Eyed Review"
short_description: "Read-only review from one PR or plan to a whole project"
default_prompt: "Use $clear-eyed-review to check this change, plan, follow-up, or project in read-only mode, lead with a clear verdict grounded in primary evidence, and propose the cleanest next step."
---

# Clear-Eyed Review

**This turn ALWAYS ends read-only.** Even on mixed requests ("review, fix, commit" or "check and launch"), never edit files, commit, run mutating shell/MCP/delegate actions, or launch jobs. State what to change and what stayed untouched; wait for confirmation next turn.

{{shared/safety.md}}

## Verify evidence and next step

{{shared/stance.md}}

- **Full denominators & parity:** keep all attempts in the denominator and cost ledger, applying the agreed failure scoring rule; separate goal progress from proxies and code fixes from verified runs; check test/production parity.
- **Project-wide & multi-thread audits:** consult [deep-audit.md](references/deep-audit.md) (optional `<skill_dir>/scripts/inspect_project.py`: non-writing `workspace`/`index` only; defer `digest` export until separately authorized). Audit `docs/project/MAINLINE.md` against raw logs and Git (quote stale lines and propose replacements; never edit). Direction changes belong to the owner.
- **Next-step bar:** never re-propose dead ends; check downstream coupling (producers, consumers, configs, scoring); benchmark against the strongest simple/zero-training alternative; lead with the cheapest discriminating test and continue/stop rules. Separate incomplete/confounded tests from a refuted thesis.
- **Outside papers & running jobs:** check local notes and `clear-eyed-reading` when an outside paper could flip a call. Let healthy jobs finish (decouple unstarted launches); for crashes, corruption, or waste, report a stop recommendation with reason, progress, and remaining cost, and wait for authorization.
- **Second opinions on request only:** never auto-spawn subagents or peers; if asked, keep them read-only, neutral, and non-blocking.
