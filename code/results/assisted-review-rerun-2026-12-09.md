# Method C: post-review reproduction

This is a separate record for the C run performed after the project member reviewed and approved the existing grid-generation strategy on December 9, 2026. The generator was unchanged. This run confirms the known counterexample; it is not a new first discovery.

The original December 3 C execution happened before the project member reviewed the script. It remains the original, pre-review pilot and is not retroactively described as reviewed. The December 8 complete-grid profile is also retained as a separate exploratory analysis.

## Review and method

The project member reviewed a walkthrough of `code/scripts/assisted.py` and approved its existing candidate order:

1. Generate the 2^8 = 256 endpoint corners.
2. Generate the remaining three-level grid points containing at least one midpoint.
3. Use the same C checker to evaluate candidates in that order.

The full candidate set contains 3^8 = 6,561 unique points. The measured search stops at the first confirmed violation, candidate exhaustion, or the 600-second limit.

## Result

| Elapsed | Valid | Invalid | Verdict | Stopping reason |
|---:|---:|---:|---|---|
| 0.005532 s | 1 | 0 | Violation confirmed | First confirmed violation |

The first candidate is the all-lower-endpoint corner. Its scores were `output[0] = -1.34614897` and `output[3] = -2.35903144`, so `output[3] <= output[0]`. The saved witness and row-level log are in `assisted-reviewed-2026-12-09.json` and `assisted-reviewed-2026-12-09-checks.jsonl`.

Replay the result from the repository root:

```powershell
.venv/Scripts/python.exe code/scripts/experiment.py replay code/results/assisted-reviewed-2026-12-09.json
```

## Checker identity and comparison scope

The run used the same pinned network revision, compiler version, and flags as the original A/B/C runs, but it did not use the exact same checker executable. The new SHA-256 is `0f9c850c1f2816f85febdbbf1fffb00b637386aa27aaf22c9cf2ab3526e957b0`; the original comparison set records `0db6edc507b0a5d88074abc11e403bbb5803d92431d5b302e89f9a135ff031fa`. The recorded Windows build also changed from `10.0.26200` to `10.0.26300`.

Accordingly, `code/results/comparison.md` remains the original same-checker A/B/C timed comparison. This post-review C result is reported separately rather than mixed into that table. The original run and profile remain useful evidence, but their timing and binary identity must not be conflated with this reproduction.
