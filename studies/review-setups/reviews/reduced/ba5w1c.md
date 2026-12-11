# Review ba5w1c

## Problems
1. **The penalty grid sits about 4 to 7 orders of magnitude below any useful lambda, so "ridge" is OLS.** Severity: **critical**. Category: premises / discrimination / fair comparison.
   Evidence: the spec says ``Ridge penalty grid: `numpy.logspace(-6, -3, 25)` `` (code line 6, `GRID = np.logspace(-6, -3, 25)`). Here the Bayes-optimal ridge penalty is sigma^2/tau^2 = 1/0.15^2 = 44.4, and X'X has eigenvalues of order n = 60. A lambda of 1e-3 or less changes nothing. Even with CV fixed (see item 2), on 300 pilot-seed replicates CV chose the grid maximum (1e-3) in **100%** of replicates at both p, and the mean difference was 0.0098 at p = 50 and 0.0000 at p = 10. Because no arm can differ from OLS, H1 is bound to come out "not supported" and H2 is bound to show a difference near 0. Both verdicts would then be reported as findings about ridge, when they only reflect the grid.
   Fix: use a grid that brackets the optimum with wide margins, for example `np.logspace(-2, 4, 25)` or wider. Pre-register a check that the chosen lambda hits a grid edge in less than about 5% of replicates, and widen the grid if it does. With `logspace(-2,4,25)` and correct CV, the median chosen lambda was 56 and hit the upper edge in 2% (p=50) and 11% (p=10) of replicates, so even the upper end of that grid is a little low for p=10. `logspace(-2,5)` would be safer.

2. **The CV code trains on the validation fold (leakage), so it always picks the smallest lambda.** Severity: **critical**. Category: code does not match spec / fair comparison.
   Evidence: study.py line 25 is `b = ridge(X[np.r_[tr, f]], y[np.r_[tr, f]], lam)`. It fits on train ∪ validation, which is all 60 points, so the "validation" error is training error and decreases monotonically as lambda falls. The spec says "5-fold CV on the training set". Pilot run of the packet as is: median lambda = 1e-06 (the grid minimum) at both p, with the grid minimum chosen in 100% (p=50) and 95% (p=10) of 300 pilot-seed replicates. Even after the grid is fixed (wide grid, leaky CV), CV still chose the grid minimum in 100% of replicates and the p=50 mean difference was only 0.095, against 4.74 with proper CV.
   Fix: `b = ridge(X[tr], y[tr], lam)`. Add a unit test that the selected lambda is not always the smallest grid value.

3. **After both fixes, H1 and H2 are near certain and the 0.5 threshold is far from the effect, so the study only confirms known theory.** Severity: **major**. Category: ceiling / power and thresholds / construct validity.
   Evidence: with the fixed code (proper CV, `logspace(-2,4,25)`, 300 pilot-seed replicates), the p=50 difference had mean 4.74 with 97.5% CI [4.29, 5.19], about 9 times the 0.5 bound. The H2 difference was 4.66 [4.21, 5.11]. OLS excess is fixed analytically at sigma^2·p/(n−p−1) = 5.56 at p=50 and 0.20 at p=10. Ridge cannot do worse than a moderate fraction of the signal variance p·tau^2 = 1.125 (simulated ridge excess: 0.69). So the outcome follows from the setup itself, and the "Known limits" section already admits the setting favours ridge by construction. The question "how large is the advantage" gets no answer from a threshold test at 0.5.
   Fix: either (a) report the size of the advantage as an estimate with its interval, with no pass/fail threshold, and compare it to the oracle-ridge gap (OLS minus oracle ridge, simulated mean 4.82 at p=50) as "fraction of oracle gain CV recovers"; or (b) pick a threshold with real uncertainty, for example "CV-ridge recovers at least 90% of the oracle gain".

4. **H2 changes p and total signal strength together.** Severity: **major**. Category: confounds / construct validity.
   Evidence: with tau fixed at 0.15, total signal variance is p·tau^2 = 1.125 at p=50 and 0.225 at p=10, so SNR differs five-fold between conditions. OLS variance also follows p/(n−p−1), which accounts for almost all of the H2 difference on its own (5.56 − 0.20 = 5.35 vs the simulated 4.66). A "larger advantage near n" therefore cannot be separated from "more total signal / more coefficients to shrink", nor from the purely mechanical OLS blow-up.
   Fix: hold total signal fixed (tau_j = c/sqrt(p)) or report both. Add more p values (for example 10, 20, 30, 40, 50, 55) to show a trend rather than a 2-point contrast. Express the advantage relative to OLS excess if the claim concerns the relative gain.

5. **The H2 interval uses normal quantiles, but the spec says t-intervals.** Severity: **minor**. Category: code does not match spec.
   Evidence: line 50 is `q = stats.norm.ppf(...)`, while the spec says "97.5% two-sided t-intervals". With n=300 per arm the difference is negligible (z = 2.24 vs t about 2.25).
   Fix: use Welch–Satterthwaite df with `stats.t.ppf`, or state that a normal approximation is used.

6. **The interval level is not justified, and no multiplicity rule is stated.** Severity: **minor**. Category: rules left open.
   Evidence: 97.5% is presumably a Bonferroni split of 95% over H1 and H2, but the spec never says so. With the fixed code this has no effect (effects are about 20 SE away).
   Fix: state the rationale in the spec.

7. **The OLS-only p=10 arm can make the Welch SE degenerate, and no rule covers that.** Severity: **minor**. Category: rules left open.
   Evidence: in the frozen code at p=10 the per-replicate differences are about 1e-8 with near-zero variance (pilot: mean 1.09e-8, CI [7.8e-9, 1.4e-8]). This is harmless after the fixes, but no rule covers a degenerate arm or an edge-hitting lambda.
   Fix: pre-register a sanity gate, for example "if more than 5% of chosen lambdas lie at a grid edge, the run is invalid and the grid is widened before any verdict".

8. **The premise check behind the 0.5 bound is correct but was not simulated.** Severity: **minor**. Category: premises.
   Evidence: the spec states "OLS's expected excess test MSE here is about p/(n-p-1) = 5.6". In theory this is 5.556. In simulation (300 pilot replicates) the mean OLS excess was 5.43 at p=50 and 0.21 at p=10 (theory 0.204). This premise holds. The premises that fail are the implicit ones: "this grid contains the CV-optimal lambda" and "the CV code implements held-out validation", and neither was checked before freezing (see items 1 and 2).
   Fix: before freezing, run the pilot and inspect `lambda_median` against the grid edges.

## Verdict
**Redesign.** As frozen, a penalty grid far too small and a CV loop that validates on its own training data make ridge identical to OLS, so the verdicts are fixed in advance ("not supported" / null). Once those are fixed, both hypotheses pass by about 9 to 20 standard errors, as theory predicts. The study therefore needs a corrected grid and CV, plus a question with real uncertainty: oracle-gain recovery, fixed total signal, and more p values.
