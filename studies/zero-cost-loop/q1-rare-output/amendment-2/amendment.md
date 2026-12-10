# Q1 amendment 2 (2026-12-03): recompute with the review's bugs fixed

Machine-produced, single AI author, not human-reviewed. Written and committed **before** any amended main data existed.

## Why
The retroactive blind design review (`../../design-review-test/results.md`) found three defects in the frozen Q1 code that the original run used:
- **N1 (critical).** `grad_is` started Adam at x = 0. The networks have no biases, so in family D (ReLU) every hidden pre-activation is 0 there and the gradient is exactly 0: Adam never moved and `grad_is` was naive sampling on N(0, I) (confirmed on main model D-0). H1 and H3 of the original run are therefore invalid. In family L (leaky slope 0.95) the gradient at 0 is not zero, so L was not affected.
- **N2 (major).** The bisection for the target shift used the bracket [-60, 60] and stopped there silently; 59 of 144 D targets and 18 of 144 L targets are not the drawn p*. (Those targets' true p was still computed correctly from the histogram, so their scores are valid; only the target distribution differs from the spec, with fewer rare targets in D.)
- **N4 (major).** The spec says "97.5% two-sided (2.5% tails)", which contradicts itself; the code used 2.5% tails, i.e. 95% intervals.

## What changes (everything else is the frozen spec, unchanged)
1. `grad_is` starts from the best of 64 draws from N(0, I), ranked by the same objective it then maximises (log f(x) - |x|^2/2). The 64 draws count against the budget of 2^14 calls, so 2^14 - 100 - 64 samples remain. Steps, learning rate, proposal N(x*, I) and the estimator are unchanged. Same code in both families. The number 64 was chosen before any pilot and not tuned.
2. The bisection bracket is the histogram range [-400, 400]; the code raises if a target lies outside it (100 halvings instead of 80, to keep the same resolution).
3. Interval level: primary 97.5% two-sided (1.25% tails), the level the spec names in words; 95% (2.5% tails, what the code did) reported alongside. If a verdict differs between the two, both are reported and the 97.5% one is primary. Chosen as primary because "97.5%" is the stated level and the stricter one.
4. Verdicts are re-derived by the frozen rules (H1, H2, H3 unchanged) from a complete new run with the same seeds, models, target draws, ground-truth code and repeats (`run_main_a2.py`, `harness_a2.py`). The original run and its results stay in `../results/` unchanged.

## What is now post hoc
- The fixes themselves were chosen after seeing the original results (and after the review). The start rule in point 1 is one of several reasonable fixes (random start, multi-start, small bias); I chose it because it uses the method's own objective and keeps the budget fixed, not because of its effect on any result. No amended result existed when it was chosen.
- The pilot `pilot_a2.py` (non-main seeds 1000-1001, output `pilot_a2.txt`) checked mechanics only: the start point is away from 0 (|x0| 2.8-5.0, gradient norm 14-24), and the new bisection hits the drawn targets. It also printed four grad_is estimates; on D seed 1001 two were far off (1e-12 vs 5e-6). I did not change anything because of this.
- The original forecasts were written for the frozen design; they are not re-scored against the amended results (the amended result is not what they were forecasting). Family L's premise problem (d is not Gaussian, so H3 does not test Gaussianity) is not fixed by this amendment and remains a stated limit: H3 is read only as "the gap between GLD and gradient IS differs between the two families".
- Not fixed and still limits: ce_is uses a quarter of the budget for its final estimate; the constant baseline knows the target range; families differ in activation and gain together.

## Changes after blind review round 1 (2026-12-03, still before any amended main data; log: `../../amendment-2-review/design-review.md`)
- Paths in `run_main_a2.py` and `analysis_a2.py` are anchored to this folder (the review showed that launching from the parent folder would have resumed the old results and skipped the re-run).
- If `delta_for_p` raises (target outside [-400, 400]; it cannot happen for p* in [3e-6, 1e-3] and did not in the pilots), the run aborts and a further amendment is written.
- Declared now, before the data, how H1 is read: the frozen rule is applied as written and is primary. Because the frozen `ce_is` is not a standard cross-entropy method (it weights samples by f instead of keeping an elite quantile, so a single sample dominates and the proposal collapses; reviewer pilot: weight ESS 1.0-1.7, D error 2.29 vs naive 1.68), H1c is expected to fail for an implementation reason. The parts H1a (naive vs grad_is) and H1b (gld vs grad_is) are therefore also reported on their own, labelled as a post-hoc reading. `ce_is` is not repaired: that would be a new estimator chosen after a pilot.
- H3 is also reported as its two components (GLD in D vs L; grad_is in D vs L), so a reader can see which arm moves.
- Added descriptives: floor hits (estimate below 1e-12) per estimator; within-factor-2 shares were already in the frozen analysis.
- The reviewer's pilot (seeds 1000-1007) showed grad_is in D is unstable (multi-modal objective, 100 Adam steps do not converge, one weight can carry most of the total). Not changed (a multi-start would be a new design choice); stated as a limit.

## Changes after blind review round 2 (2026-12-03, before any amended main data)
Round 2 found no critical problem, so by `docs/design-review.md` step 6 the review stops here; the remaining points are fixed as reporting rules or stated limits. All of these are **post-hoc readings declared before the amended data**; the frozen verdicts stay primary and are reported first.
- **H1a/H1b rule:** "gradient IS wins in D" if the lower bounds of H1a (naive - grad_is) and H1b (gld - grad_is) are both above 0 at 97.5%; "no" if either upper bound is below 0; else inconclusive. H1c is reported as "ce_is worse than naive" if its upper bound is below 0.
- **H3 reading and guard:** a frozen "supported" is reported only as "the gap between GLD and grad_is differs between the families (activation and gain differ together)", never as "Gaussianity matters". If GLD does not beat both naive and const in family L, H3 says nothing about Gaussian extrapolation at all. Both components (GLD D-L, grad_is D-L) get cluster-bootstrap intervals. The shape of d (skew, excess kurtosis, 99.99% quantile in z units) is reported per family from `diag_d.py` (2^18 samples per main model). The reviewer's pilot (seeds 1000-1002) found L no more Gaussian than D.
- **H2 sign:** besides the frozen verdict, report "GLD worse than constant" if the upper bound of const - gld is below 0.
- If a run aborts (bisection out of range), its partial `results/` is moved aside and a further amendment writes to a new folder.
