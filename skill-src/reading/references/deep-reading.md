# Reproduction-Grade Deep Reading

Load when explicitly asked for 精读, full equations, figure walkthroughs, reproduction, or scoring. Keep outside checks bounded so depth stays on this work, and expand the same six reader questions.

## Scope

Read the full main text (setup, equations, figures, tables). Scan appendix contents and read sections carrying method details, proofs, ablations, failures, or key settings; skip repeated raw tables and prompt dumps unless decisive.

## Section expansions

- **How does it work? (Q3):** Trace one numerical micro-example through every module across inference and, where different, training, at reproduction detail. Name each new, modified, or essential equation by function, explain why it belongs there, define all symbols, and plug in the micro-example's numbers (leave textbook losses in words). Add a second diagram only if training or another branch needs one.
- **What is genuinely new? (Q4):** Classify each contribution (problem, method, training, data, system, or empirical finding) and verify which claimed effects vanish when removed.
- **How convincing are the results? (Q5):** Inspect rendered figures and tables directly; walk 1–3 decisive figures panel-by-panel (visible pattern, authors' inference, unresolved gap). Audit baseline tuning/budget fairness, ablations, stress tests, failures, and appendix changes.
- **Who should read or reuse it? (Q6):** List replication requirements, code mismatches, and pitfalls. If splitting across responses, break at a section boundary without repeating conclusions.

## Five-axis scoring (explicit request only)

Score only when explicitly requested — never auto-score for a deep read — and only for complete papers. Give separate 0–10 integers with evidence for **novelty**, **rigor**, **significance**, **clarity**, and **reproducibility** (5 = solid, 9–10 = exceptional; no totals). Rate rigor, clarity, and reproducibility for complete papers; leave novelty and significance blank if decisive prior work is inaccessible, naming the missing comparison.
