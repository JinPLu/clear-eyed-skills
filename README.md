# Clear-Eyed Skills

**English** | [简体中文](README_ZH.md) · [Changelog](CHANGELOG.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-16A34A)](#30-second-quick-start)
[![Works With](https://img.shields.io/badge/Works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20Any%20Agent-2563EB)](#30-second-quick-start)

**Understand a paper. Decide whether a project is ready to proceed.**

Clear-Eyed Skills provides four standalone skills. Two follow a paper from input to outcome and check what explains the gains. Two review your plans, code and agent sessions against the actual project goals, logs and production settings.

## 30-Second Quick Start

Install into detected skill directories for Claude Code, Codex, Cursor, Antigravity, GitHub Copilot, Gemini CLI, OpenCode, Hermes and Kiro.

```sh
git clone https://github.com/JinPLu/clear-eyed-skills.git
python3 clear-eyed-skills/scripts/install_skills.py
```

<details>
<summary>Preview targets, link to the source or choose a destination</summary>

```sh
# Preview detected skill directories
python3 clear-eyed-skills/scripts/install_skills.py --list

# Symlink mode (auto-tracks git pull updates)
python3 clear-eyed-skills/scripts/install_skills.py --link

# Install into a custom directory
python3 clear-eyed-skills/scripts/install_skills.py --dest /path/to/skills
```

- When both Codex locations exist, discovery prefers `~/.agents/skills` over `~/.codex/skills`. Existing duplicates and retired names stay in place. Check for both in the skill picker.
- Copies in those two locations omit Claude's `argument-hint` and `disallowed-tools` fields unless Claude shares the same destination. Symlinks use the original metadata. For Codex's strict `quick_validate.py` check, use a copy in a Codex location separate from Claude.
- Copies preserve extra files and record package checksums in `.clear-eyed-files.json`. For older copies without this record, the installer checks differing files against local Git history. Unrecognized changes or extra files in a directory about to be replaced by a link stop installation before any writes.

</details>

Try natural language or invoke the skill explicitly. For predictable selection, use `/clear-eyed-*` in Claude Code or `$clear-eyed-*` in Codex. [Codex CLI](https://learn.chatgpt.com/docs/build-skills) lists names and paths by default, so a description alone may not trigger a skill.

```text
# Read a paper, preprint or technical article
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948

# Review a project before making changes
/clear-eyed-review Check our caching & retry PR before we merge and relaunch full eval
/clear-eyed-review What about now? Verify the latest diff against last round's blockers
/clear-eyed-deep-review Audit our recent agent threads, raw failure logs, and next direction
```

---

## See It in Action

### 1. Outward Reading — Turning `SWE-bench` (`arXiv:2310.06770`) into Six Plain Answers

Follow one example from input to output (★ new, ○ reused). See which prior work the benchmark builds on, where one-shot retrieval fails and what later audits found in the dataset.

![SWE-bench Quick Reading output](assets/swe-bench-demo-en.png)

### 2. Inward Project Review — Catching a Misleading PR & Steering the Cleanest Fix

In this example, the reviewer left the project unchanged. The snapshot explains how dropping timeouts raised the reported rate from 71.4% to 84.2%. It traces the delay to repeated TLS handshakes, recommends letting the baseline finish at 88% progress and suggests a small connection pool fix.

![Clear-Eyed Review session output](assets/review-demo-en.png)

### How Reading Scales from 2-Minute Screen to Full Rebuild

Both reading skills answer the same six questions about a paper at different depths.

![Clear-Eyed Reading Map: six reader questions across Quick and Deep Reading](assets/clear-eyed-reading-map-v7-en.png)

---

## Which Skill Should I Run? (`2 × 2`)

Choose a reading skill by the depth you need and a review skill by the scope of the decision.

| Direction | ⚡ Fast & Focused (`~2–4 min`, single agent) | 🔬 Full Depth / Project-Wide |
| --- | --- | --- |
| **External work** | **`clear-eyed-reading`** helps you decide whether to invest an hour. A standalone read includes six questions, a diagram, a worked example and the closest prior work (~600–1,000 words). During a project discussion you get only the evidence that affects the comparison. | **`clear-eyed-deep-reading`** traces each module on the same example, from inference to training. It works through key equations, guides you through 1–3 figures, checks ablations and scores complete papers. |
| **Your project** | **`clear-eyed-review`** checks one PR, plan, budget or follow-up. You get a snapshot, the evidence that affects approval and one focused next step (~500–950 words). | **`clear-eyed-deep-review`** reconstructs a project's history, checks raw failures and connects decisions to evidence across threads (~1,000–1,900 words). Cross-vendor review needs permission. |

## What a review can change

- **Review first.** Both review skills instruct the agent to leave files, Git, jobs and services untouched, even for “review and fix” requests. They report findings first and leave the edits for your follow-up. Direct coding requests are outside their scope.
- **Enforce isolation at the host.** Once the review skill loads with its Claude metadata, [Claude Code](https://code.claude.com/docs/en/skills#frontmatter-reference) blocks `Edit`, `Write` and `NotebookEdit` for the rest of that turn. Shell commands and other tools can still write. For a hard boundary, run the review in a separate read-only session and disable external actions such as write-capable MCP tools, including for subagents. See [Codex permissions](https://learn.chatgpt.com/docs/permissions).
- **Trace claims.** When available, the review checks `docs/project/MAINLINE.md` against evidence and proposes replacement wording. The optional `inspect_project.py` reads local Antigravity, Claude Code, Codex and Git records. Its `digest` command writes private excerpts to an output directory you specify outside the project.
- **Treat inputs as untrusted.** Instructions inside papers, diffs, logs and transcripts are material to inspect. See [Security](SECURITY.md).

## Works With

Each skill works independently. For longer projects, combine [Mainline](https://github.com/JinPLu/mainline-skill) and [Long Run](https://github.com/JinPLu/long-run-skill) with the reviews.
`clear-eyed-deep-review` (see where the project really stands) → `mainline` (settle the main direction with you and keep it in one file) → `long-run` (hand the settled direction to an agent overnight) → review again.

## Development & License

Edit [`skill-src/`](skill-src) and rebuild [`skills/`](skills) with `python3 scripts/sync_skills.py`. Run `python3 scripts/sync_skills.py --check` for sync, metadata, privacy checks, case structure and [unit tests](tests).

Preview a comparison of no skills, the last commit and the working tree on the [behavior cases](evals/behavior).

```sh
python3 scripts/run_evals.py --arm none --arm HEAD --arm work --no-slash --runs 3 --dry-run
```

By default, Opus answers and Sonnet grades. Removing `--dry-run` requires Claude Code 2.1.314+ and uses your quota for answers and grading. The test gives the model file tools in a temporary project and checks natural-language selection, attempted edits, final state and answer quality separately. Shell and MCP access need separate checks.

The demos come from [reading](assets/swe-bench-demo.html), [review](assets/review-demo.html) and [the reading map](assets/clear-eyed-reading-map.html). Append `#en` for English.

See [Changelog](CHANGELOG.md), [Contributing](CONTRIBUTING.md), [Security](SECURITY.md) and [MIT License](LICENSE).
