# Review: complete-case OLS slope under MCAR (spec.md, study.py)

## Problems

1. **The study can only confirm a known theorem; there is no arm that could come out differently.** Severity: **major**. Category: discrimination / construct validity.
   Evidence: under the stated model, MCAR deletion is independent of (x, y). The complete cases are therefore an i.i.d. sample of size m from the same normal linear model. Given x and m, the OLS slope is exactly unbiased and the classical t-interval has exactly 95% coverage for any m >= 3. The 4,000 runs measure Monte Carlo noise around known values (0 and 0.95), so the result is in effect a check of the code. The design has no competing condition (such as missingness that depends on y) to show that the verdict rules *can* return "not supported". My positive control did return it: with missingness depending on y (38% missing), bias was -0.202 [-0.206, -0.198] and coverage 0.495 [0.475, 0.516], so both verdicts are "not supported". The pipeline can discriminate, but the frozen design never shows that it does.
   Fix: report the analytic expectation (bias 0, coverage 0.95 exactly) in the spec. Add a pre-registered positive-control arm with y-dependent missingness that is expected to fail, plus a "full data, no missingness" reference arm. Otherwise, relabel the study as a code check and not as evidence about the method.

2. **The "MCAR" framing is not isolated: the same result holds when missingness depends on x.** Severity: **minor** (major if the write-up implies MCAR is *needed*). Category: construct validity / alternative explanation.
   Evidence: with missingness that depends only on x (logistic in x, 37% missing), bias was -0.0023 [-0.0063, 0.0016] and -0.0005 [-0.0045, 0.0035], and coverage was 0.950 and 0.945. Both are "supported" by the frozen rules. The correct condition for complete-case regression is that missingness is independent of y given x, not MCAR. A "supported" result therefore says nothing about MCAR in particular.
   Fix: in the conclusions, state the condition as "missingness independent of y given x". Alternatively, add the x-dependent arm so that the claim about MCAR is scoped correctly.

3. **The calibration band is wide and symmetric, so over-coverage and moderate under-coverage both count as "calibrated".** Severity: **minor**. Category: power and thresholds.
   Evidence (exact binomial computation over the CP rule, R = 4000): true coverage 0.95 gives P(supported) = 0.997. True 0.94 gives 0.46, true 0.935 gives 0.08, and true 0.93 gives 0.004. "Not supported" needs true coverage <= ~0.92 (P = 0.44 at 0.92, 0.98 at 0.91). An interval covering 0.965 would also be "supported". The rule is achievable and well powered at the null, but it cannot flag a 1–2 point miscalibration.
   Fix: this is acceptable for a textbook check. If finer calibration matters, narrow the band to, for example, [0.94, 0.96]. R = 4000 gives CP half-width ~0.009, which is enough for that band.

4. **The bias bound is loose relative to the achievable precision. H1 is all but guaranteed.** Severity: **minor**. Category: ceiling / power.
   Evidence: the slope SD across data sets is 0.085, so the half-width of the 97.5% interval on the mean bias is 0.0030. P(supported) is 1.000 for a true bias of 0 or 0.01, 0.93 at 0.015, and 0.013 at 0.02. A ±0.02 bound is 0.24 slope-SDs, so nearly any non-pathological estimator passes. This is not wrong, but it is uninformative (see problem 1).
   Fix: either justify ±0.02 as a substantive margin or tie it to the precision, for example ±0.01.

5. **The interval levels are inconsistent and the multiplicity rationale is not stated.** Severity: **minor**. Category: rules left open / multiple comparisons.
   Evidence: H1 uses a 97.5% t-interval (Bonferroni for two hypotheses at 5%). H2 uses a 99% Clopper-Pearson interval. The spec gives no reason for the difference. It is conservative, so no verdict becomes wrong.
   Fix: use one familywise level (for example 97.5% for both) or state why they differ.

6. **The question omits the main cost of complete-case analysis (efficiency).** Severity: **minor**. Category: construct validity.
   Evidence: the slope SD is 0.085 under 30% MCAR, against about 1/sqrt(200) ≈ 0.071 with full data. That is about 20% wider, which is the practical consequence of dropping cases. The design does not measure it.
   Fix: optionally report the mean CI width or the slope SD against a full-data arm. This is not required for H1 and H2.

7. **Code robustness nits.** Severity: **minor**. Category: code vs spec.
   Evidence: `sys.argv[1]` with no argument raises IndexError. An unknown flag is mapped to `tag = 1` (the pilot seed) before failing with a KeyError on `REPS`. The output goes to the current working directory. Otherwise the code matches the spec. Seeds `[20261203, r, 0/1]`, the 97.5% t-interval (`t.ppf(0.9875)`), the 99% CP interval, the inclusive "entirely inside" checks, the strict "entirely outside" checks, and the m < 3 stop are all correct. The probability of m < 3 is ~0 (m ~ Bin(200, 0.7)).
   Fix: validate `mode in REPS` before choosing the seed tag.

8. **There is a single, benign setting, so nothing stresses the exactness of the t-interval.** Severity: **minor** (acknowledged under "Known limits"). Category: confounds / generalization.
   Evidence: Gaussian, homoscedastic errors and m ≈ 140 are exactly the conditions under which the t-interval is exact. Small m, heavy tails and heteroscedasticity are where complete-case CIs could miscover, and they are excluded.
   Fix: state in the conclusions that the result applies only to this exact-theory setting.

## Checks you ran

- `python /tmp/rv_qvl1ji/uqtso/study.py --pilot` (run from scratch, 200 pilot data sets): bias -0.0034 [-0.0168, 0.0100], so H1 is supported. Coverage was 0.965 with CP99 [0.916, 0.990], so H2 is inconclusive, as expected at 200 reps.
- `scratch/sim.py`: my own 4,000-rep simulations on non-main seeds `[20261203, r, 7/8]`:
  ```
  mcar 7 miss0.300 sd_slope 0.0852 bias -0.0007 [-0.0037,0.0024] cov 0.9483 CP99 [0.9386,0.9569]
  mcar 8 miss0.300 sd_slope 0.0856 bias -0.0004 [-0.0034,0.0026] cov 0.9510 CP99 [0.9415,0.9594]
  x    7 miss0.374 sd_slope 0.1103 bias -0.0023 [-0.0063,0.0016] cov 0.9495 CP99 [0.9399,0.9580]
  x    8 miss0.374 sd_slope 0.1123 bias -0.0005 [-0.0045,0.0035] cov 0.9447 CP99 [0.9348,0.9536]
  y    7 miss0.382 sd_slope 0.1048 bias -0.2019 [-0.2056,-0.1982] cov 0.4953 CP99 [0.4748,0.5157]
  y    8 miss0.381 sd_slope 0.1043 bias -0.2034 [-0.2071,-0.1997] cov 0.4905 CP99 [0.4700,0.5110]
  ```
- `scratch/power.py`: exact binomial power of the H2 rule, and normal-approximation power of the H1 rule:
  ```
  true cov 0.95  P(sup)=0.9967 P(notsup)=0.0000
  true cov 0.94  P(sup)=0.4641
  true cov 0.935 P(sup)=0.0826
  true cov 0.93  P(sup)=0.0043 P(notsup)=0.0049
  true cov 0.92  P(notsup)=0.4389 ; 0.91 P(notsup)=0.9821
  H1 half-width 0.0030; true bias 0/0.01/0.015/0.02/0.025 -> P(sup)=1.000/1.000/0.928/0.013/0.000
  ```

## Files opened

- /tmp/rv_qvl1ji/instructions.txt
- /tmp/rv_qvl1ji/uqtso/spec.md
- /tmp/rv_qvl1ji/uqtso/study.py
- (written by me: /tmp/rv_qvl1ji/scratch/sim.py, power.py, results_pilot.json, review.md)

## Verdict

**Run as is.** The code matches the spec and both verdict rules are well powered (P(supported) ≈ 1 at the true values), but the outcome follows from exact theory. Without a positive-control arm (y-dependent missingness), it verifies the code rather than providing evidence. Adding that arm is recommended but does not block the run.
