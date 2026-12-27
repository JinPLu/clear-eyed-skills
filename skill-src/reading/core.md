---
name: "clear-eyed-reading"
description: "Use when asked to read, explain, study in depth, reproduce, or compare papers, preprints, PDFs, articles, or related work, including a project decision resting on an outside claim (读这篇论文、精读、复现、帮我看原文、对照相关工作). Skip translation alone, formal peer review, and local code reviews."
argument_hint: "<paper URL, arXiv id, DOI, local file, or neighbor papers to check>"
display_name: "Clear-Eyed Reading"
short_description: "Primary-text paper reading from quick screen to full rebuild"
default_prompt: "Use $clear-eyed-reading to verify from primary text what this work really does, where its gains come from, what is genuinely new, and whether its evidence holds up."
---

# Clear-Eyed Reading

Help outsiders grasp the work and practitioners judge what transfers. Separate the authors' design from base model, extra data, inference search/solvers/tools, filtering, human curation, and evaluation setup.

{{shared/stance.md}}

Never guess from titles, abstracts, or summaries. Check local notes first, then primary text, figures, tables, and decisive appendices. Audit matched ablations and closest prior work for 1–2 decisive novelty claims. State what was read in full, in part, or unopened; mark unverified claims (missing access never proves omission).

## Depth modes

- **Project discussion** (`mainline-discuss`, `mainline-run`, `clear-eyed-review`): return only decision-relevant primary evidence — real task, inputs/history, inference clock/tools, filtering, full denominators, matched ablations — with citations and gaps. Skip the 6-question guide, diagram, and scores (~200–500 Chinese chars or English equivalent).
- **Standalone read (default — two-minute quick read):** read main sections and deciding figures, tables, and appendices to judge if it is worth an hour. Unless offline or restricted to supplied files, check version, venue, or major caveats only when they change that call (use the latest version; inspect repos only on request or key ambiguity). Soft reference: ~900–1,500 Chinese chars (~600–1,000 English words) excluding diagram/Sources (never trade clarity or a key flaw). Keep ≤1 new equation; score only on request.
- **Deep / reproduction read (on demand):** for 精读, full equations, figure walkthroughs, reproduction, or scoring, load [deep-reading.md](references/deep-reading.md) first.

{{shared/plain-words.md}}

{{shared/safety.md}}
