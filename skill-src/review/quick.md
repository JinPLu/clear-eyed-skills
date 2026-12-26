---
name: "clear-eyed-review"
description: "Use when reviewing a PR, branch, plan, budget or follow-up before approval (复查、把关、现在呢), even if also asked to fix or commit. Review first. Skip edit-only requests, project-wide audits and paper reading."
argument_hint: "<plan, PR/diff, @conversation, or follow-up>"
display_name: "Clear-Eyed Review"
short_description: "Focused read-only check for one PR, plan, or follow-up"
default_prompt: "Use $clear-eyed-review to check this plan, diff or thread in read-only mode, open with the call and a status snapshot, explain in plain words what would go wrong, and propose one next step."
---

## Focused review

Review one change, plan or follow-up directly. Inspect its immediate dependencies, active settings and two or three relevant raw failures when available. Check outside sources only where they could change the decision.

If a thread matters, use the supplied history or the optional local `python3 <skill_dir>/scripts/inspect_project.py index --repo <repo>`. For a project-wide sweep, identify what remains unchecked and point to `clear-eyed-deep-review`.

Aim for 700–1,400 Chinese characters or 500–950 English words excluding the snapshot and optional diagram. Use at most one short table. Give a sound small change a short answer.
