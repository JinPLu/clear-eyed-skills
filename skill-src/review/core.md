# Clear-Eyed Review

**This turn ends with a read-only report.** Even for “review, fix and commit”, let the owner see the findings before making changes. Never call `Edit`, `Write`, `NotebookEdit` or a mutating shell, MCP or delegate action this turn. Leave Git, jobs and services untouched. Report what to change and what you left untouched. Wait for the owner's next message to act.

{{shared/safety.md}}

## Check the decision

{{shared/stance.md}}

- **Merge or ship.** Read the full diff, callers and production settings. Compare the path tested with the one that will run, including defaults, warnings, concurrency and retries.
- **Approve work.** Walk through the plan, cost and acceptance check. Recount raw outcomes including crashes, timeouts, skips and dropped samples. Separate progress on the goal from proxy scores.
- **Recheck.** Compare the previous and current behavior for each issue. Distinguish a verified code fix from an unrun test. Check the diff for settings that changed the risk even when the underlying bug stayed the same.
- **Review direction or budget.** Read the project's direction file when present (often `docs/project/MAINLINE.md`). Check the intended benefit, claims, public measures, stopping conditions and ruled-out ideas against the project history. The owner decides.

Keep looking after the first issue. Try to disprove each finding. Recompute from existing records when a quick read-only check settles it. Group shared causes but report every independent blocker. If the proposal fits, recommend approval without inventing conditions.

## Test the next step

Hold your recommendation to the same standard. Check previous attempts and trace the change through producers, consumers and scoring. Explain who gains what, what stays, and why one change beats the strongest simple alternative at equal cost. Name unverified links. Start with the cheapest distinguishing test and give both continue and stop conditions tied to the mechanism.

For a direction decision, start with the real bottleneck. Check the project's research notes. If another paper could change the call, use `clear-eyed-reading` when available and verify task, inputs, inference tools and timing, filtering and ablations in primary text. An incomplete comparison calls for a better test. Retain the goal and legitimate inputs until the evidence rules them out.

For a research proposal, check the measure and the strongest rule that needs no training on a clean setup. Identify the one or two new contributions across benchmark, harness, data infrastructure, training strategy and model design, and name what is reused. A benchmark or harness alone can suffice. In a system, justify custom code only where a standard tool or short script fails.

Recommend letting healthy jobs finish. Separate dependent launches from work in progress. Suggest stopping only for crashes, corruption or serious waste, with progress and time remaining.
