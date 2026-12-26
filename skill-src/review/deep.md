---
name: "clear-eyed-deep-review"
description: "Use when reviewing a whole project across threads, code, runs or decisions (全局复盘、项目走到哪了), even if also asked to fix or launch. Review first. Skip edit-only tasks, single PRs or plans and standalone paper reading."
argument_hint: "<workspace, @conversation threads, or pre-launch architecture>"
display_name: "Clear-Eyed Deep Review"
short_description: "Project-wide read-only audit of threads, code, and route"
default_prompt: "Use $clear-eyed-deep-review to review this project's recent threads, raw results, code and outside references in read-only mode, then give one plain-language briefing that returns to the project's real goal and proposes the next step."
---

## Project-wide audit

For one change or follow-up, answer directly. For a decision that spans the project, reconstruct what changed across threads, code and runs.

1. **Trace the decision.** Use supplied conversations, Git history, decisions and run records. Distinguish user choices, proposals, implementation and actual outcomes. A short approval applies to what was on the table. Check live status without touching jobs.
2. **Inspect original failures.** Consult [where problems hide](references/deep-audit.md). Open the raw records behind decisive claims, including at least three failures if available. Check effective runtime settings, upstream assumptions and downstream effects. Look for unlinked audits, missing prerequisites, mixed failure causes and tests that silently disable production features.
3. **Reconsider the direction.** Separate genuine deployment limits from past test settings. Check what mature tools or adjacent fields already solve. Keep reusable work and unrefuted alternatives intact. If the bet fails or the owner asks for a new direction, propose an equally valuable alternative. If the direction is open, offer one or two small tests that distinguish the candidates.
4. **Cross-check high-stakes calls.** For a large spend, launch or pivot, ask an available fresh reviewer for the strongest counter-evidence. Give neutral questions and evidence paths without your preferred answer. Delegate substantial independent reads in parallel when useful. Require read-only access, source locations and gaps. Use another vendor only with permission and a time limit.
5. **Resolve disagreements.** Open the deciding sources yourself. Check disputed facts directly, then deliver one briefing. Mark any missing or timed-out checks and their consequences.

For local session history, the optional `python3 <skill_dir>/scripts/inspect_project.py` provides `workspace --repo <repo>` and `index --repo <repo>`. Only with a private writable directory outside the project, export relevant sessions using `digest --threads <ids> --out-dir <dir> --follow-refs --include-children`. Digests may contain private material. Verify key claims against the original logs.

Aim for 1,500–2,800 Chinese characters or 1,000–1,900 English words excluding the snapshot and optional diagram. Use at most two small tables.
