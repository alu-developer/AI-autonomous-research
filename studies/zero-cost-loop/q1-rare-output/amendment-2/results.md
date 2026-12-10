# Q1 amendment-2 results (machine-computed from `results/D.jsonl`, `results/L.jsonl` by `analysis_a2.py`; machine-produced, not human-reviewed)

Rules: `amendment.md`, frozen before this run after two rounds of blind review (`../../amendment-2-review/design-review.md`). Same seeds, models, target draws, ground-truth code and repeats as the original run; fixes: `grad_is` start point (N1), bisection bracket (N2), interval level (N4). The original run and results in `../results/` are unchanged.

144 targets per family, none excluded (largest relative standard error of the ground truth 0.071 in D, 0.075 in L). All 288 targets now hit the drawn p* (within 0.01 in log10); D needed shifts up to 238, far outside the old [-60, 60] bracket. Rare targets (p < 1e-4): **103 per family** (originally 64 in D and 95 in L).

## Mean score on rare targets (median over 10 repeats of |log10(p_hat / p)|; lower is better) and share within a factor 2
| Estimator | D score | D within 2x | D floor hits | L score | L within 2x | L floor hits |
|---|---|---|---|---|---|---|
| naive | 2.11 | 21% | 92 / 1030 | 1.11 | 27% | 5 / 1030 |
| gld (Gaussian logit difference) | 1.84 | 7% | 0 | 1.77 | 0% | 0 |
| ce_is (cross-entropy IS, frozen version) | 3.35 | 4% | 149 / 1030 | 1.82 | 19% | 50 / 1030 |
| grad_is (gradient IS, fixed) | **0.23** | **68%** | 2 / 1030 | **0.02** | **100%** | 0 |
| const (knows the typical level) | 0.44 | - | - | 0.44 | - | - |

Moderate targets (p >= 1e-4, 41 per family): grad_is 0.08 (D) and 0.01 (L); naive 0.15 and 0.15; gld 1.25 and 1.09.

## Verdicts by the frozen rules (primary level 97.5%; identical at 95%)
| Hypothesis | Amended result | Original result |
|---|---|---|
| H1 (importance sampling wins in D: all of H1a, H1b, H1c) | **not supported**, only because of H1c | not supported (invalid: grad_is was naive sampling) |
| - H1a naive - grad_is | +1.88 [1.29, 2.65] | -0.08 [-0.22, 0.07] |
| - H1b gld - grad_is | +1.61 [1.21, 1.99] | +0.99 [0.57, 1.40] |
| - H1c naive - ce_is | -1.24 [-1.70, -0.83] | -0.97 [-1.32, -0.64] |
| H2 (GLD barely better than a constant) | "GLD not clearly better than constant": const - gld = -1.41 [-1.79, -0.97] | same label, -1.32 [-1.55, -1.10] |
| H3 (Gaussianity matters: interaction) | **inconclusive**: -0.13 [-0.56, 0.27] | "opposite direction", -0.77 [-1.23, -0.33] (invalid) |

## Post-hoc readings declared before the amended data (rules in `amendment.md`)
- **Gradient IS wins in family D: yes.** Both H1a and H1b have lower bounds above 0 at 97.5%. It is about 1.9 orders of magnitude more accurate than naive sampling on rare targets and within a factor 2 in 68% of estimates.
- **ce_is is worse than naive** (upper bound -0.83). This is an implementation result about the frozen, non-standard cross-entropy sampler (it weights by f instead of keeping an elite quantile, and the proposal collapses; 149 of 1030 D estimates fell below 1e-12). It says nothing about cross-entropy importance sampling in general.
- **H2 sign: GLD is worse than the constant**, by 1.4 orders of magnitude. The constant knows the target range (stated limit), so this mainly says GLD's tail extrapolation is badly off in both families.
- **H3 reading:** the guard fired. GLD does not beat naive or the constant in family L (1.77 vs 1.11 and 0.44), so **H3 says nothing about Gaussian extrapolation**. Components (D minus L, 97.5%): GLD +0.08 [-0.39, 0.52], grad_is +0.21 [0.13, 0.30]. GLD is equally bad in both families; grad_is is slightly worse in D.
- **Shape of d** (2^18 samples per main model; median [min, max] over 24 models): skew D -0.71 [-1.36, -0.06], L -0.50 [-0.76, -0.29]; excess kurtosis D 0.98 [0.34, 2.65], L 0.35 [0.11, 1.05]; 99.99% quantile in z units D 2.79 [1.84, 4.53], L 2.86 [2.41, 3.15] (a Gaussian has 3.72). Both families have a short upper tail, which is why a fitted normal overshoots; L is somewhat less skewed but not Gaussian.

## What changed versus the first results
1. **The main conclusion reverses.** Originally: "in family D gradient IS is no better than naive sampling, so Wu and Hilton's ordering did not carry over". That was the N1 bug. Now gradient IS is by far the best estimator in both families, and the ordering "importance sampling > extrapolation > naive" from Wu and Hilton holds for gradient IS in both families, but not for this cross-entropy variant.
2. H1's frozen verdict stays "not supported", but now for a different reason (a broken ce_is arm), as the round-1 reviewer predicted before the run.
3. H3 changes from "opposite direction" to "inconclusive", and by the declared guard it does not inform the Gaussianity question.
4. H2 unchanged in label; GLD is still far worse than the constant.
5. Target distribution: with the bracket fixed, D has 103 rare targets instead of 64, and they are rarer, which is why naive's D score got worse (1.28 to 2.11).
6. The original family-L premise problem remains: L is not a "Gaussian d" family.

## Limits (unchanged unless noted)
Untrained random networks on Gaussian inputs; one budget (2^14); ce_is is non-standard and handicapped (now documented, not repaired); grad_is in D is unstable (multi-modal objective, 100 Adam steps; round-1 reviewer) but still the best arm; families differ in activation and gain together; the fixes and post-hoc readings were chosen after the original results (before this run); same-model AI reviewers only. The original forecasts are not re-scored against these results.
