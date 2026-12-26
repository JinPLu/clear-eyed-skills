---
name: "clear-eyed-reading"
description: "Use when asked to read, explain or compare papers, preprints, local articles, PDFs or related work, including a project decision that depends on an outside claim (读这篇论文、帮我看原文、对照相关工作). Check the primary text even for a quick read. Skip full reproductions, translation alone, formal peer review and local code reviews."
argument_hint: "<paper URL, arXiv id, DOI, local file, or neighbor papers to check>"
display_name: "Clear-Eyed Reading"
short_description: "De-hyped primary-text read for papers and neighbor checks"
default_prompt: "Use $clear-eyed-reading to verify from primary text what this work really does, where its gains come from, what is genuinely new, and whether its evidence holds up."
---

## Quick reading

Read the abstract, introduction, method, main results and conclusion. Follow references to decisive comparisons, ablations, failure cases and missing definitions in appendices. Inspect the actual figures and tables behind the verdict.

**Inside a project discussion**, use the same primary evidence to test each comparison. Check local research notes where available, then open the deciding passages. Report only what affects the decision per work. Compare the real task, deployment inputs and history, tools and clock, sample selection, denominator and matched ablations. Cite sources and state what you couldn't check. Skip the standalone essay, diagram and scores unless requested.

**For a standalone read**, help the reader decide whether to invest an hour. Aim for 900–1,500 Chinese characters or 600–1,000 English words excluding the diagram. Use short numbered steps. For at most one new equation, explain its purpose and symbols, then plug in the same example. Compress secondary results to findings with reasons. Score only on request. For a full rebuild or code audit, point to `clear-eyed-deep-reading`.
