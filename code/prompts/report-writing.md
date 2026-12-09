# Writing prompt for the CSE 307 report

Give the writing assistant this prompt and the repository files listed below. Use the local checkout for the latest evidence. If the assistant cannot read the checkout, attach the files and preserve their repository-relative names.

## Prompt

Write a short empirical paper in English for a reader unfamiliar with this LunarLander project. Keep the editable manuscript, optional figures and PDF under `local-notes/report/`. Name the PDF `report.pdf`. The team will confirm individual contributions later. A draft may mark those entries as pending. The submission copy must include a confirmed entry for each member.

1. **Abstract and introduction.** State the project question explicitly. Can a permitted eight-dimensional input make the pinned C controller return `output[3] <= output[0]`? Give the answer and explain what evidence suffices to establish it.
2. **Background and methods.** Explain the eight inclusive input intervals, the single CPU inference and why equality violates the property. Describe how A draws uniform inputs, B uses candidates from one independent model response, and C tries grid corners first. State the common checker, 600-second budget, stopping rules and replay procedure. Identify the subsequent fixed-candidate study as a separate experiment.
3. **Comparison table.** Use one row per method from the original same-checker timed runs. Include elapsed seconds, valid and invalid counts, both output scores, verdict, stopping reason, and the repository path to that row's JSON. For B, identify the archived proposal wait and the local checking time. Show one exact eight-value witness with its replay command. Separately report the December 9 post-review C reproduction from `code/results/assisted-reviewed-2026-12-09.json`; do not merge its timing into the original table because its checker binary hash differs.
4. **Findings and limitations.** Interpret the comparison and explain what the witnesses establish. Use a separate paragraph or table for follow-up counts and score gaps. Identify which candidates each method covered and state the denominator. Discuss what one timing per method, one model response, and a finite grid leave unresolved. Distinguish a controller score comparison from a landing outcome. Include a figure only if it helps explain a finding, with a caption naming the data and units.
5. **Member contributions and AI use.** Give Heesang Kim and Jeehun Chung separate entries. Use confirmed actions and identify any supporting record. The team has deferred the final contribution statements. Use “Pending team confirmation” where needed. Document GPT-6.2 coding assistance and the independent proposal session separately from student contributions.
6. **Conclusion and supporting files.** Answer the question in plain language. Beside each main result or in a compact evidence table, name the precise repository-relative file and the field, row or group supporting the claim. Keep paths readable in the exported PDF. Give the build and verification commands from the README.

Before exporting, check every table value against its named source, including units, rounding and denominators. Check that the PDF contains the question, methods, comparison table, findings, limitations, both contribution entries, and file references for every main result. If evidence is missing, flag the specific gap in the draft.

## Repository evidence

| Claim or section | Files and fields to use |
| --- | --- |
| Project, team, property and common checker | `README.md` for names, pinned source links and commands. `code/src/checker.c` for validation and comparison. `code/scripts/experiment.py` and `code/scripts/assisted.py` for generation, stopping and replay. |
| Original A/B/C comparison and exact witnesses | `code/results/comparison.md`, backed by `code/results/baseline.json`, `code/results/direct.json` and `code/results/assisted.json`. Read `elapsed_seconds`, `valid`, `invalid`, `stop`, `witness` and `replay`. |
| B latency and C review provenance | `code/results/direct.json` fields `proposal_seconds` and `checking_seconds`; `code/prompts/direct-session.md` for the timing interval; `code/prompts/assisted-review.txt` for the December 9 review; `code/results/assisted.json` for the pre-review pilot; and `code/results/assisted-review-rerun-2026-12-09.md` for the separate reproduction and checker-hash caveat. |
| Follow-up counts, gaps and coverage | `code/results/profile/summary.json` groups `methods`, `groups`, `first_32` and `near_endpoint_axis_counts`. Use `code/results/profile-findings.md` for interpretation and `code/scripts/profile_search.py` for calculations. |
| Optional axis figure or candidate-level claim | `code/results/profile/summary.json` field `endpoint_effects` for matched endpoint changes. Use `code/results/profile/checks.jsonl` for individual evaluated inputs, scores and verdicts. |
