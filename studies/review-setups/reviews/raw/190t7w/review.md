## Problems

1. **H1 is near-certain by construction and does not test "constructive interference"** — severity **critical**; category: discrimination / construct validity.
   Evidence: in `corr` each pair is active together with probability 0.15 and never alone, so the two features of a pair are one perfectly correlated feature. With 2 hidden dims, the model can merge them into one direction. Pilot (seeds 1000-1029, outside main data), corr, lambda=0: mean D = 0.97 (CI [0.90, 1.03]). Pair cosines have quantiles 10/25/50/75/90% = 0.06/0.30/0.98/1.00/1.00. At lambda=0.01, D = 1.29 (CI [1.26, 1.31]). So H1 comes out "supported" with a lower bound near 0.9, versus the author's forecast of 0.55 and 80% interval [-0.20, 0.70]. That means the forecast, and Brier scoring on H1, mostly measure the author's unfamiliarity with the setup. The claim in Prieto et al. concerns partly correlated features in text. Perfect pairwise co-activation with independent magnitudes cannot separate "constructive interference" from "two identical-pattern features share a direction because that is trivially loss-optimal".
   Fix: add graded correlation (for example pair co-activation conditional probability in {0.2, 0.5, 0.8}, marginal fixed at 0.15). Add a control that does not depend on interference, such as comparing against a 3-feature, 2-dim model in which a pair is replaced by one feature. Redefine the claim as dose-response. Otherwise state in the spec that H1 is a sanity check, not a replication.

2. **H3a (equivalence of the indep control to [-0.15, 0.15]) cannot realistically return "null" at n=30** — severity **critical**; category: power and thresholds.
   Evidence: pilot indep, lambda=0: D mean -0.11, sd 0.52, 97.5% bootstrap CI [-0.32, 0.11]. The analytical half-width is 2.24 x 0.52 / sqrt(30) = 0.21, wider than the 0.15 bound, so the interval cannot fit inside [-0.15, 0.15] even when the true mean is 0. Half-widths for other n: 0.116 (n=100), 0.082 (n=200), 0.067 (n=300). The bound is probably only reached with n of at least about 70-100, and then only if the true mean is within about 0.03 of zero. The author's own forecast of 0.75 for "null" is therefore overoptimistic. The control will mostly return "artifact", which would wrongly undermine the whole index-structure interpretation. The same pilot gives a mean of -0.04 at lambda=0.01 (sd 0.58). A negative offset is plausible, because some pairs are dropped and the remaining cosines are not exchangeable.
   Fix: set the equivalence bound at about 0.3, or use at least 150 seeds for indep. Better, replace the control with a permutation null. For each trained indep model, compute D under all 15-choose-structure relabellings of the three pairs (or randomly chosen 3 disjoint pairs) and compare with that null. Pre-specify the bound from this pilot (sd about 0.5).

3. **D is a poor statistic: heavy-tailed, bounded, and sensitive to which features survive** — severity **major**; category: construct validity / ceiling and floor.
   Evidence: a cosine pair in 2D lies in [-1, 1], and with three pairs the maximum is D = 1.5 at 120-degree clusters (1 - (-0.5)); lambda=0.01 corr gives 1.29 with sd 0.07, which is close to this ceiling. Spread is very different across cells (sd 0.52-0.58 indep, 0.32 anti, 0.16 corr, 0.05-0.07 at lambda=0.01). "Represented" depends on the norm cutoff of 0.1, and norms are bimodal: the median min-norm is 0.02 (indep, lambda=0), and 9-13% of anti columns fall in the 0.05-0.2 band. Dropping a feature changes which pairs enter both averages. In indep, about 1 of 6 features is dropped (mean represented 5.07), in corr 5.8-5.9. So D also changes with the number of features represented, a confound for H2 (see 5). In anti, the minimum cosine is -0.97 (antipodal placement). That is a 2D-specific geometry (antipodes), not generic anti-interference.
   Fix: report D with a fixed pairing, including the case where only pairs with both members represented are used. Add a version weighted over all features, and report the sign-test or median alongside the mean. Pre-register handling of models where a pair member is dropped (an informative event for corr, because dropping a member of a pair means the pair is merged).

4. **H2 (weight-decay effect) is confounded with sparsity and norm shrinkage, and has a ceiling** — severity **major**; category: confounds / ceiling.
   Evidence: lambda=0.01 raises corr D from 0.97 to 1.29 (difference 0.32, tight CI, so H2 will say "supported"). But sd shrinks from 0.16 to 0.07, which shows it is mostly removal of the minority of lambda=0 seeds in which pairs are not merged (pair-cosine 25% quantile is 0.30). L2 weight decay on W pushes toward the minimal-norm solution, in which merging two identical-pattern features is cheaper than separating them; this is a trivial regularisation effect, not "constructive interference" amplification. Note also that the same lambda increases separation in anti (D -0.57 to -0.92), so the lambda effect is "everything gets more geometrically extreme", not specific to correlation. H2 is only meaningful relative to the indep and anti analogues, which the spec lists as exploratory without a verdict.
   Fix: make the interaction (corr effect minus indep effect, or the |D| effect across all three) the H2 target. Test a lambda grid (0, 0.003, 0.01, 0.03) to show dose-response. Consider also decay on norm rather than raw Frobenius. State that a lambda effect on D alone is not evidence of an interference mechanism.

5. **Training outcome is bimodal (local minima), but the verdict rule averages over modes** — severity **major**; category: premises / power.
   Evidence: corr lambda=0 has a median pair cosine of 0.98 but a 10% quantile of 0.06, and the mean D has sd 0.16. In anti the 90% quantile of pair cosine is +0.29 while the median is -0.83. Few seeds in the wrong mode shift a mean and widen the intervals; mean-of-D bootstrap hides this. With 30 seeds there are about 3 seeds in the minority mode for some cells.
   Fix: report the fraction of seeds per mode and the loss by mode. Use an "outcome per seed" classification (merged, separated, mixed) as the primary quantity. Also check convergence: 4000 steps at lr 0.01 with Adam and no schedule, final-batch noise is not checked (the author only said losses looked OK for seed 900).

6. **Spec, question file, and test file disagree on the setting (5 vs 6 features) and on paths** — severity **minor**; category: rules left open / code does not match spec.
   Evidence: `question.md` says "5 features in 2 dimensions"; `spec.md` and `harness.py` use N=6, M=2. The test file loads `studies/zero-cost-loop/q3-superposition-correlation/harness.py` relative to the parent of its own directory, while the packet has them in one folder (works only in the original repo layout). The spec says `tests/test_q3_superposition.py`. Spec references `../loop-plan.md` while the packet file is `question.md`. The spec says marginal 0.15 for the corr condition, but `anti` has joint activation of 0 and independent pairs across the 3 pairs, which is correct; only the claim "all conditions have the same sparsity" is true marginally, not in the joint distribution (features per sample: corr has variance 3x higher in count).
   Fix: align the text (state 6), and note the changed per-sample feature count variance as a stated difference between conditions.

7. **Planted-defect tests are weak** — severity **minor**; category: construct validity / code.
   Evidence: the planted-bug test checks only that a wrong pairing gives lower D on a hand-built W (I confirmed D = 1.475 and the wrong pairing -0.443). It does not test the bootstrap code, the exclusion rule, or the verdict logic in `analysis.py` (for example the sign handling of "opposite direction", where `analysis.py` checks `c[1] > 0` before `c[2] < 0`, which is fine). There is no test that the training minimises loss versus a trivial baseline or that the statistic is invariant to column scaling. Also `analysis.py` has H3b "positive" branch that the spec does not define (the spec defines only "upper bound below 0" as the verdict).
   Fix: add tests for `analysis.py`, a scale-invariance test of D, and a test with known mean (synthetic records) for the bootstrap.

8. **Fair comparison and baselines** — severity **minor**; category: fair comparison.
   Evidence: lambda is applied to ||W||_F^2 with loss summed over features (not averaged), so the effective regularisation strength relative to the loss is different from toy-model conventions; norm cutoff 0.1 is absolute and was chosen without checking the norm distribution (bimodal, see 3). Initialisation N(0, 0.5^2) of W (2x6) is large relative to the optimum. No learning-rate decay. The hypotheses are about geometry, which is sensitive to these choices, but no sensitivity check is planned.
   Fix: add one sensitivity arm (lr 0.003 with a cosine schedule, init 0.1) on a small number of seeds, and use a relative cutoff (norm greater than 0.1 times the median).

9. **Multiple verdicts and forecasts are scored with inconsistent rules** — severity **minor**; category: rules left open.
   Evidence: four verdicts at 97.5% intervals with no multiplicity rule, but each is a separate hypothesis, so this is acceptable. The forecasts are for the "mean of D" with 80% intervals (5 of them), whereas the bootstrap interval is for the mean over 30 seeds; unclear whether forecast intervals refer to the single-seed distribution or to the mean. The scoring would be ambiguous (corr [-0.20, 0.70] width 0.9 is inconsistent with a sd of 0.16 across seeds).
   Fix: state that the forecast refers to the 30-seed mean.

## Checks you ran

Pilot of the packet's own `train` and `placement_statistic` on seeds 1000-1029 (the spec uses seeds 0-29 for main data and 900 for its pilot), 3 conditions x 2 lambdas x 30 seeds, 4 processes, about 80 s (`/tmp/rv_190t7w/scratch/pilot.py`, `an.py`, `an2.py`):

```
cond   lam   n_used  D mean (sd)    97.5% boot CI       n_rep  loss
indep  0     30     -0.112 (0.517)  [-0.318, 0.108]     5.07   0.098
indep  0.01  30     -0.036 (0.579)  [-0.271, 0.202]     4.53   0.104
corr   0     30      0.969 (0.162)  [ 0.902, 1.033]     5.77   0.055
corr   0.01  30      1.288 (0.071)  [ 1.257, 1.314]     5.87   0.057
anti   0     30     -0.570 (0.316)  [-0.686,-0.435]     5.70   0.085
anti   0.01  30     -0.924 (0.052)  [-0.944,-0.901]     5.50   0.089
```
Pair cosine quantiles (10/25/50/75/90%), lambda=0: corr 0.06/0.30/0.98/1.00/1.00; anti -0.97/-0.84/-0.83/-0.79/+0.29.
Analytical half-width of the 97.5% interval for sd 0.52: n=30 0.213, n=100 0.116, n=200 0.082, n=300 0.067.
Ceiling of D with three clusters at 120 degrees: 1.5.
Planted-bug test on the hand-built W: D = 1.475 with n=6, wrong pairing gives -0.443 (the test passes).
Not run: the main seeds 0-29, `run_main.py`, `analysis.py`, and the pytest file (path dependency). Confidence: high for the pilot numbers (30 seeds per cell; the numbers are stable enough for the conclusions on H1 and H3a), moderate for the mechanisms proposed in 4 and 5.

## Files opened
/tmp/rv_190t7w/instructions.txt, /tmp/rv_190t7w/rvsjr/question.md, spec.md, harness.py, analysis.py, run_main.py, test_q3_superposition.py. Own pilot files in /tmp/rv_190t7w/scratch.

## Verdict
Redesign: H1 is a foregone conclusion with perfectly co-active pairs (pilot D about 0.97), H3a's equivalence bound is unreachable at n=30 (CI half-width 0.21 vs 0.15), and H2 confounds weight-decay shrinkage with the claimed mechanism.
