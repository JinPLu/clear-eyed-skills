# Where Problems Hide in Multi-Thread & Research Audits

Scan for what applies; never report this as a checklist. Report only findings that change the owner's decision.

- **Unverified "PASS" claims:** agent summaries claiming tests or fixes passed from code reading alone, without a command or raw log; silently skipped subtasks; or stripped smoke/CI runs disabling the tested feature or running below production thresholds.
- **Silent denominator shifts & stale rows:** crashes, timeouts, skips, or collapsed seeds omitted from averages; preview or archive artifacts counted as completions; or stale rows left un-recomputed after a scorer, rubric, or visual threshold changed.
- **Confounded comparisons & budget confusion:** mismatched step counts vs learning-rate schedules (shortening `total_steps` changes cumulative learning dose), mismatched retries/sampling/timeouts, or costs omitting failed attempts and serial waits.
- **Hidden crutches & leakage:** a solver, rule, clamp, or fallback quietly fixing outputs and credited to the model; offline evaluation resembling synthetic training data; or misnamed/ignored config keys (compare runtime-logged settings against config files).
- **Downstream breaks & goal drift:** empty inputs, all-zero masks, in-place buffer overwrites, or format/unit changes breaking evaluators; proxies or smoke-test limits replacing the real user goal; re-proposed dead ends or dropped reusable assets.
- **Weak outside sources:** conflated papers, dropped conditions, or an unablated thin preprint overriding large spend when local notes, a mature tool, or a simple rule settles it at equal budget.
