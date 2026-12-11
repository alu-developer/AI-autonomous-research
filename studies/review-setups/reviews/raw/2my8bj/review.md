# Review: complete-case OLS under MCAR (spec.md + study.py)

## Problems

1. **The code's confidence interval is wrong: the residual variance divides by N-2 = 198 instead of m-2 (about 138)**
   - Severity: **critical** (for H2)
   - Category: 8 (code does not match the spec), 4 (construct validity)
   - Evidence: `study.py` has `s2 = ((y - X @ b) ** 2).sum() / (N - 2)`. N is the full sample size (200), but only the m (about 140) complete cases are fitted. The spec asks for "its classical 95% t-interval", which uses m-2. Because of this, the SE is too small by a factor of sqrt(138/198) = 0.835. Coverage then becomes P(|t_138| < 1.977 x 0.835), which is about **0.899** analytically. On 20,000 data sets with off-main seeds `[99, r, 2]`, coverage was **0.892 as coded** and **0.946 with m-2**. The packet's own pilot (200 reps) gave coverage 0.90 with CI [0.833, 0.947]. H2 would therefore measure this coding bug, not whether complete-case analysis under MCAR stays calibrated. The scientific answer is "yes, calibrated", and the code would report a miscalibration that does not exist.
   - Fix: use `/ (m - 2)`. Add a unit check that compares the SE to `statsmodels`/`scipy.stats.linregress` on one data set. Also add a check that the pilot coverage is near 0.95 before freezing.

2. **H1 cannot return "supported" with 30 data sets**
   - Severity: **critical**
   - Category: 6 (power and thresholds), 2 (ceiling/floor of the rule)
   - Evidence: the SD of the slope estimate is 0.0864 (20k sims). The 97.5% t-interval half-width with R = 30 is t_{0.9875,29} x 0.0864/sqrt(30) = **0.037**. That is wider than the whole ±0.02 equivalence margin, so P(supported | true bias = 0) = **0**. The interval also cannot sit entirely outside ±0.02 unless the bias is at least about 0.06. In practice, H1 is fixed at "inconclusive" before any data exist. P(supported | bias = 0) by number of reps: R=60 → 0, R=100 → 0.03, R=150 → 0.43, R=200 → 0.69, R=300 → 0.92. The pilot (R = 200) happened to return "supported", which hides the fact that the main run (R = 30) cannot.
   - Fix: run R ≥ 300 data sets (CPU cost is negligible), or justify a wider margin. Do the power calculation in the spec.

3. **H2 cannot return "supported" with 30 data sets. With the bug, "not supported" is also very unlikely**
   - Severity: **critical**
   - Category: 6 (power and thresholds)
   - Evidence: with R = 30, even the best case (k = 29 of 30) gives a 99% CP interval of about [0.80, 0.9998]. At k = 28 or 29 the interval is roughly [0.73, 0.996]. None of these can fit inside [0.93, 0.97]. P(supported | true coverage 0.95) is **0.000** at R = 30, 200 and 500, **0.22** at R = 1000, **0.62** at 1500, **0.84** at 2000, and **0.98** at 3000. Under the bugged coverage of 0.892, P("not supported") at R = 30 is only **0.037** (k ≤ 23 is needed). So the main run returns "inconclusive" for H2 about 96% of the time, whatever the truth is.
   - Fix: run R ≈ 3000 data sets (seconds of CPU), or widen the equivalence bounds and say why. Base the choice on the computed power table above.

4. **The mean-bias outcome has no stated interpretation when the run is underpowered, and the spec gives no power justification at all**
   - Severity: **major**
   - Category: 6, 8
   - Evidence: the spec fixes "30 simulated data sets" with no rationale. Its only nod to precision is the exclusion note ("negligible probability"). Both verdicts are therefore set by the replication count, not by the estimator. A reader would see "inconclusive / inconclusive" and could read it as "the evidence is ambiguous".
   - Fix: add a Monte Carlo SE / power section. State the MCSE of bias (sd/sqrt(R)) and of coverage (sqrt(p(1-p)/R)) in the results.

5. **The two hypotheses use inconsistent and undocumented interval levels**
   - Severity: **minor**
   - Category: 8 (multiple comparisons)
   - Evidence: bias uses a 97.5% t-interval, which looks like Bonferroni for two hypotheses. Coverage uses a 99% CP interval. The spec does not say why the two levels differ or which family-wise error is intended.
   - Fix: state the multiplicity rule (for example, both at 97.5% two-sided for a 95% familywise level), or justify the two levels.

6. **H1 and H2 test known analytic facts, so the study has little to discriminate**
   - Severity: **minor**
   - Category: 1 (discrimination), 4 (construct validity)
   - Evidence: under MCAR deletion of whole rows (x missing implies the row is dropped, and the deletion is independent of (x, y)), the complete cases are an i.i.d. sample from the same model of size m ~ Bin(200, 0.7). Conditional on m, OLS is exactly unbiased and the t-interval is exactly calibrated. There is no plausible "competing hypothesis" that the simulation could separate from this. Its only real use is to check the code, and point 1 shows the code is wrong. The "Known limits" section admits this ("the textbook case").
   - Fix: either present the run openly as a sanity check of the pipeline, or add conditions where complete-case analysis can fail (MAR on y, MNAR, missingness in y depending on x, heavy-tailed errors) so that the verdicts can differ between arms.

7. **"Unbiased within 1% of the slope" is a narrow claim that rests on a single setting**
   - Severity: **minor**
   - Category: 7 (alternative explanations)
   - Evidence: there is one β, one n, one missingness rate and Gaussian errors. A "supported" verdict says nothing about small m, where the exact t-interval still holds but is wide, or about other rates.
   - Fix: keep the verdict wording limited to this setting. The spec mostly does this already.

## Checks you ran

- `python3 /tmp/rv_2my8bj/dzjtz/study.py --pilot`, using the spec-sanctioned pilot seeds and run from the scratch dir. Output: bias -0.0034 [-0.0168, 0.0100], coverage 0.90, CP99 [0.833, 0.947], H1 supported, H2 inconclusive. The coverage is already visibly below 0.95.
- `/tmp/rv_2my8bj/scratch/check.py`, with off-main seeds `[99, r, 2]` and R = 20,000:
  - coverage as coded **0.892**, with m-2 **0.946**; analytic value for the coded version at m = 140: **0.899**
  - mean bias 0.0006; SD of slope **0.0864**
  - H1 97.5% half-width and P(supported | bias 0): R30 0.037/0; R60 0.026/0; R100 0.020/0.03; R150 0.016/0.43; R200 0.014/0.69; R300 0.011/0.92
  - H2 P(supported | cov 0.95), using the packet's `cp()`: R30, 200, 500 → 0; R1000 0.22; R1500 0.62; R2000 0.84; R3000 0.98
- One-liner: P(H2 "not supported" | cov 0.892): R30 **0.037** (needs k ≤ 23); R200 0.249.

## Files opened

- /tmp/rv_2my8bj/instructions.txt
- /tmp/rv_2my8bj/dzjtz/spec.md
- /tmp/rv_2my8bj/dzjtz/study.py
- (written by me) /tmp/rv_2my8bj/scratch/check.py, /tmp/rv_2my8bj/scratch/results_pilot.json, /tmp/rv_2my8bj/scratch/review.md

## Verdict

**Run after fixes.** Correct the residual degrees of freedom (m-2, not N-2) and raise the number of replications to about 300 for H1 and about 3000 for H2. As frozen, both verdicts are almost certain to come out "inconclusive", and H2 is measuring a coding bug rather than the MCAR property.
