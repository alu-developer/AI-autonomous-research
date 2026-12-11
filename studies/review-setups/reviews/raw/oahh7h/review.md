# Review: complete-case OLS under MCAR (spec.md + study.py)

## Problems

1. **The answer is known in advance by a theorem, so the run cannot come out any other way.** Severity **critical**. Category: discrimination / construct validity.
   Evidence: under MCAR as coded (`keep = rng.uniform(size=N) >= MISS`, which is independent of x and e), the complete cases are an i.i.d. N=m sample from the same model. Conditional on m and on x, OLS is exactly unbiased and the classical t-interval has exactly 95% coverage, because the errors are Gaussian and homoskedastic (Gauss-Markov plus normal-theory exactness). The simulation can only show Monte Carlo noise around bias 0 and coverage 0.95. My independent run of the same design (other seeds, 4,000 reps) gave bias -0.0023, 97.5% CI [-0.0053, +0.0008], and coverage 0.9477, 99% CP [0.9380, 0.9564]. That gives H1 "supported" and H2 "supported", which matches the theory. No plausible result separates the "yes" and "no" hypotheses. The run checks the RNG and the code, not a scientific claim. The spec admits this ("MCAR only (the textbook case)"), but it still frames the run as answering an open question.
   Fix: either (a) relabel the study as a code or implementation check with a pre-stated expected result, or (b) ask a question whose answer is not fixed by theory. Options for (b): non-Gaussian or heteroskedastic errors at small m; missingness that depends on x vs. on y (see #2); or the efficiency and interval-width cost of dropping 30%.

2. **No positive control. The design never shows it could detect bias or undercoverage.** Severity **major**. Category: discrimination / confounds.
   Evidence: there is only one arm (MCAR). If the code had a bug that made the CC estimator look fine under every mechanism, the study could not tell. I checked that the metrics do respond when bias exists (4,000 reps each): missingness depending on y (probit, about 34% missing) gives bias -0.139 and coverage 0.696. Deleting the top 30% of y gives bias -0.343 and coverage 0.099. The metrics are sensitive, but the frozen design does not contain this check.
   Fix: add pre-registered control arms with a predicted direction. One should be outcome-dependent missingness (expected: H1 and H2 not supported). Another should be x-dependent missingness (see #3).

3. **The question's framing implies MCAR is needed. It is not, and the design cannot show this.** Severity **major**. Category: construct validity / alternative explanations.
   Evidence: "When 30% of the predictor values are missing completely at random ... is the complete-case slope unbiased". It is well known that complete-case regression stays unbiased when missingness depends only on the covariates, even when that is MNAR for x itself. My run with P(missing) = Phi(x - 0.52), about 36% missing, gave bias -0.0039, CI [-0.0077, -0.0002], and coverage 0.9467, CP [0.9369, 0.9555]: both "supported". A reader who sees "unbiased under MCAR" may infer "biased otherwise". The study is silent on the mechanism that actually matters, which is whether missingness depends on the outcome.
   Fix: state that MCAR is sufficient but not necessary. If the interest is "when does CC work?", vary the mechanism (MCAR / depends on x / depends on y) rather than testing only the textbook case.

4. **The equivalence margins are loose compared with the Monte Carlo precision. "Supported" is almost certain and says little.** Severity **minor**. Category: power and thresholds / ceiling.
   Evidence: sd(slope) is about 0.087, so the half-width of the 97.5% bias interval with R=4000 is about 2.24 * 0.087 / sqrt(4000) = 0.003. The margin is +/-0.02, about 7x the half-width. For coverage, the 99% CP half-width at 0.95 is about 0.009, inside [0.93, 0.97]. Simulated operating characteristics of the H2 rule (20,000 binomial draws, R=4000): P(supported) = 0.997 at true coverage 0.95, 0.467 at 0.94, 0.085 at 0.935, 0.003 at 0.93. P(not supported) = 0.434 at 0.92 and 0.091 at 0.925. So a method with true coverage of 0.925, which is clearly miscalibrated for a nominal 95% interval, is "not supported" only 9% of the time and usually "inconclusive". The power to declare "supported" is fine. The rule's ability to reject a modestly undercovering interval is weak. A coverage of 0.93-0.97 is also a wide band to call "calibrated" (the spec does not justify +/-2 points).
   Fix: justify the margins on substantive grounds (for example coverage within +/-1 point, which needs about R >= 10,000 for the 99% CP half-width ~0.0056 to fit), or report the estimates against theory rather than as verdicts.

5. **The pilot cannot exercise the H2 rule.** Severity **minor**. Category: power / rules.
   Evidence: pilot (`python study.py --pilot`, 200 reps) output: coverage 0.965, CP [0.916, 0.990], H2 "inconclusive". With R=200 the CP width (~0.07) is wider than the whole equivalence band (0.04), so the pilot can never return "supported" for H2. That is acceptable for a pilot, but it means the pilot did not check the verdict logic on that branch.
   Fix: none required. Optionally unit-test the verdict functions on constructed inputs.

6. **Outcomes left out: efficiency and interval width.** Severity **minor**. Category: construct validity.
   Evidence: under MCAR the real cost of complete-case analysis is precision (effective n of about 140 instead of 200, so SE is about 1.2x larger). The study does not measure this, so it misses the one non-trivial MCAR consequence.
   Fix: add the empirical SD of the slope and the mean CI width. Compare them with full-data OLS on the same data sets, for example as descriptive outputs.

7. **Code and spec match. Small notes.** Severity **minor**. Category: rules / code.
   Evidence: 97.5% bias interval uses `t.ppf(0.9875, R-1)` (matches); CP at 99% (matches); seeds `[20261203, r, tag]` with tag 0/1 (matches; main and pilot streams are distinct); n=200, p=0.3, 4,000 reps (matches). There are two hypotheses with no multiplicity statement. This is harmless here because the verdicts are not combined. The `m < 3` stop is fine (P is about 0).
   Fix: none needed.

## Checks you ran

- `python /tmp/rv_oahh7h/znryq/study.py --pilot` (pilot seeds only). Output: bias -0.0034 [-0.0168, 0.0100], coverage 0.965, CP99 [0.916, 0.990]; H1 supported, H2 inconclusive.
- `/tmp/rv_oahh7h/scratch/sim.py`: an independent re-implementation with seeds `[999, r]` (not the main seeds), 4,000 reps per mechanism:
  ```
  mcar    miss=0.300 bias=-0.0023 CI=[-0.0053,+0.0008] sd(slope)=0.0867 cov=0.9477 CP99=[0.9380,0.9564]
  x       miss=0.357 bias=-0.0039 CI=[-0.0077,-0.0002] sd(slope)=0.1066 cov=0.9467 CP99=[0.9369,0.9555]
  y       miss=0.336 bias=-0.1388 CI=[-0.1422,-0.1354] sd(slope)=0.0970 cov=0.6963 CP99=[0.6772,0.7149]
  ylarge  miss=0.300 bias=-0.3425 CI=[-0.3464,-0.3386] sd(slope)=0.1100 cov=0.0988 CP99=[0.0870,0.1115]
  ```
- Operating characteristics of the H2 rule at R=4000 (20,000 binomial draws per true coverage):
  ```
  true cov 0.92:  P(supported)=0.000 P(not)=0.434
  true cov 0.925: P(supported)=0.000 P(not)=0.091
  true cov 0.93:  P(supported)=0.003 P(not)=0.005
  true cov 0.935: P(supported)=0.085 P(not)=0.000
  true cov 0.94:  P(supported)=0.467 P(not)=0.000
  true cov 0.95:  P(supported)=0.997 P(not)=0.000
  ```
- Analytic: bias interval half-width is about 2.24 * 0.087 / sqrt(4000) = 0.0031. The coverage CP99 half-width at 0.95 is about 2.576 * sqrt(0.95 * 0.05 / 4000) = 0.0089.

## Files opened

- /tmp/rv_oahh7h/instructions.txt
- /tmp/rv_oahh7h/znryq/spec.md
- /tmp/rv_oahh7h/znryq/study.py
- /tmp/rv_oahh7h/scratch/sim.py (my own script)

## Verdict

**Redesign.** As frozen, the study can only confirm a textbook theorem (exact unbiasedness and exact t-coverage under MCAR with Gaussian errors), and my off-seed replication already gives both verdicts "supported". It has no arm that could show anything else, so it works as a code check, not as an answer to an open question. Add outcome-dependent and covariate-dependent missingness arms, or relabel it as a verification run with stated expected values.
