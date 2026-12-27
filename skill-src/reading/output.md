## Standalone reading

Use these six reader questions (adapt for non-paper work). Merge them naturally in two-minute mode around what they achieved, why believe/doubt it, and whether to read/reuse it, omitting secondary hyperparameters/details unless decisive; expand all six on deep reads:

1. **What did they achieve?** Main change and verdict in 2–3 sentences, plus scope (version/venue if relevant, sources read, decisive gaps).
2. **What problem got stuck?** Where earlier work failed, with only needed background.
3. **How does it work?** Box diagram plus one small concrete example in numbered steps (each step's purpose). Label illustrative numbers (never as paper results), state real scale, and explain standard formulas in words.
4. **What is genuinely new?** Changes over closest prior work (source/gap) and removal cost. Add a 4-column table (Part, Closest prior work, Change, Removal cost) only when separating multiple contributions; leave exhaustive breakdowns to [deep-reading.md](references/deep-reading.md).
5. **How convincing are the results?** Decisive comparison, alternative explanations, and abstract/table/version/review/code discrepancies; put evaluation formulas here.
6. **Who should read or reuse it?** Reuse conditions or reasons to wait, weighing evidence and reusable assets (venue/attention only if relevant) separately from novelty.

## Box diagram

Use a `text` block with 3–7 equal-width boxes (≤72 cols before notes), short pure-ASCII labels, user-language right-side notes, ★ new/changed, ○ reused, flow/size labels, and aligned ┬, │, ▼.

```text
┌───────────┐
│ retriever │  ← ○ BM25 finds passages
└─────┬─────┘
      │ top 20
      ▼
┌───────────┐
│ reranker  │  ← ★ Small model rescores
└─────┬─────┘
      │ top 3
      ▼
┌───────────┐
│ generator │  ← ○ Existing model answers
└───────────┘
```
