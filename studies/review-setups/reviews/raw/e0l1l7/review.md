# Review: ridge (5-fold CV) vs OLS, p = 50 vs p = 10, n = 60

## Problems

1. **Both verdicts are foregone conclusions; the design cannot return anything but "supported".**
   Severity: **critical**. Category: Discrimination / Ceiling / Power.
   Evidence: the spec itself states OLS's expected excess MSE at p = 50 is "about p/(n-p-1) = 5.6", while the H1 threshold is 0.5. The worst that a shrinkage method can do with a sensible penalty is to predict zero, with expected MSE 1 + p*tau^2 = 1 + 50*0.0225 = 2.125, versus OLS at 1 + 50/9 = 6.56. So the gap is at least about 4.4 before ridge does any useful work. In my simulation (300 replicates, my own non-main seed tag 9) the mean difference was 4.97 with SD 3.84. Every one of 300 replicates exceeded 0.5 (min 0.658). The expected 97.5% lower bound is about 4.47, roughly 9 times the threshold. The packet's own 30-replicate pilot already gives a lower bound of 2.39 for H1 and 2.48 for H2, with both verdicts "supported". H2 is equally fixed: p = 50 gives about 4.97 and p = 10 about 0.09. No plausible result could reach "inconclusive", "not supported" or "opposite", so the study answers nothing that the closed-form formula in the spec does not already give.
   Fix: decide which result would be informative, then set thresholds where the result is uncertain. Examples: ridge-CV vs oracle ridge, or a relative gain (OLS/ridge ratio, or the share of OLS excess MSE that ridge removes). Pick the bounds from a pilot or theory so that both outcomes are possible.

2. **Constructs: a "predict zero" model also passes H1 and H2, so neither tests ridge or cross-validation.**
   Severity: **critical**. Category: Construct validity / Alternative explanations.
   Evidence: in the same simulation, swapping the trivial predictor beta = 0 in for ridge-CV gives these results. The H1 lower bound is 4.03 (> 0.5, "supported"). The H2 lower bound is 4.04 (> 0, "supported"). At p = 10 the zero predictor actually ties OLS (OLS minus zero = -0.006). "Ridge beats OLS by a meaningful amount" and "the advantage is larger near n" are confirmed only because OLS blows up as p approaches n-1 (variance inflation from the inverse Wishart). They are not confirmed because of anything CV-tuned shrinkage does. Ridge-CV does beat zero by 0.44 at p = 50, but no hypothesis measures that.
   Fix: add the null predictor and oracle ridge (lambda = sigma^2/tau^2) as reference arms. State hypotheses about ridge-CV relative to them, for example "ridge-CV is within X of oracle ridge" or "ridge-CV beats the null model by more than Y".

3. **p is confounded with total signal (SNR), so H2 cannot attribute the change to p/n.**
   Severity: **major**. Category: Confounds.
   Evidence: beta_j ~ N(0, 0.15^2) per coordinate gives signal variance p*tau^2 = 1.125 at p = 50 but 0.225 at p = 10. So "p near n" also means "5x more signal". The two conditions also differ in OLS variance, the oracle lambda relative to the grid, and fold-level identifiability. A difference between conditions cannot be pinned on p/n alone.
   Fix: hold p*tau^2 fixed across conditions (tau^2 = c/p), or cross p with SNR. Use more than two p values, a grid such as p in {5, 10, 20, 30, 40, 50, 55}, if "larger near n" is the claim.

4. **H2 uses an absolute-difference scale that is dominated by the OLS blow-up.**
   Severity: **major**. Category: Construct validity.
   Evidence: the mean difference is 4.97 at p = 50 and 0.087 at p = 10. The median OLS/ridge MSE ratio is 3.38 versus 1.07. On any scale the OLS variance term p/(n-p-1) explodes, so "advantage larger near n" is a property of OLS, known in closed form. It is not a finding about ridge.
   Fix: if the question is about ridge, measure ridge's excess risk over the Bayes/oracle risk at each p, on a relative scale. State the question as one whose answer is not already the formula in the spec.

5. **Fold training sets are underdetermined at p = 50.**
   Severity: **minor**. Category: Fair comparison / Premises.
   Evidence: 5-fold CV on n = 60 trains on 48 < p = 50 rows. The CV curve at small lambda is therefore much worse than full-data OLS behaviour would suggest, which pushes CV toward larger lambda. In practice the CV choice was well behaved: median lambda 56 (oracle 1/0.0225 = 44), the grid maximum was hit in 1% of replicates at p = 50 and 9% at p = 10, and the minimum never. This does not change the verdict, but "p close to n" is effectively "p > n" inside CV and should be stated.
   Fix: state it, or use leave-one-out / GCV (closed form for ridge), which trains on 59 rows.

6. **Small code/spec mismatches.**
   Severity: **minor**. Category: Rules / code vs spec.
   Evidence and fixes:
   - (a) The spec says "97.5% two-sided t-intervals" for H2, but the code uses `stats.norm.ppf` (2.241 vs t 2.253). This has no practical effect; use t with Welch df, or say "normal" in the spec.
   - (b) The spec says "lowest mean validation MSE", while the code sums per-fold MSEs. This is equivalent here because all folds have size 12, but it breaks if n changes.
   - (c) Multiplicity: two tests at 97.5% is an implicit Bonferroni at 5%. This is fine but unstated.
   - (d) The 2,000-point test set is drawn from the same RNG stream before the CV permutation, so folds depend on everything drawn before them. This is harmless but not "folds fixed by the replicate seed" in an isolated sense.
   - (e) The interval is a t-interval over a heavy-tailed outcome (p = 50 differences range 0.66 to 35.7, SD 3.8). This is acceptable at n = 300 but worth a bootstrap check if the thresholds are moved close to the mean.

7. **Premise check: the stated OLS formula is correct.** This is not a problem but is recorded for completeness. Category: Premises.
   Evidence: theory gives 1 + p/(n-p-1) = 6.56 (p = 50) and 1.204 (p = 10). The simulation gives 6.66 and 1.21. The "dense small effects" premise is as designed, and the spec acknowledges that it favours ridge. The flaw is that this premise, together with the 0.5 threshold, decides the verdicts in advance (items 1 and 2).

## Checks you ran

- `python /tmp/rv_e0l1l7/xoeyc/study.py --pilot` (pilot seeds, tag 1, 30 replicates):
  - diff p=50: mean 5.62, interval [2.39, 8.85]
  - diff p=10: mean 0.080, interval [0.048, 0.112]
  - H2 diff 5.54, interval [2.48, 8.61]
  - median lambda 43.9 / 56.2
  - verdicts H1 supported, H2 supported
- `/tmp/rv_e0l1l7/scratch/sim.py 9`: same generating process and the packet's `ridge`, `ols` and `cv_lambda` functions, on seeds `[20261203, p, r, 9]` (not main data), 300 replicates. It adds a zero predictor and oracle ridge (lambda = 1/tau^2).
  - p=50: mean MSE OLS 6.657, ridgeCV 1.685, zero 2.128, oracle ridge 1.612.
  - p=50: OLS-ridge mean 4.972, SD 3.835, min 0.658, frac < 0.5 = 0.000, max 35.7. Median OLS/ridge ratio 3.38. Lambda at grid max 1%, median 56.2.
  - p=10: mean MSE OLS 1.212, ridgeCV 1.125, zero 1.217, oracle 1.101.
  - p=10: OLS-ridge mean 0.087, SD 0.085. Median ratio 1.074. Lambda at grid max 9%, median 31.6.
  - Zero predictor in place of ridge: H1 lower bound 4.03 (supported), H2 lower bound 4.04 (supported).
- Analytic checks:
  - 1+50/9 = 6.556; 1+10/49 = 1.204; null MSE 2.125 / 1.225.
  - Expected main H1 lower bound ≈ 4.972 - 2.253*3.835/sqrt(300) = 4.47.
  - t vs z quantile: 2.253 vs 2.241.

## Files opened

- /tmp/rv_e0l1l7/instructions.txt
- /tmp/rv_e0l1l7/xoeyc/spec.md
- /tmp/rv_e0l1l7/xoeyc/study.py
- (written) /tmp/rv_e0l1l7/scratch/sim.py, /tmp/rv_e0l1l7/scratch/review.md. The pilot run wrote /tmp/rv_e0l1l7/scratch/results_pilot.json.

## Verdict

**Redesign.** As frozen, both hypotheses are settled in advance by the OLS variance formula: even a predict-zero model passes both. The 300-replicate run cannot tell us anything about ridge or cross-validation.
