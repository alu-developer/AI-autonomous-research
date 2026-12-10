# Q1 results (machine-computed from `results/D.jsonl`, `results/L.jsonl` by the frozen `analysis.py`; not human-reviewed)

> **Erratum (2026-12-03, from the retroactive blind design review, `../design-review-test/results.md`; machine-produced, not human-reviewed).** (1) In family D, `grad_is` never left x = 0 (no biases, so the ReLU gradient there is exactly 0) and was therefore naive sampling; checked on main model D-0, where both return identical numbers. H1 and H3 below are driven by this bug and should be read as invalid, not as findings. (2) The target-shift bisection stopped at its [-60, 60] bracket for 59 of 144 D targets and 18 of 144 L targets, so those targets are not the drawn p*. (3) The intervals are 95% (2.5% tails), not 97.5% as written below. Numbers were not recomputed.
>
> **Amendment 2 (2026-12-03):** recomputed with N1, N2 and N4 fixed; see `amendment-2/results.md`. The main conclusion reverses: gradient IS now clearly beats naive sampling in family D. This file is kept unchanged as the record of the first run.



144 targets per family (24 models x 6), none excluded (ground-truth relative standard error stayed under 0.15). Rare targets (true p < 1e-4): 64 in family D, 95 in family L. Score = median over 10 repeats of |log10(p_hat / p)|; budget 2^14 model calls per estimate. Intervals: 97.5% cluster bootstrap over models. The run is the second one, after the ground-truth bug (see `deviations.md`, `spec.md` Amendment 1).

## Mean score on rare targets (lower is better) and share of estimates within a factor 2
| Estimator | Family D score | D within 2x | Family L score | L within 2x |
|---|---|---|---|---|
| naive | 1.28 | 25% | 0.94 | 28% |
| gld (Gaussian logit-difference) | 2.34 | 0% | 1.78 | 0% |
| ce_is (cross-entropy IS) | 2.25 | 5% | 1.56 | 20% |
| grad_is (gradient IS) | 1.36 | 22% | **0.02** | **100%** |
| const (knows the typical level) | 1.02 | - | 0.47 | - |

On moderate targets (p >= 1e-4): grad_is 0.09 (D) and 0.01 (L); naive 0.09 and 0.14; gld 0.80 and 1.03.

## Verdicts by the frozen rules
- H1 (importance sampling wins in family D): **not supported**. grad_is beats gld (+0.99 [0.57, 1.40]) but not naive (-0.08 [-0.22, 0.07]); ce_is is much worse than naive (-0.97 [-1.32, -0.64]).
- H2 (GLD barely better than a constant): the rule's output is "GLD not clearly better than constant", but the result is stronger than that: the constant beats GLD by 1.32 [1.10, 1.55] log10 units, i.e. GLD is much worse than guessing the typical level.
- H3 (Gaussianity matters, GLD's disadvantage smaller in the near-Gaussian family): **opposite direction**: (gld - grad_is) is 0.99 in D and 1.76 in L; interaction -0.77 [-1.23, -0.33].

## What this says (narrow)
1. In family L (almost linear network), gradient importance sampling is essentially exact at this budget (within a factor 2 in 100% of 144 targets) while naive sampling fails at rare targets. When the function is close to linear, finding the mode by gradient ascent and sampling around it works.
2. In family D (ReLU, large gain) the same method is no better than naive sampling on rare targets, so the ordering "importance sampling > extrapolation > naive" from Wu and Hilton's transformers did **not** carry over for the full ordering: it holds for grad_is vs the Gaussian extrapolation, not vs naive, and not for my cross-entropy variant.
3. The Gaussian extrapolation (GLD) was the worst method in both families, worse than a constant. Reason, found after the results (post hoc, exploratory): d is not Gaussian in either family; its skewness is -0.73 (D) and -0.53 (L) with a lighter upper tail than a Gaussian, so a fitted normal overshoots the tail.
4. **My family L did not test what I wanted.** A near-linear network has Gaussian logits z, but d = z_0 - logsumexp(z_rest) is a smooth minimum of Gaussians, not Gaussian. So H3 does not test "Gaussian vs non-Gaussian"; it only shows that the near-linear family is easier for gradient IS. This is a design error of mine, noticed after the results.

## Limits
- The ce_is final estimate uses a quarter of the budget (frozen design), which handicaps it against naive; it is a weak baseline, not a statement about cross-entropy importance sampling in general. Neither IS method was tuned.
- Untrained random networks and Gaussian inputs; one budget (2^14).
- Wu and Hilton's QLD and MH samplers are not implemented, so this is not a replication of their ranking.
