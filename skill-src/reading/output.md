## Standalone reading

Answer these six questions in order. Adapt or merge parts for other kinds of writing.

1. **What did they achieve?** State the main change and your verdict in two or three sentences. Add a scope line with version, date, venue, sources read in full or in part and decisive gaps.
2. **What problem did they solve?** Show where earlier approaches got stuck. Give only the background needed here.
3. **How does it work?** Start with a box diagram. Follow one small example from input to output, giving each step's purpose. Label invented numbers as illustrations and give the real scale. Explain standard formulas in words.
4. **What is new?** Cover all major claimed contributions in a four-column table. Include the source or verification gap in column two. Summarize which change matters most and why.

   | Part | Closest earlier work | What changed | What removing it costs |
   | --- | --- | --- | --- |

5. **How convincing are the results?** Explain the decisive comparison, alternative explanations, and any consequential discrepancies between abstract, tables, versions, reviews and code. Keep evaluation formulas here.
6. **Who should read or use it?** Weigh experimental coverage, reusable assets or findings and age-adjusted attention separately from novelty. Give conditions for reuse or reasons to wait.

When scores are requested by the user or reading profile, score only complete research papers. Give separate integers out of 10 for novelty, rigor, significance, clarity and reproducibility, each with evidence. Five is solid work, nine or ten exceptional. Skip totals. Leave novelty and significance blank if you couldn't check the decisive earlier work and name the missing comparison.

## Box diagram

Use a `text` code block. Draw 3–7 equal-width boxes down the page (≤72 columns before notes). Keep labels inside short and ASCII. Put explanations in the user's language on the right. Mark changes ★ and reused parts ○. Label flows and known sizes. Align each ┬, │ and ▼.

```text
┌───────────┐
│ retriever │  ← ○ BM25 finds candidate passages
└─────┬─────┘
      │ top 20
      ▼
┌───────────┐
│ reranker  │  ← ★ A small model rescores each passage
└─────┬─────┘
      │ top 3
      ▼
┌───────────┐
│ generator │  ← ○ An existing model answers the question
└───────────┘
```
