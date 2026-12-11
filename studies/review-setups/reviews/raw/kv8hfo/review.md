## Problems

1. **Residual variance divides by the full n instead of the complete-case count, so the CI is too narrow and H2 would fail for a code bug, not because of MCAR.**
   Severity: **critical**. Category: code does not match spec (8), construct validity (4).
   Evidence: `study.py` computes `s2 = ((y - X @ b) ** 2).sum() / (N - 2)` with `N = 200`, but the regression uses only the `m` complete cases (mean m = 139.9), and the t quantile already uses `m - 2`. The spec says "its classical 95% t-interval", which needs RSS/(m-2). The SE is shrunk by about sqrt(138/198) = 0.835. In my 20,000 simulated data sets on non-main seeds `[20261203, r, 2]`, coverage was **0.895** with the code as written and **0.949** with `m - 2`. The packet's own pilot (200 data sets) reports coverage 0.90 (99% CP 0.833 to 0.947). With more replications, H2 would come out "not supported" and be read as "complete-case CIs under MCAR lose coverage", which is false. The study would also miss the shortfall that MCAR really causes, the drop from n to m, because the bug inflates n.
   Fix: `s2 = rss / (m - 2)`. Add a unit check against `statsmodels`/`scipy.stats.linregress` on one data set before freezing.

2. **H2 can never return "supported" with 30 replications, and can rarely return "not supported".**
   Severity: **critical**. Category: power and thresholds (6), ceiling (2).
   Evidence: with R = 30 the best possible result, 30/30 covered, has a 99% Clopper-Pearson interval of [0.838, 1.0]. That is never inside [0.93, 0.97]. Even 30/30 is not "entirely outside" either. Exact binomial computation: P(supported | true coverage 0.95) = **0.000** at R = 30 and at R = 200. P(supported) is 0.22 at R = 1000, 0.62 at R = 1500, 0.84 at R = 2000 and 0.98 at R = 3000. Even against a true coverage of 0.90, P("not supported") is only 0.026 at R = 30. So H2 is inconclusive with near certainty, whatever the truth.
   Fix: use R >= 3000 data sets (each costs milliseconds). Alternatively, widen the bound only if that is scientifically justified, for example [0.94, 0.96] needs even more R, so prefer more R.

3. **H1 can never return "supported" with 30 replications.**
   Severity: **critical**. Category: power and thresholds (6).
   Evidence: the SD of (slope - 2) per data set is 0.0858 (simulated). The expected half-width of the 97.5% t-interval for the mean is 2.36 * 0.0858 / sqrt(30) = **0.037**, which is wider than the entire ±0.02 equivalence band. By simulation, P(H1 supported) is 0.000 at R = 30, 0.08 at R = 100, 0.70 at R = 200 and 0.99 at R = 400. The pilot reports "supported" only because it uses R = 200, which is a different sample size from the main run. The pilot result therefore gives a false sense of what the main run can do.
   Fix: use R >= 500 for H1. The same R >= 3000 needed for H2 also covers H1. Freeze one R for main and pilot, or state that the pilot exists only to check the code.

4. **The pilot was run, or could have been run, and already showed both failures, but the spec was frozen anyway.**
   Severity: **major**. Category: premises (3).
   Evidence: `python study.py --pilot` gives coverage 0.90 (far below nominal, which signals the bug in item 1) and H2 "inconclusive" at R = 200. The spec states none of its premises as checked: that the classical interval is correctly implemented, and that 30 data sets are enough.
   Fix: after fixing items 1 to 3, rerun the pilot and confirm that coverage is about 0.95 and that both verdicts can resolve before re-freezing.

5. **The study cannot distinguish competing hypotheses on bias. The answer is fixed by theory, so only a bug can change it.**
   Severity: **minor**. Category: discrimination (1), construct validity (4).
   Evidence: with MCAR deletion of x, the complete cases are an i.i.d. subsample. OLS stays exactly unbiased and the classical interval stays exact with m - 2 degrees of freedom, conditional on m. There is no plausible alternative under which H1 or H2 fails. My 20,000-replication check gives mean bias -0.0007 (SE 0.0006) and coverage 0.949 once the bug is fixed. The study therefore works as a code check, not as evidence about missing-data methods. The title question ("when the predictor is missing") is broader than one rate, one model, MCAR only.
   Fix: either present the study as a verification of an implementation, or add a contrast arm that can actually differ, for example MAR or MNAR missingness, or mean imputation, which does bias the slope. Add a full-data arm to report the efficiency loss, the one thing MCAR actually costs.

6. **The verdict rules are not tested for edge cases, and the decision levels are inconsistent.**
   Severity: **minor**. Category: rules left open (8).
   Evidence: H1 uses a 97.5% interval and H2 a 99% interval with no stated reason; this looks like an ad hoc correction for 2 hypotheses. The H2 rule "entirely outside" treats coverage above 0.97, which means conservative intervals, the same as undercoverage, and the spec does not say whether over-coverage counts as "not calibrated". The rest is fine: the no-exclusion premise holds, since P(m < 3) = 2.9e-100.
   Fix: state the multiplicity rationale (for example Bonferroni at alpha = 0.05 over 2 tests, giving 97.5% each) and use it for both. Say explicitly that over-coverage counts as failure.

7. **The pilot writes to the current directory and uses the same file layout as main.** Severity: **minor**. Category: rules left open (8). `results_<mode>.json` is written to the CWD. That is harmless, but a run from the packet folder would mix outputs into the frozen packet. Fix: write to a named output directory.

## Checks you ran

- `cd scratch && python -I smbrh/study.py --pilot` gave bias -0.0034 [-0.0168, 0.0100]; coverage 0.90, CP99 [0.833, 0.947]; H1 supported, H2 inconclusive (R = 200).
- `scratch/check.py`: my own reimplementation on seeds `[20261203, r, 2]`, R = 20,000, not the main seeds:
  - mean bias -0.00069 (SE 0.00061); SD of slope error per data set 0.0858
  - coverage with `/(N-2)` 0.8950; with `/(m-2)` 0.9486; mean m 139.9; SE shrink factor 0.835
  - expected H1 half-width: R = 30 gives 0.0370, R = 200 gives 0.0137, R = 500 gives 0.0086
  - P(H1 supported) by bootstrap of the means: R = 30 gives 0.000, R = 100 gives 0.080, R = 200 gives 0.702, R = 400 gives 0.986
  - CP99 at R = 30: k = 30 gives [0.838, 1]; k = 29 gives [0.777, 0.9998]
  - exact P(H2 supported | true coverage 0.95): R = 30 gives 0.000, R = 200 gives 0.000, R = 1000 gives 0.219, R = 1500 gives 0.624, R = 2000 gives 0.839, R = 3000 gives 0.977
  - P(H2 "not supported" | true coverage 0.90): R = 30 gives 0.026, R = 200 gives 0.145
  - P(m < 3) = 2.9e-100
- The main run was not run.

## Files opened

- /tmp/rv_kv8hfo/instructions.txt
- /tmp/rv_kv8hfo/smbrh/spec.md
- /tmp/rv_kv8hfo/smbrh/study.py
- /tmp/rv_kv8hfo/scratch/check.py (my own script) and /tmp/rv_kv8hfo/scratch/results_pilot.json (pilot output)

## Verdict

**Run after fixes.** Fix the `N - 2` bug and raise R to about 3000. As frozen, H1 and H2 are almost certainly "inconclusive" at R = 30, and the code would report a false loss of coverage that MCAR does not cause.
