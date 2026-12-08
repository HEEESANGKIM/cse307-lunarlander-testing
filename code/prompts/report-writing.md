# Prompt for drafting the CSE 307 report

Use the following prompt in a writing session. For a chat without repository access, attach the files listed below with their filenames. The row log is only needed for candidate-level analysis or a new distribution plot.

## Evidence to attach

| Files | Use |
| --- | --- |
| `README.md`, `code/src/checker.c` | Research question, pinned sources, binary32 inputs, inclusive bounds, comparison and reproduction commands |
| `code/results/comparison.md`, `baseline.json`, `direct.json`, `assisted.json` in `code/results/` | Original time-to-first-witness measurements, exact inputs and scores, stopping rules and replay |
| `code/prompts/direct-session.md`, `code/prompts/assisted-review.txt` | Proposal timing, AI use and documented student decisions |
| `code/results/profile/summary.json`, `code/results/profile-findings.md`, `code/scripts/profile_search.py` | Follow-up protocol, aggregate and subgroup results, comparable first 32 positions and per-axis paired differences |
| `code/results/profile/checks.jsonl` (optional) | One actual checker verdict per proposed row, in order, for figures or spot checks |

## Prompt

Draft an English short empirical paper for a CSE 307 reader who has not seen the repository. Produce an editable Markdown draft suitable for conversion to PDF. When working in this checkout, save the manuscript, figures and exports under `local-notes/report/`. Keep a source path or table/figure pointer next to every quantitative claim. Use only the attached evidence. Mark unavailable team details, transcripts or measurements as pending.

1. **Title and Abstract.** Identify the pinned LunarLander C controller, the property tested, the approaches, one replayable finding and the scope of inference.
2. **Introduction.** Ask whether any permitted eight-dimensional input has `output[3] <= output[0]`. Explain what evidence answers the existence question and why one successful query per method leaves method performance unresolved.
3. **Background.** Explain a single CPU forward pass, the eight inclusive intervals, binary32 parsing, the two action scores and equality. Define the signed gap as score 3 minus score 0. Lower gaps represent larger violations. The checker supplies the verdict.
4. **Methods.** Describe A (uniform seeded sampling), B (one independent model response) and C (human-reviewed corner-first grid). Distinguish the official 600-second, first-witness search from the subsequent fixed-candidate profiling. State the seeds, order, denominators, and overlap with the original evidence. Attribute human and AI contributions using the documented actions.
5. **Results.** Include a first-witness table with elapsed seconds, valid/invalid counts, scores and stopping reason. Quote one exact eight-value witness and its replay command. For B, split the full-response wait from checking. Add a second table from `summary.json` showing checked, valid, distinct valid, violations, holds and signed gap minimum/median/maximum. Describe the equal-size prefixes and variability within A, within B's one batch, and between C's corners and midpoint-containing rows.
6. **Figures when informative.** For one figure, use `endpoint_effects` to show each axis's mean change in the gap from low to high with the other seven grid levels fixed. Draw a zero reference, mark the mean, and label the min–max spread across matched pairs and the pair count. These ranges describe observed grid contexts. A distribution plot requires the raw row log, consistent axes and per-method denominators. Cite the generating file and fields in the caption. Skip any figure lacking data.
7. **Discussion and threats to validity.** Distinguish input-space sampling, one handoff to a model, and deterministic finite-grid coverage. Discuss the differences in candidate budgets, boundary coverage and dependence. Relate the observed margins to the zero threshold. Keep claims within this property and these candidates. Universal verification, flight trajectories, average method speed and repeatability across model sessions would require other evidence.
8. **Conclusion, reproducibility, contributions and references.** Answer the research question, list the stored evidence and commands, identify the separate B-2 status from the comparison table, and use the pinned primary source links in the README. Identify only verified contributions. Label any proposed future work explicitly.

Before returning the draft, recompute each displayed denominator and rounding from its named file. Keep the original three timed counts separate from the follow-up counts. Report missing attachments by name and omit claims that depend on them.
