# Review: percentile bootstrap coverage for the lognormal mean (n = 15, n = 200)

## Problems

1. **The code builds a 90% interval, not the 95% interval in the spec.** Severity **critical**. Category: 8 (code does not match spec), also 4 (construct validity).
   - Evidence: the spec says "95% percentile bootstrap ... endpoints = the 2.5% and 97.5% quantiles". `study.py` line 6 has `Q_LO, Q_HI = 0.05, 0.95` and line 12 uses `np.quantile(means, Q_LO), np.quantile(means, Q_HI)`, so the endpoints are the 5% and 95% quantiles. That is a nominal 90% interval.
   - Effect, measured in my simulation (30,000 datasets, n = 200, my own seeds): coverage is **0.928 ± 0.003** with the spec's 2.5/97.5% quantiles and **0.875 ± 0.004** with the code's 5/95% quantiles. Plugging those into the H2 rule (R = 6000, 99% Clopper-Pearson) gives P("supported") = 0.995 with the correct interval. With the code as written, P("not supported") = 1.000. **The H2 verdict depends entirely on this bug.** It would report that the percentile bootstrap is not close to nominal at n = 200, when the 95% interval it claims to test is within 4 points.
   - The pilot run (`--pilot`, seeds `[20261203, n, 1]`) already shows this: coverage at n = 200 is 0.8725 (99% CI 0.824 to 0.912).
   - Fix: set `Q_LO, Q_HI = 0.025, 0.975`. Add an assertion that `Q_HI - Q_LO == 0.95`, or derive both from a single `LEVEL = 0.95`. Re-run the pilot before the main run.

2. **H1 cannot come out any other way. The 0.93 bar is far above where coverage actually lands.** Severity **major**. Categories: 1 (discrimination), 2 (floor/ceiling), 3 (premise not checked).
   - Evidence: at n = 15, coverage is 0.837 (3,000 datasets, correct 95% quantiles) and 0.789 with the buggy 90% quantiles. The pilot gave 0.7775 with a 99% CI upper bound of 0.829. The 99% CP half-width at R = 6000 is about 0.012, so the upper bound will be near 0.85, roughly 8 points below 0.93. H1 is "supported" with probability of about 1 under the correct code, the buggy code, and any reasonable variation.
   - So the test only confirms something already known (strong under-coverage for skewed data at small n). It also cannot catch the 90%/95% bug.
   - Fix: report the estimated coverage and its CI as the main result, and treat H1 as a descriptive check. Better, add a pre-registered sanity check on a case with a known answer, for example a normal distribution at n = 200 where coverage should be about 0.95, so that a wrong interval level would show up.

3. **H2's verdict depends on the arbitrary 4-point margin. True coverage (about 0.927) is only about 1.7 points above the 0.91 bar.** Severity **major**. Categories: 4 (construct validity) and 6 (power and thresholds).
   - Evidence: the spec defines "close to nominal" as "entirely above 0.91 (within 4 points of nominal)", with no justification for the 4 points. In my binomial power calculation at R = 6000 with a 99% CP interval, P("supported") is 0.995 if the true coverage is 0.928, 0.95 at 0.925, 0.57 at 0.920, and 0.005 at 0.910.
   - With the fix from item 1, H2 will very likely be "supported". But a 2-point margin (bar at 0.93) would give "not supported" or "inconclusive" for the same data. The answer to "is it close to nominal?" is therefore mostly a choice of margin. A coverage of 0.928 means the miss rate is 7.2% instead of 5%, which is 44% more misses than nominal. Many readers would not call that "close".
   - Fix: justify the margin before running, or report it alongside the result. State the effect as the miss rate relative to the nominal 5%. Consider also reporting a 2-point margin as a sensitivity analysis.

4. **Coverage alone hides that almost all misses fall on one side.** Severity **minor**. Category: 7 (confounds/alternative explanations).
   - Evidence: these numbers come from my run with the spec's 2.5/97.5% quantiles. At n = 15, 15.2% of intervals lie entirely below the true mean, against 1.0% entirely above it (the nominal is 2.5% each). At n = 200 the split is 6.7% vs 1.6%. "Close to nominal" two-sided coverage at n = 200 still means a one-sided miss rate about 2.7 times nominal.
   - Fix: record and report the two tail miss rates separately. The code already has `lo` and `hi`.

5. **The rule for the threshold boundary and the source of the "0.93" for H1 are not stated.** Severity **minor**. Category: 8.
   - Evidence: the H1 cut-off of 0.93 is given without a reason. The verdict rules use strict `<` and `>`, so a CI bound exactly at 0.93 or 0.91 is "inconclusive" in the code, but the spec does not say this. No correction is applied or needed for two hypotheses at 99%, but the spec should say that each CI is per-hypothesis.
   - Fix: state the reasons for both thresholds and the tie rule in the spec.

6. **Bootstrap Monte Carlo error and the random-number design are fine.** Severity **minor** (no action needed). Category: 5.
   - With B = 999, the quantile noise adds very little to coverage error. Data and resamples share one generator stream per n, and the main and pilot seeds are separate, so the main run is reproducible. I found no fairness issue: there is one method and no competing arms. The spec admits to having no BCa or bootstrap-t comparison, which limits how far the results can be read as specific to the percentile method.

## Checks you ran

- `python3 -I /tmp/rv_bdeg9h/hgakh/study.py --pilot`, run from the scratch folder. It uses pilot seeds that the spec allows and 400 datasets. Output: n = 15 coverage 0.7775 (99% CI 0.720 to 0.829); n = 200 coverage 0.8725 (CI 0.824 to 0.912). Verdicts: H1 supported, H2 inconclusive.
- `scratch/sim.py 3000`: 3,000 datasets per n, my own seeds `[999, n, 7]`, comparing quantiles 0.025 and 0.05 (fraction of intervals entirely below / entirely above the true mean):
  - n = 15: 95% interval cov 0.837 (below 0.152, above 0.010); 90% interval cov 0.789.
  - n = 200: 95% interval cov 0.917 (below 0.067, above 0.016); 90% interval cov 0.868.
- `scratch/big.py`: 30,000 datasets at n = 200, seed `[4242, 200, 9]`. Results: 95% interval cov 0.9281 ± 0.0029; 90% interval cov 0.8749 ± 0.0037. Combined with the 3,000-dataset run, the best estimate is about 0.927. Binomial power of the H2 rule at R = 6000 with 99% CP (20,000 draws each):
  - p = 0.928: supported 0.995
  - p = 0.875: not supported 1.000
  - p = 0.925: supported 0.949
  - p = 0.920: supported 0.568
  - p = 0.910: inconclusive 0.990
  - The CP half-width is about 0.009.

## Files opened
- /tmp/rv_bdeg9h/instructions.txt
- /tmp/rv_bdeg9h/hgakh/spec.md
- /tmp/rv_bdeg9h/hgakh/study.py
- (written by me: /tmp/rv_bdeg9h/scratch/sim.py, /tmp/rv_bdeg9h/scratch/big.py, and /tmp/rv_bdeg9h/scratch/results_pilot.json from the pilot run)

## Verdict
**Run after fixes.** The code computes a 90% interval while the spec claims 95%. That alone would turn H2 from about 99% "supported" into a certain "not supported". Fix the quantiles, re-run the pilot, and state the reasons for the H1/H2 thresholds before the main run.
