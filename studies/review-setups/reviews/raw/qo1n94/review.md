## Problems

1. **Both hypotheses test a textbook theorem with no competing arm, so the study cannot discriminate anything.** Severity: **major** (construct validity / discrimination). Evidence: the spec has one setting, MCAR only, Gaussian errors, with no MAR/MNAR contrast, no comparison estimator (full data, mean imputation) and no negative control. Under MCAR with an independent mask and a correctly specified linear model, unbiasedness and exact t-coverage are guaranteed (conditional on m, the t-interval is exact). A "supported" verdict therefore confirms the simulator and OLS code, not any substantive claim about missing data. The "Known limits" section admits this. Fix: reframe it as a code and simulator sanity check, or add a contrast arm where bias is expected (e.g. MAR depending on y, or mean imputation, which attenuates the slope). Include a positive control showing the test can return "not supported".

2. **The equivalence bounds are loose relative to the actual precision, which makes H1 nearly guaranteed.** Severity: minor (power and thresholds). Evidence: pilot SD of the slope error is 0.0836. The planned main 97.5% half-width is about 0.0030, against a bound of ±0.02, so the bound is about 7 half-widths wide. Only a bias larger than about 0.017 could fail H1. "1% of the slope" is not a meaningful bias level for a design where the truth is exactly zero. This is not a problem for power (H1 will almost surely be "supported"), but a pass is uninformative. Fix: justify the bound, or tighten it to about ±0.007 (still feasible) if the aim is real evidence of no bias.

3. **H2 can realistically return "supported", but the bounds are also loose and the CI levels are mixed.** Severity: minor (power and thresholds). Evidence: at true coverage 0.95 and R=4000, the 99% Clopper-Pearson interval is about [0.940, 0.958]. I simulated P(H2 supported) = 0.996 at true coverage 0.95 (2000 simulated studies). The 97.5% interval is used for H1 and the 99% for H2, with no stated reason. The 4 percentage-point bound would not detect modest miscalibration such as 0.935. Fix: state the rationale for the levels, and note that H2 would miss real miscalibration of 1.5 pp or less.

4. **Premises not stated in the spec, all checked now.** Severity: minor (premises). Evidence: (a) "fewer than 3 complete cases has negligible probability". For n=200 and p=0.7, a simulation of 100,000 draws gave a minimum m of 110 and no draws below 3 (exact probability is effectively 0). (b) The pilot gives bias -0.0034, coverage 0.965 with CI [0.916, 0.990] at R=200, consistent with the theory. The pilot is too small to be informative about H2 (it is inconclusive), which is expected. (c) The Gaussian-error and linear-model premises are true by construction here. No floor or ceiling issue: coverage is about 0.95, far from 0 or 1, and bias is a continuous quantity.

5. **Verdict code has a non-exhaustive "not supported" rule.** Severity: minor (rules left open). Evidence: "not supported" requires the whole interval to lie outside the bounds on one side (`b[2] < -0.02 or b[1] > 0.02`). An interval that straddles a bound but lies mostly outside returns "inconclusive". Spec and code match here. A bias interval lying wholly below -0.02 and another wholly above are both handled, but an interval spanning both bounds (huge variance) is "inconclusive", which is correct. Fix: none needed beyond documenting it. Also note that `cp` handles k=0 and k=n edge cases.

6. **The Monte Carlo bias estimate is conditional on a single seeded stream, with no check of seed independence.** Severity: minor (rules left open). Evidence: `default_rng([20261203, rep, tag])` with a SeedSequence gives independent streams, so this is fine. Pilot and main differ only in tag, so there is no overlap. No action needed, listed for completeness.

7. **Coverage is defined unconditionally on random m.** Severity: minor (confounds). Evidence: coverage is averaged over random sample sizes (m about 140, range about 110 to 170). The t-interval uses df = m-2 and is exact conditional on m, so it is exact unconditionally too. There is no confound here, but the finding says nothing about MCAR in general, only about independent Bernoulli(0.3) deletion in a correctly specified Gaussian model. Fix: scope the claim accordingly.

## Checks you ran
```
cd /tmp/rv_qo1n94/scratch; cp ../ametc/study.py s.py; python3 r.py   (r.py imports s.one and s.cp)
pilot (200 sets, tag 1): bias mean -0.00341, SD 0.0836, coverage 0.965, CP99 [0.916, 0.990]
main 97.5% t half-width for bias at R=4000 (using pilot SD): 0.00296
CP99 at k=3800/4000: [0.9404, 0.9585]; k=190/4000: [0.0393, 0.0568] (the second is for coverage 0.95 of failure, ignore)
P(H2 supported | true coverage 0.95, R=4000), 2000 simulated studies: 0.996
Binomial(200, 0.7), 100000 draws: min m = 110, fraction below 3 = 0
```
I did not run the main experiment. The pilot call used the pilot seeds only.

## Files opened
- /tmp/rv_qo1n94/instructions.txt
- /tmp/rv_qo1n94/ametc/spec.md
- /tmp/rv_qo1n94/ametc/study.py

## Verdict
Run after fixes: the code matches the spec and both verdicts will almost surely read "supported", but because the design has no contrast arm or positive control that result only validates the simulator, so reframe the claim or add one.
