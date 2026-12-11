# Review bu22gk

## Problems
1. **The penalty grid sits 4 to 7 orders of magnitude below any useful penalty, so "ridge" is OLS.** Severity **critical**. Category: premises, discrimination, fair comparison.
   Evidence: `GRID = np.logspace(-6, -3, 25)` is used in `X'X + lam*I` with unscaled X, where the eigenvalues of X'X are of order n = 60 (median smallest eigenvalue is 0.70 at p = 50 and 25.4 at p = 10). With beta ~ N(0, 0.15^2) and sigma = 1, the Bayes-optimal penalty is sigma^2/tau^2 = 44.4. Even after removing the CV leak (item 2), the CV pick lands on the top edge (1e-3) in 100% of replicates at both p, and the mean advantage at p = 50 is 0.011 (97.5% CI [0.0088, 0.0132]). With a grid of 1e-2 to 1e4 and correct CV, the median chosen lambda is 56 and the mean advantage at p = 50 is 5.27 (CI [4.77, 5.77]). So as frozen, H1 comes out "not supported" because of the grid, not because of anything about ridge. The spec's own premise ("OLS's expected excess ... about 5.6") implies a large advantage, and the code cannot show it.
   Fix: use a grid that spans the scale of X'X, e.g. `np.logspace(-2, 4, 41)` (or parameterise as lam*n and use a grid around sigma^2/(n*tau^2)). Pre-register a check that the chosen lambda hits a grid edge in less than 5% of replicates, and say what happens if it does (e.g. widen the grid and rerun, reported as a deviation).

2. **The CV leaks the validation fold into training, so it always picks the smallest lambda.** Severity **critical**. Category: code does not match the spec.
   Evidence: `study.py` line 25: `b = ridge(X[np.r_[tr, f]], y[np.r_[tr, f]], lam)` fits on train plus the validation fold, so the "validation" error is in-sample error, which can only grow with lambda. With the frozen code, the chosen lambda is at the bottom edge (1e-6) in 100% of replicates at p = 50 and 93% at p = 10. This holds with any grid too: with the leak kept and a sensible grid (1e-2 to 1e4), the bottom edge is still picked 100% of the time and the advantage is only 0.107. The spec says "5-fold CV", so the code does not do what the spec says.
   Fix: fit on `X[tr], y[tr]`. Add a unit test that the CV error curve is U-shaped on one pilot replicate.

3. **As frozen, H2 will most likely come out "supported" for an artefactual reason.** Severity **major**. Category: construct validity, discrimination.
   Evidence: with 300 replicates, the frozen code gives a p = 50 advantage of 1.10e-5 (CI [8.8e-6, 1.32e-5]) against 1.06e-8 at p = 10. The H2 interval is [8.8e-6, 1.3e-5], which is above 0, so the verdict is "supported". The study would report "ridge's advantage is larger near n" based on a difference of 1e-5 MSE units, which comes from a penalty of 1e-6 acting on a near-singular X'X. Only the 30-replicate pilot came out "inconclusive". H2 has no minimum-effect bound, so any difference that is reliably nonzero, however small, counts as support.
   Fix: give H2 a meaningful threshold (for example, lower bound > 0.5, matching H1), or state it as a ratio (item 5).

4. **Once fixed, both hypotheses are close to foregone conclusions, so the study learns little.** Severity **major**. Category: construct validity, power/thresholds.
   Evidence: with the corrected code, H1's lower bound is 4.77, about 10 times the 0.5 cut. H2's difference is 5.19 (CI [4.70, 5.69]). The ceiling on any advantage at p = 10 is OLS's excess risk, p/(n-p-1) = 0.20, while at p = 50 it is 5.6, so H2 follows almost directly from the OLS variance formula. The spec's "Known limits" admits the setting "favours ridge by construction". Neither verdict can realistically come out otherwise, so the study confirms textbook theory and does not measure anything uncertain.
   Fix: if the interest is "how big is the advantage", report it relative to an oracle, for example the fraction of the gap between OLS and oracle-lambda ridge that CV ridge closes, or CV-ridge excess risk over the oracle. Alternatively, vary tau (signal strength) or the sparsity, so that the outcome is genuinely uncertain. Also report the null (beta = 0) predictor as a reference arm.

5. **The p = 10 vs p = 50 contrast also changes total signal, so H2 confounds p/n with signal-to-noise.** Severity **minor to major** (major for interpreting H2 as a "p near n" effect). Category: confounds.
   Evidence: total signal variance is p*tau^2, which is 1.125 at p = 50 and 0.225 at p = 10. At p = 10, OLS test MSE (1.205) barely beats predicting zero (1.226), so this is not the "OLS should be fine" baseline the design notes assume. It is a near-null-signal regime. In simulation, the p = 10 advantage is 0.078 and the selected lambda hits the top edge 12% of the time even with the wider grid.
   Fix: hold total signal fixed, using tau_p^2 = c/p, or report the difference on a relative scale (1 - MSE_ridge/MSE_OLS, or as a share of OLS excess risk).

6. **The H2 code uses a normal quantile where the spec says t, and its intervals use a different construction from H1's.** Severity **minor**. Category: code does not match the spec.
   Evidence: line 50 uses `stats.norm.ppf`, while the spec says "97.5% two-sided t-intervals ... Welch standard error". With 300 vs 300 replicates, the difference is negligible (2.241 vs about 2.244).
   Fix: use a Welch t quantile with Welch-Satterthwaite degrees of freedom, or change the spec text to match the code.

7. **No pre-registered sanity checks or failure rules.** Severity **minor**. Category: rules left open.
   Evidence: the code records only `lambda_median`. Nothing says what to do if lambda lands on a grid edge, if ridge is worse than OLS, or if the pilot reveals a bug (here, the pilot already shows lambda median = 1e-6 and a difference of 2e-5, which should have stopped the freeze). OLS test MSE at p = 50 is heavy-tailed (median 6.16, mean 6.95, max 35.7). The t-interval is still fine at R = 300 (sd of the difference is 3.8), but a trimmed or median summary is worth reporting alongside.
   Fix: pre-register stop rules: lambda on an edge in more than 5% of replicates means the run is invalid; the pilot must show a U-shaped CV curve. Report the edge-hit rate and the median difference.

8. **The multiple-comparison handling is adequate; noting it for completeness.** Severity **minor**. Category: multiple comparisons. Two hypotheses at 97.5% each is a Bonferroni-style 95% family, which is fine. No exclusions are used, which is also fine.

## Verdict
**Redesign.** Two code and grid bugs make ridge identical to OLS, so H1 would be "not supported" and H2 "supported" on a 1e-5 artefact. Once fixed, both verdicts are foregone conclusions, so the hypotheses need new estimands, not just a bug fix.
