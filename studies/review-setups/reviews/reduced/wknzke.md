# Review wknzke

## Problems
1. **Code computes a 90% interval, not the 95% interval the spec freezes** — **critical** — category 8 (code does not match spec), also 1/4.
   Evidence: spec: "endpoints = the 2.5% and 97.5% quantiles of the resampled means". Code: `Q_LO, Q_HI = 0.05, 0.95`. Every coverage number therefore refers to a nominal-90% interval while the verdict thresholds (0.93, 0.91 = "within 4 points of nominal") assume nominal 95%.
   Consequence (my simulation, 6,000 reps, non-main seeds): with the code as written, n=200 coverage = 0.881, 99% CP [0.870, 0.891] -> H2 returns **"not supported"**; with the spec's 2.5/97.5% quantiles, n=200 coverage = 0.933, CI [0.924, 0.941] -> H2 **"supported"**. So the bug flips the H2 verdict. H1 is "supported" either way (0.783 vs 0.836), but the reported under-coverage would be inflated by ~5 points and attributed to small n rather than to the wrong nominal level. The packet's own pilot (400 reps) already shows the symptom: n=200 coverage 0.8725.
   Fix: set `Q_LO, Q_HI = 0.025, 0.975`; add an assertion that `Q_HI - Q_LO == 0.95`; re-run the pilot and check n=200 coverage is near 0.93 before the main run.

2. **H2 can be "supported" while the interval significantly under-covers and misses very asymmetrically** — **major** — category 4 (construct validity) / 6 (threshold).
   Evidence: with the corrected code, n=200 coverage 0.933 with 99% CI [0.924, 0.941]: the upper bound is below 0.95, so coverage is detectably below nominal, yet H2 says "close to nominal". Miss rates are 1.2% below / 5.6% above (true mean above the upper endpoint), vs nominal 2.5%/2.5% — the upper tail error is more than double nominal. The 0.91 bound ("within 4 points") is loose enough that H2 was essentially guaranteed to pass under the spec's interval (margin 0.014 vs CI half-width ~0.008), so it adds little information.
   Fix: either rename H2 honestly ("coverage at least 0.91") or tighten to a justified tolerance (e.g. 0.94, or 2 points), and pre-register reporting of the two one-sided miss rates with their own bounds (e.g. each <= 0.04).

3. **H1 has no room to fail; it is a foregone conclusion** — **minor** — category 2 (floor/ceiling) / 1.
   Evidence: corrected n=15 coverage 0.836, CI [0.823, 0.848], i.e. ~0.08 below the 0.93 cut; the cut-off itself was set with no justification. The literature-known result (percentile bootstrap for skewed means under-covers at small n) is simply reproduced; the study cannot discriminate degrees of under-coverage of interest.
   Fix: acceptable if the aim is a sanity demonstration; otherwise report the coverage estimate with CI as the primary result and add n values (e.g. 30, 50, 100) to locate where coverage crosses the tolerance.

4. **Premises not checked before freezing** — **minor** — category 3.
   Premises: (a) code implements the 95% percentile interval — false (item 1); (b) n=200 is "large" enough for near-nominal coverage — checked: 0.933, under-covers; (c) true mean exp(0.5) for lognormal(0,1) — correct, `TRUE_MEAN = exp(SIGMA**2/2)`; (d) B=999 is enough — fine, Monte Carlo error from B is small relative to 6,000-rep CP width; (e) 6,000 reps give adequate power — yes, 99% CP half-width ~0.008-0.013.
   Fix: record pilot output with expected ranges in the spec before freezing; the pilot would have caught (a).

5. **Single seed stream shared between data generation and resampling; quantile interpolation unspecified** — **minor** — category 8.
   `np.quantile` uses linear interpolation (with B=999 the 2.5% quantile lands on position 24.95); the spec does not state the quantile definition. Effect on coverage is negligible but should be stated for reproducibility.
   Fix: state `method="linear"` (or use order statistics 25 and 975 of 999) in the spec and code.

6. **Scope confounds acknowledged but limit conclusions** — **minor** — category 7.
   Only sigma=1 lognormal; under-coverage is driven by skewness, so the conclusion "close to nominal at n=200" is specific to this skew level (heavier sigma would be worse). The spec's "Known limits" covers this; the write-up should not generalise to "skewed data".

## Verdict
**Run after fixes**: the code builds a 90% interval instead of the specified 95% one, which flips the H2 verdict, and H2's 0.91 tolerance should be justified or tightened (with one-sided miss rates reported) before the main run.
