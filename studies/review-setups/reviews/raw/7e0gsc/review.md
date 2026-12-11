## Problems

1. **Penalty grid is effectively zero, so "ridge" is OLS** — severity **critical** — Premises / Discrimination / Floor.
   Evidence: spec grid `logspace(-6,-3,25)`. Nothing was checked against X'X scale. For n=60, p=50 the smallest eigenvalue of X'X is about 0.33 (largest about 221), so a lambda of at most 1e-3 changes the fit by about 0.3% in the worst direction. For p=10 the smallest eigenvalue is about 21. The oracle penalty for this prior is sigma^2/tau^2 = 1/0.15^2 = 44, about 4e4 times the grid maximum. Pilot (30 reps, my run of the packet code): mean diff at p=50 = 2.2e-5 (97.5% CI [-1.1e-5, 5.6e-5]); at p=10 = 1.1e-8. CV picked lambda=1e-6 (the grid minimum) in 30/30 (p=50) and 28/30 (p=10) replicates. Fixed lambda=1e-3 gives a mean diff of 0.011 at p=50 and 1e-5 at p=10. Fixed lambda=44 (200 reps, my own script) gives 5.05 (sd 3.4) at p=50 and 0.10 (sd 0.09) at p=10. So the study as frozen compares OLS with OLS. H1 would return "not supported" and H2 would return an essentially trivial positive or inconclusive result, and neither would say anything about ridge with a sensible penalty. Fix: use a grid that spans the relevant scale (for example logspace(-2,4) or a scale relative to n, such as lambda = n*alpha), and show before freezing that the CV choice lies strictly inside the grid in pilot data.

2. **CV code leaks the validation fold into training** — severity **critical** — code vs spec.
   Evidence: in `cv_lambda`, `ridge(X[np.r_[tr, f]], y[np.r_[tr, f]], lam)` fits on `tr` plus `f`, i.e. all the data, and then scores on `f`. The validation error is therefore in-sample, and it is monotone-ish in lambda, favouring the smallest penalty. This alone explains the grid-minimum picks in problem 1, and it would still bias CV towards under-regularisation after the grid is fixed. The spec says "5-fold CV ... lowest mean validation MSE", so the code does not match the spec. Fix: fit on `X[tr], y[tr]` only. Add a test that CV-selected lambda is at least about 1 on a pilot at p=50.

3. **H1 threshold and its justification are mismatched** — severity **major** — Power and thresholds / Premises.
   Evidence: the spec says the 0.5 threshold is chosen relative to OLS excess MSE of about 5.6 (50/9 = 5.56, correct for sigma=1). Ridge cannot recover all of that. With the oracle lambda the mean gain is about 5.05, and the per-replicate sd is 3.4, so the CI half-width at 300 reps is about 0.5. Power for H1 with a correct ridge is therefore ample, but the 0.5 bound is arbitrary (about 9% of the excess) and was not related to any effect size of interest. Fix: justify the bound or state it as a fraction of OLS excess risk, and re-run the pilot with the corrected code to confirm the CI width.

4. **H2 compares absolute differences across p that have very different OLS risk** — severity **major** — Construct validity / Confounds.
   Evidence: OLS excess MSE is about p/(n-p-1): 5.6 at p=50 and 0.2 at p=10. Total signal variance also differs (p*0.0225: 1.1 vs 0.23). The absolute advantage is almost guaranteed larger at p=50 for any shrinkage method, and for the oracle lambda it is 5.05 vs 0.10. So H2 "supported" is near-certain and nearly tautological. It does not test whether ridge/CV is relatively better "near n". The signal-to-noise ratio also changes with p (total signal variance of about 1.1 vs 0.23), which confounds p with SNR. Fix: also report the ratio of the gain to OLS excess risk (or to OLS test MSE), and include a p-sequence (10, 30, 50, 55) to show the shape.

5. **Welch interval for H2 uses the normal quantile; H1 uses t** — severity **minor** — Rules left open / code vs spec.
   Evidence: spec says "Welch standard error" and `stats.norm.ppf` is used. At 300 reps the difference is negligible. Also the p=50 differences are right-skewed and heteroscedastic (sd 3.4 vs 0.09), so the t-interval is fine at n=300 but Welch's df should be mentioned. Fix: state the choice; use the t quantile with Welch-Satterthwaite df.

6. **Seeds and RNG reuse make the p=50 and p=10 replicate streams unrelated, and the pilot is not used to gate the freeze** — severity **minor** — Rules left open.
   Evidence: the seed `[20261203,p,rep,tag]` is distinct per p, which is fine. But the pilot exists and the pilot output was evidently not checked, since it shows a degenerate result (problem 1). Fix: add a rule that pilot diagnostics (selected lambda not on the grid edge) must pass before the main run.

7. **Single prior (beta ~ N(0, tau^2)) is exactly the ridge model, so ridge is Bayes-optimal at its oracle lambda** — severity **minor** — Construct validity.
   Evidence: spec Known limits admits this. The result is an upper bound on the ridge advantage, not an estimate for realistic data. Fix: add the headline caveat to the verdict text, and optionally add a sparse-beta arm.

## Checks you ran

```
python3 chk.py   # imports /tmp/rv_7e0gsc/rkfdn/study.py, runs 30 pilot seeds (tag 1) per p
50 [2.2e-05, -1.1e-05, 5.6e-05] [(1e-06, 30)]
10 [1.09e-08, 7.8e-09, 1.4e-08] [(1e-06, 28), (1.3e-06, 2)]
oracle lam 44.4
50 eig min/max [0.335 220.9]
10 eig min/max [20.9 105.9]
fixed lam 0.001 -> mean(sd): p50 0.0105(0.021), p10 1.0e-5(7.8e-6)
fixed lam 44    -> mean(sd): p50 5.05(3.40),   p10 0.102(0.090)
```
The main data were not run. The fixed-lambda checks used my own seeds (tag 9).

## Files opened
- /tmp/rv_7e0gsc/instructions.txt
- /tmp/rv_7e0gsc/rkfdn/spec.md
- /tmp/rv_7e0gsc/rkfdn/study.py

## Verdict
**Redesign** (a small one): the grid makes ridge indistinguishable from OLS and the CV code leaks the validation fold, so as frozen the study compares OLS with OLS. Fix the grid and the leak, re-pilot, and replace the absolute-difference H2 with a relative measure before running.
