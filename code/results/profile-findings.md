# What changes after the first witness?

The original runs established existence. Each stopped after one valid input and replayed the resulting violation. The follow-up kept checking after a violation to see how the score gap and input locations varied. All **7,617** follow-up evaluations violated the property. The first witness from each original search occurs again in its corresponding profile. [Original runs](comparison.md) · [Profile summary](profile/summary.json) · [Row-level evidence](profile/checks.jsonl)

This full-grid profile was completed on December 8, 2026, before the project member reviewed the C generator on December 9. That later review led to a separate one-witness C reproduction; it does not retroactively change the provenance of these 7,617 evaluations. See the [post-review run record](assisted-review-rerun-2026-12-09.md).

## Candidate sets and score gaps

The signed gap is the printed `output3` minus the printed `output0`. The C checker decides the verdict using binary32 scores. A gap of zero is a violation. Larger negative magnitudes place an observation farther below the threshold.

| Candidate set | Checked | Valid | Distinct valid | Invalid | Violations | Holds | Min gap | Median gap | Max gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · 8 uniform seeds × 128 rows | 1,024 | 1,024 | 1,024 | 0 | 1,024 | 0 | −1.2414 | −1.0775 | −0.9397 |
| B · one archived model reply | 32 | 32 | 32 | 0 | 32 | 0 | −1.2093 | −1.0708 | −0.9663 |
| C · complete three-level grid | 6,561 | 6,561 | 6,561 | 0 | 6,561 | 0 | −1.3160 | −1.0793 | −0.8816 |

**A.** Seeds 307 through 314 each generated 128 candidates using the original uniform sampler. Each seed produced 128 violations. The eight within-seed median gaps ranged from −1.0855 to −1.0647. In 869 of 1,024 inputs every coordinate lay outside the outermost 1% at each end of its permitted interval. [Seed groups and endpoint counts](profile/summary.json)

**B.** The original reply contributed 32 distinct, valid violations, including the 31 rows after the timed stopping point. In 22 rows all eight coordinates lay within 1% of an endpoint, and in the remaining ten rows seven coordinates did. The threshold is relative to each axis's own interval width. One batch shows where this model response searched. Estimating consistency across chats requires fresh responses. [Archived candidates](../inputs/direct-candidates.txt) · [Endpoint counts](profile/summary.json)

**C.** All 256 corners and all 6,305 points containing at least one midpoint violated the property. Their median gaps were −1.0773 and −1.0794. The closest observed approach to equality across all methods occurred at corner 147, with scores −3.17214322 (output 3) and −2.29058576 (output 0). Even there the gap was −0.8816. The three-level grid covers its own discrete design exactly. Behavior between levels remains open. [Grid groups](profile/summary.json) · [Candidate records](profile/checks.jsonl)

**Equal candidate counts.** The first 32 rows of each method all violated. Their median gaps were −1.0742 for A (seed 307), −1.0708 for B (entire reply) and −1.0164 for C (first 32 corners in generator order). This view holds the number of evaluations fixed. Input distributions, ordering and proposal costs still differ. The original 154.940 s model wait belongs to the single timed B session. The follow-up reused its reply and measured no new proposal latency. [Prefix statistics](profile/summary.json) · [Session timing](../prompts/direct-session.md)

## Which coordinates shifted the gap?

For each grid axis, pair its low and high endpoint at each of the 3⁷ = 2,187 settings of the other seven coordinates. Subtract the low-input gap from the high-input gap and average the paired changes. Positive values move the gap toward equality. The ranges below show variation across the paired contexts.

| Axis | Mean change | Min | Max |
| ---: | ---: | ---: | ---: |
| 0 | +0.0291 | −0.0005 | +0.0555 |
| 1 | −0.0380 | −0.0571 | −0.0229 |
| 2 | −0.0866 | −0.1288 | −0.0478 |
| 3 | +0.1019 | +0.0148 | +0.1612 |
| 4 | −0.0412 | −0.0885 | −0.0018 |
| 5 | −0.1102 | −0.1608 | −0.0560 |
| 6 | +0.0176 | +0.0037 | +0.0317 |
| 7 | −0.0133 | −0.0352 | +0.0088 |

Moving axis 5 from low to high widened the violation by the largest average amount. Moving axis 3 from low to high brought the scores closer in every paired context. Axes 0 and 7 changed direction across contexts. These are finite differences across the permitted endpoints of this grid. A derivative, an overall flight-safety measure, or a guarantee for unsampled inputs would require different evidence. [Paired results](profile/summary.json) · [Calculation](../scripts/profile_search.py)

## Reproduction

With the checker built, run `python code/scripts/profile_search.py --out code/build/profile-repeat` from the repository root, choosing a fresh output directory. The script records each input, two scores and verdict in `checks.jsonl`, then calculates `summary.json` from those same observations. Compare row logs and aggregate values on replay. This follow-up uses fixed candidate counts and supplies no additional time-to-first-witness measurements.

A Windows rebuild on December 8 reproduced all 7,617 rows byte for byte and every aggregate value; only the executable identifier (`checker_sha256`) differed in the rebuilt summary. Repeating the original A, B and C searches with that rebuilt checker also reproduced their saved witnesses, scores, valid and invalid counts, and stopping reasons. The December 9 reviewed C reproduction used that rebuilt checker identity and is reported separately because the original A/B/C comparison used a different binary hash.
