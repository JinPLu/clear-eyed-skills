---
name: "clear-eyed-deep-reading"
description: "Use when the user wants to master or reproduce one paper or technical article, work through its equations and appendices, or build a detailed research note (精读、复现). Skip quick reads, project comparisons, translations and formal peer reviews."
argument_hint: "<paper URL, arXiv id, DOI, or local file>"
display_name: "Clear-Eyed Deep Reading"
short_description: "Deep step-by-step rebuild of mechanism, novelty, and evidence"
default_prompt: "Use $clear-eyed-deep-reading to rebuild this work step by step in plain language, show what is actually new, and evaluate its evidence, completeness, and community value."
---

## Deep reading

Read the whole main text, including the setup, equations, figures and tables. Scan the appendix contents and read in full the sections carrying the method, proof, ablations, failures or key settings. Skip repeated raw tables and prompt listings unless they decide the result. Keep the outside checks bounded so the depth goes into this work.

- **Rebuild the method in part 3.** Trace the same example through every module, first at inference, then through training where it differs. Give enough detail to reproduce each step. Name each new, modified or essential equation by its function, explain why it belongs at that step, define the symbols and substitute the example's numbers. Add a second diagram only if the training path or a separate branch needs one.
- **Classify contributions in part 4.** Tell apart the problem, method, training, data, system and empirical findings. Check which claimed effects disappear when the component is removed and which could come from something else.
- **Inspect the evidence in part 5.** Read the rendered figures and tables. Guide the reader through one to three decisive figures by number and panel. Explain what is visible, what the authors infer and what the figure leaves unresolved. Compare baseline tuning and budgets, ablations, stress tests and failures. Explain what the appendix adds or changes.
- **Assess reuse in part 6.** Give replication requirements and pitfalls. For a complete paper always rate rigor, clarity and reproducibility with reasons. If earlier work is unavailable, leave only novelty and significance unscored and explain what is missing.

If the answer needs more than one response, split at a section boundary without repeating conclusions.
