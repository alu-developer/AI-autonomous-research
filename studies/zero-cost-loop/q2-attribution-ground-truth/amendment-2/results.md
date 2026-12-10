# Q2 amendment-2 results (machine-computed from `results/q2.jsonl` by `analysis_a2.py`; machine-produced, not human-reviewed)

Rules: `amendment.md` (frozen before this run, after two rounds of blind review: `../../amendment-2-review/design-review.md`). The original run and results in `../results/` are unchanged.

## Reproduction
The re-run with the frozen harness and seeds reproduced the original run exactly: 160 of 160 models, same exclusions (none), identical AUROC for all five methods in all 160 models.

## The bug, measured on the 160 main models
- Largest `gxi_signed` score relative to the largest `gxi_abs` score of the same model: MAJ 3.3e-4, XOR3 1.1e-3, against 0.48 (AND) and 0.45 (MIX). On the odd functions the score is numerical residue.
- Oddness max|f(x) + f(-x)|: MAJ at most 0.024, XOR3 at most 0.010, against 43 (AND) and 29 (MIX). Every MAJ/XOR3 model met the precondition (ratio < 1e-2, oddness < 0.1); none was left uncorrected.
- Side note: the largest XOR3 residue (1.1e-3) is above the 1e-3 threshold of the first version of this amendment, so that rule would have mis-handled at least one model, as the round-1 reviewer predicted.

## Mean AUROC, primary rule (gxi_signed = 0.5 on MAJ and XOR3 by proof), 97.5% intervals
| Type | gxi_abs | gxi_signed | ig_abs | ablate0 | permute |
|---|---|---|---|---|---|
| AND | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| MAJ | 1.000 | 0.5 (exact, by symmetry) | 1.000 | 1.000 | 1.000 |
| XOR3 | 1.000 | 0.5 (exact, by symmetry) | 1.000 | 1.000 | 1.000 |
| MIX | 1.000 | 0.989 [0.980, 0.996] | 1.000 | 1.000 | 1.000 |

Top-k exact recovery: 100% for the four other methods everywhere; `gxi_signed` 100% (AND), 78% (MIX), undefined on MAJ and XOR3 (all bits tie).

## Verdicts by the frozen rules: determined by a proof and a ceiling, not empirical findings
| Hypothesis | Primary (97.5%) | Same at 95% | Uncorrected sensitivity (97.5%) | Original report |
|---|---|---|---|---|
| H1 (gxi_signed fails on XOR3, permute works) | supported | supported | **not supported** (XOR3 gxi_signed 0.824 [0.743, 0.889]) | not supported |
| H2 (all methods work on MAJ) | not supported | not supported | not supported | not supported |
| H3 (methods differ more on interaction-heavy functions) | not supported: spread difference -0.244 [-0.248, -0.240] | not supported | not supported: -0.173 [-0.270, -0.080] | not supported, "opposite direction", -0.17 |

How to read this:
1. **H1 flips** between the primary rule and the uncorrected numbers. The flip is about the residue, not about networks: with the exact value, `gxi_signed` carries no information on any odd function, so "fails on XOR3" is true by a two-line proof (odd f has an even gradient, so x_i * d_i f is odd and averages to 0 over the symmetric cube). It would be equally true for MAJ, which is not an interaction-heavy function.
2. **H2 fails for the same reason**: MAJ is odd. The original explanation "gxi_signed fails worst on majority, not on XOR" is withdrawn; it ranked residue (the erratum already said so).
3. **H3 "not supported"** is now driven by MAJ's spread of exactly 0.5 (from the symmetry) against XOR3 0.5 and MIX 0.011. It says nothing about interactions. The original "opposite direction" wording is withdrawn.
4. What stands: four of five textbook methods recover the relevant bits perfectly in all 160 models (ceiling). By the question's own decision sentence, the tiny exhaustively trained boolean setting **cannot discriminate these methods and should not be used** as a benchmark for them. This is unchanged from the original report.
5. Reviewer's construct point (stated limit): on non-odd functions too, mean(x_i d_i f) over the cube is zero for any multilinear function, so for a smooth network it measures curvature off the cube, not the boolean function. `gxi_signed` is not a meaningful attribution in this setting at all.

## What changed versus the first results
- Numbers of the four other methods: none.
- `gxi_signed` on MAJ and XOR3: 0.733 and 0.824 became 0.5 by proof; the original values were residue.
- Verdicts: H1 changes from "not supported" to "supported" under the primary rule, but only as a consequence of the proof; H2 unchanged; H3 unchanged in label, but the "opposite direction" reading is withdrawn.
- Intervals: now at the stated 97.5% level, 95% alongside; H3 now uses 10,000 resamples instead of 1,000.
- Post hoc: the analytic rule, the precondition and all readings above were set after the original results and after the review, but before this re-run.

## Proposed next step (not done; a new study is the author's decision)
If an empirical Q2 is wanted: redesign with non-uniform or biased inputs, held-out inputs, more relevant bits or label noise, so that methods can fail.
