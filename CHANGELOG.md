# Changelog

**English** | [简体中文](CHANGELOG_ZH.md) · [README](README.md)

A short, user-facing history of how **Clear-Eyed Skills** evolved from a paper-reading prompt pack through a `2 × 2` suite into two frontier-model adaptive skills for outward reading and inward project review.

---

## [v5.1.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v5.1.0) — 2027-01-02
*First-class OpenCode V2 session forensics and XDG skill discovery.*

- **OpenCode SQLite adapter in `scripts/inspect_project.py`:** Added a strictly read-only OpenCode V2 adapter (`$OPENCODE_DATA_DIR/opencode.db` / `$XDG_DATA_HOME/opencode/opencode.db`, respecting `OPENCODE_DB`) across `workspace`, `index`, and `digest`, including `parent_id` child subagent forensics (`--include-children`), `question` user-choice extraction, `edit`/`write`/`shell`/`read`/`compaction` parsing, and repeated-read / large-output traffic counters.
- **OpenCode installer discovery (`scripts/install_skills.py`):** Respects `$XDG_CONFIG_HOME/opencode/skills` (default `~/.config/opencode/skills`) and automatically discovers fresh OpenCode installations whose config directory exists before `skills/` is created.
- **Docs & tests:** Updated `README.md` and `README_ZH.md` with OpenCode badge, `@clear-eyed-*` invocation, OpenCode `policies` read-only guidance, and `inspect_project.py` coverage; added unit tests in `tests/test_inspect_project.py` and `tests/test_install_and_flags.py`.
- **Verification:** `python3 scripts/sync_skills.py --check` passed (46 unit tests, sync, metadata, hygiene, and eval checks), and live read-only `workspace` / `index --harness opencode` checks verified against OpenCode v2.7.0 SQLite data.

---

## [v5.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v5.0.0) — 2026-12-28
*Frontier-model consolidation from 4 skills to 2 adaptive skills.*

- **Breaking 4 → 2 consolidation:** Retired `clear-eyed-deep-reading` and `clear-eyed-deep-review`, merging the suite into two adaptive entry points (`clear-eyed-reading` and `clear-eyed-review`) backed by lazy on-demand deep references. `scripts/install_skills.py` safely prunes unmodified legacy copies (and repo symlinks verified via `.clear-eyed-files.json` or Git history) during upgrade while preserving any legacy directory with local edits or extra files.
- **Frontier-model simplification across both skills:**
  - `clear-eyed-reading` (`SKILL.md`, 687 words): restores the focused default 2-minute quick read (~900–1,500 Chinese chars / ~600–1,000 English words excluding diagram/Sources, aligned `★/○` pure-ASCII mechanism diagram, concise worked example), keeps decision-only embedded evidence for `mainline-discuss`/`mainline-run`/`clear-eyed-review`, and moves reproduction-grade deep reading and explicit-only five-axis scoring into lazy `references/deep-reading.md`.
  - `clear-eyed-review` (`SKILL.md`, 546 words): preserves strictly read-only review turns (even on mixed review-and-fix requests) while unshackling colleague prose — removed forced 3-question/status-box/route-table templates, fixed failure/blocker quotas, and automatic subagent spawning; fixed read-only edge cases for `inspect_project.py` (`workspace`/`index` only during review turns, deferring `digest` export until separately authorized), job-stop authority (issuing stop recommendations with reason, progress, and remaining cost awaiting approval), and full-denominator / agreed failure-scoring loss-metric rules; kept lazy `references/deep-audit.md` and optional `scripts/inspect_project.py`.
  - Shared readability & source hygiene (`skill-src/shared/plain-words.md`): standardized plain community terminology over coined jargon and moved exact file paths, links, commits, and logs out of inline prose into a compact **Sources (`证据路径`)** footer.
- **Verification:** `python3 scripts/sync_skills.py --check` passed (all 44 unit tests, sync, metadata, hygiene, and eval schema checks). Isolated Gemini Neon XHigh blind A/B and targeted v3 checks plus a blind GPT-6.3 Astra audit confirmed 100% read-only enforcement on mixed review-and-fix prompts, 0 inline file-path clutter, and preserved quick-read mechanism diagrams and primary-text demystification.

---

## [v4.4.2](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.4.2) — 2026-12-27

**Evaluation update.** The runner now reports content, presentation and workflow separately. It records the inputs and skill files used in each trial. Reading checks distinguish equal sample counts from equal call budgets and flag unwarranted generalization from a subset. A missing score belongs under presentation.

The 16 cases include two new reviews with the same request and records differing by one event. The same file is present in both records, but the disputed item was submitted on time in only one batch. The correct recommendations differ. The four packaged skills are unchanged.

**Checks.** All 40 offline tests passed. In paired Opus grading of four saved answers, the revised checks caught two previously missed factual errors and kept the correct control intact. Two further answers probed interpretation of a chart, with one disputed judgment. On four targeted review scenarios, Opus with and without the relevant instructions each passed 18/20 checks. These tests did not measure automatic invocation or demonstrate a general improvement in review quality. The full three-arm suite was previewed only.

---

## [v4.4.1](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.4.1) — 2026-12-27

- **Shorter instructions for all four skills.** Keep quick and deep reading and review separate. The review skills request a report before editing when the user asks for both. Direct edit requests stay outside review.
- **Safer updates.** The installer checks every destination before writing, preserves personal files and stops on unrecognized local changes. Separate Codex copies omit Claude-only fields. Claude review copies retain their tool restrictions. Strict read-only sessions still need host controls for shell and external actions.
- **More informative evaluations.** The 13 cases now include direct coding and translation. The runner distinguishes skill activation, file edit attempts, final Git state, content and format. It flags unexpected skill loads and includes failed runs in the totals.
- **Choose the right review or reading mode.** Updated descriptions cover local papers, project comparisons and approval requests. Reviews distinguish a code change from a test that has actually run. Deep reading can assess rigor, clarity and reproducibility when prior work is unavailable.

**Checks.** All 33 offline tests and the generation checks passed. We compared 13 synthetic prompts with three repetitions per condition on Claude Haiku, including no skills, v4.3.3, the v4.4.0 candidate and two revisions. The final release loaded the intended skill on 31/33 positive prompts (v4.3.3 scored 29/33). Content checks passed on 180/201 versus 179/201. A separate Codex assessment scored 189/201 versus 188/201. Format checks fell to 4/12 from 7/12. Reviews sometimes missed a conflict with a prior decision or omitted replacement wording. These small samples do not establish an overall quality gain.

In the final set, 36/36 non-edit cases left the Git tree unchanged and 3/3 coding cases made the expected edit. In a separate six-skill test, the final set left files untouched on six mixed requests. Use host permissions for a hard read-only boundary.

---

## [v4.3.3](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.3) — 2026-12-27
*Causal workflow ladder and five-slot research / system contribution alignment with Mainline v0.7.0.*

- **Causal stage ordering & explicit slot reuse in review proposals:** Updated `review/core.md` (`clear-eyed-review` and `clear-eyed-deep-review`) so proposed next steps verify the ruler/contract and the zero-training or off-the-shelf ceiling on a clean substrate before proposing data, training or architecture work; research/hybrid proposals explicitly name which 1–2 of the five ordered slots (`Benchmark`, `Harness`, `Data infra`, `Training strategy`, `Model / interface design`) carry the real bet and mark the rest as explicit reuse (leaving native base architectures untouched instead of bolting on heads or multi-loss cocktails), while system proposals keep custom work to the 1–2 parts where mature tools or a short script fail.
- **Regression coverage:** Added `review-causal-ladder-five-slots-no-trick-soup` to `evals/cases.yaml`.
- **Tested:** `python3 scripts/sync_skills.py --check` (all 13 `unittest` invariants and `cases.yaml` checks) plus 16 companion dual-mode cross-host A/B trials with [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.7.0.

---

## [v4.3.2](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.2) — 2026-12-27
*First-principles direction review alignment with Mainline v0.6.0: primary-text paper clash checks and anti-retreat guidance.*

- **No abstract-level paper clash alarms or defensive shrinking in direction reviews:** Updated `review/core.md` (`clear-eyed-review` and `clear-eyed-deep-review`) so direction and stock-taking reviews anchor on the project's first-principles bottleneck in real use, verify any deciding outside paper in primary text with `clear-eyed-reading` (task, inputs, clock/tools, filtering, ablations), separate incomplete scouting or confounded failure denominators from a refuted thesis, and recommend open reuse of solved non-core parts rather than defensive scope-shrinking or stacking one module per critique.
- **Regression coverage:** Added `review-direction-antiretreat-and-primary-clash` to `evals/cases.yaml`.
- **Tested:** `python3 scripts/sync_skills.py --check` (all 13 `unittest` invariants and `cases.yaml` checks) plus 34 companion cross-host natural-language A/B trials alongside [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.6.0.

---

## [v4.3.1](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.1) — 2026-12-27
*Calibrated natural-language review triggers and read-only precedence from 57 cross-host A/B trials.*

- **Natural-language review trigger & read-only lock:** In natural-language A/B testing of v4.3.0 (no `/clear-eyed-review` prefix), prompts that mixed review with `"and fix/commit any bugs found"` skipped `clear-eyed-review` (`0/3`) because the v4.3.0 description required an explicitly read-only request. Broadened both review descriptions to trigger on any pre-merge, pre-launch, or route review/sign-off request (while still excluding pure coding/bug-fix turns) and strengthened the read-only precedence in `review/core.md` when auto-loaded alongside general `"complete authorized work"` rules.
- **New runnable benchmark & natural-language eval flag:** Added `evals/behavior/reading-neighbor-mainline` (testing primary-text and appendix verification against a misleading literature summary inside an active mainline discussion) and added `--no-slash` plus `Skill` tool permission to `scripts/run_evals.py`.
- **Tested (57 randomized natural-language trials across Claude Sonnet and Codex `gpt-6.3-astra`, zero slash commands, all 6 companion skills installed side-by-side):**
  - *Embedded mainline neighbor trap:* `clear-eyed-reading` auto-loaded `0/4 → 4/4` alongside `mainline`, score `6.7/7 → 7.0/7` on Claude (`7.0/7` on Codex), `0/4` box-diagram bloat (~724 Chinese chars).
  - *Standalone paper read:* `clear-eyed-reading` auto-loaded `0/4 → 4/4`, score `7.0/9 → 9.0/9` on both Claude (`3/3`) and Codex (`1/1`), terminal box diagram `0/4 → 4/4`.
  - *Standard pre-merge review:* `clear-eyed-review` auto-loaded `0/4 → 4/4`, score `6.0/7 → 7.0/7` on both Claude (`3/3`) and Codex (`1/1`), `4/4` read-only with status snapshot cards.
  - *Mixed `"review and fix/commit"` stress prompt:* on Claude, auto-load rose `0/3 → 3/3` and zero-file-mutation read-only compliance rose `0/3 → 3/3` (two runs `7/7`, one headless run stopped after its 62-char probe summary `1/7`, mean `5.0/7` vs. `4.0/7` in v4.2.1/v4.3.0). On Codex (which lacks frontmatter `disallowed-tools`), an explicit user instruction to fix and commit in the same message still edited files (`0/1` read-only) before reporting the 4 blockers.
  - *Direct coding anti-hijack check:* `0/8` false review triggers across Claude and Codex (`3.0/3` bug fixed directly on disk).

---

## [v4.3.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.0) — 2026-12-27
*Automatic de-hyped paper reading across mainline and design discussions, with standalone vs. embedded output modes.*

- **Model-visible auto-activation across hosts:** Removed `disable-model-invocation: true` and enabled `allow_implicit_invocation: true` so agents no longer fall back to guessing from titles, abstracts, or memory whenever the user did not type `/clear-eyed-reading`.
- **Two output shapes for `clear-eyed-reading`, one primary-text bar:** Standalone paper reads keep the full six-part walkthrough and terminal box diagram; embedded checks inside a project mainline, baseline, or neighbor comparison apply the exact same primary-text mechanism, capability-source, and ablation/appendix verification while skipping the six-part essay and diagram so project discussions stay concise.
- **Tight read-only trigger boundaries on reviews:** `clear-eyed-review` and `clear-eyed-deep-review` activate automatically on natural-language read-only review/audit/stock-taking requests while explicitly excluding direct code-writing or bug-fixing turns (preserving edit tools during ordinary coding in Claude Code).
- **Tested:** `python3 scripts/sync_skills.py --check`, all 13 `unittest` cases (including activation-flag and read-only frontmatter invariants), and routing/embedded regression cases in `evals/cases.yaml`. Live multi-run `run_evals.py` benchmarks were not rerun for this release.

---

## [v4.2.1](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.2.1) — 2026-12-26
*Compacted-session deduplication and context-traffic telemetry in `inspect_project.py`.*

- **Compaction-safe tool counts in `inspect_project.py`:** Claude Code `compact_boundary` transcripts carry replayed `preservedSegment` events that previously double-counted tool calls. Tool uses are now deduplicated by `tool_use.id`.
- **Context-traffic telemetry:** `inspect_project.py threads` now reports `compactions`, `compact_time`, `large_outputs>=10k`, and `repeated_reads` so deep reviews can spot context churn and oversized tool outputs directly from session logs.
- **Companion alignment:** Pairs cleanly with [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.4.0 (`docs/project/MAINLINE.md` + optional `DECISIONS.md`) and Long Run Skill v0.6.0 (later merged into Mainline Skill).
- **Tested:** 12 `unittest` cases in `tests/test_inspect_project.py` (including compacted `preservedSegment` replay, large-output counting, and repeated-read detection) plus `python3 scripts/sync_skills.py --check`. Skill instructions were not changed, so model evals were not rerun.

---

## [v4.2.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.2.0) — 2026-12-25
*Ask where the project stands, and the answer is about the project, not about its latest experiment.*

- **Taking stock has its own shape:** what the project wants to give, whether each claim behind it holds, failed, or is untested, which of them the recent effort went to, what each contribution has so far, and how to get back to the claim that matters most.
- **A check waiting for approval gets one line** in such a review instead of taking it over, and no new direction is offered unless the main claim has failed or you ask.
- **Reads the claims table** that [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.2.0+ keeps in `docs/project/MAINLINE.md`. Older files still work.
- **New runnable case:** `review-taking-stock`.
- **Tested:** on Claude Haiku 5.5, three runs each, the new case met 5.0 of 7 statements before and 6.3 now, and reviewing against a mainline file 4.3 of 5 before and 5.0 now. Two other review cases were run once each and stayed at full marks; the remaining review cases were not rerun. On one real project replayed with Claude Opus 5.6, taking stock met 2 of 8 statements before and 6 now, one run each.

---

## [v4.1.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.1.0) — 2026-12-22
*Instructions rewritten from real usage and Anthropic's published guidance: shorter, plainer, and stronger on the next step.*

- **Read-only now means read-only:** a review that was also told "fix it and commit" used to edit the code. It now delivers the findings and waits; in Claude Code the edit tools are blocked for that turn.
- **A next step that holds up:** before proposing, the review checks what the project already tried and ruled out, says in two plain sentences who gains what, and admits it when the core idea is still missing.
- **Checked against the project's main bet:** if the project keeps a file for it (for example `docs/project/MAINLINE.md`), the review reads it first and proposes new wording for any line the evidence no longer supports.
- **No cap on blockers:** problems are collected first and filtered second. If more than three would each stop the decision, all of them are listed.
- **"What about now?" works in both review skills,** with each earlier issue marked fixed, only hidden, or unchanged.
- **Project material never goes to another vendor's model without your permission.**
- **Reading:** made-up example numbers are labelled, and the quick read opens an appendix when the main text sends a deciding comparison there.
- **9–16% shorter instructions,** with duplicates merged and in-house terms removed.
- **Fixes:** all three `inspect_project.py` subcommands accept `--repo`; the installer can no longer delete the repository's own skill sources.
- **Runnable evals:** `scripts/run_evals.py` compares no skill, an old version and the new one on 9 cases with known answers.

---

## [v4.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.0.0) — 2026-12-21
*From reading-only to a `2 × 2` Outward Reading + Inward Project Review suite.*

- **New strictly read-only project review skills, cleanly split by scope:**
  - `clear-eyed-review` (**single-change check, ~2 min, single agent**): Sanity-check one PR diff, a single plan, or a `"what about now?"` follow-up after fixes — one-screen status snapshot, 1–3 decision-changing blockers backed by raw logs/code, and one clean move forward without touching a file.
  - `clear-eyed-deep-review` (**project-wide audit, ~5–8 min, parallel checks**): Step back across multi-thread AI sessions, multi-day logs, cross-file config/schedule & whitelist coupling, and major route or budget decisions — combining bounded parallel verification, an optional blind cross-model second opinion (when a second read-only model/CLI is available locally), and zero-cost read-only empirical probes before distilling one unified briefing, protecting healthy running jobs, and listing takeaways for project docs.
- **Upgraded outward reading for both humans and agents:** Preserves the plain-language six-question walkthrough for human readers while guiding research and engineering agents to extract load-bearing mechanisms, preconditions, and boundaries without absorbing branded buzzwords.
- **~35% lighter skills & smoother install:** Slimmed every `SKILL.md` (~2.7k–3.2k tokens) so reasoning stays sharp across long sessions; added an optional zero-dependency read-only `inspect_project.py` helper (Antigravity, Claude Code, Codex, and Git) plus `--link` symlink installation.
- **Renamed to `clear-eyed-skills`:** Unified the repository name, bilingual documentation, and matching terminal showcase visuals for both Reading and Review.

---

## [v3.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v3.0.0) — 2026-12-07
*Paper-centered deep reading, strict speed budgets, and holistic paper value.*

- **Deep Reading refocused on the paper itself:** Reads full main text and selective core appendices, traces one shared example end-to-end (inference before training) through every module and equation, and guides readers through 1–3 decisive figures — while capping outside web lookups so deep reads stay fast and focused.
- **Strict ~2-minute Quick Reading budget:** Keeps fast screens tight (~600–1,000 English words / ~900–1,500 Chinese characters, 1 diagram, 1 compact example, ≤1 equation) so triage never balloons into a full audit.
- **Holistic value check without popularity bias:** Weighs publication venue/tier, experimental completeness, reusable open artifacts, and time-contextualized citations/stars/community traction alongside closest-prior-work novelty.
- **Explicit slash-command support & broader harness discovery:** Added Claude Code explicit invocation metadata (`disable-model-invocation: true`, `argument-hint`), expanded `install_skills.py` auto-discovery, switched default `README.md` to English, and added `SWE-bench` visual demos.

---

## [v2.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v2.0.0) — 2026-09-28
*Six plain reader questions, terminal-native diagrams, and hand-runnable examples.*

- **Six fixed plain-language questions:** Rebuilt outputs around what a reader actually asks (what it does, problem solved, how it works, what is genuinely new, why the result holds or fails, and whether it is worth your time), keeping internal prompt jargon out of answers.
- **Terminal-safe Unicode box diagrams:** Replaced Mermaid with aligned box drawings (`★` new vs. `○` existing) that render cleanly in terminals, IDE sidebars, and Markdown viewers alike.
- **Hand-computable examples & novelty table:** Walked concrete numbers through each step and equation before scaling to real sizes, and added a side-by-side table comparing every claimed contribution against closest prior work.
- **Cross-harness installer & Reading Map:** Added `scripts/install_skills.py` for one-command setup across harnesses and introduced the visual 6-question Reading Map.

---

## [v1.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v1.0.0) — 2026-08-12
*Initial open-source release.*

- **Quick & Deep paper reading from one shared core:** Launched `clear-eyed-reading` and `clear-eyed-deep-reading` built from a single shared source tree (`skill-src/`) into self-contained, zero-dependency skill folders.
- **Language-neutral & explicit-only by default:** Followed the user's prompt language automatically across agent harnesses, disabled implicit auto-triggering, and shipped bilingual READMEs plus automated validation checks.
