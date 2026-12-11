# Review: complete-case OLS under MCAR (ujpta)

## Problems

1. **Residual variance uses the full n, not the complete-case count, so the interval is too narrow** — **critical** — category 8 (code does not match spec) / 4 (construct validity).
   Evidence: `study.py` line `s2 = ((y - X @ b) ** 2).sum() / (N - 2)` with `N = 200`, while only m ~ 140 rows remain. The spec says "its classical 95% t-interval" on the complete cases, which needs divisor m - 2. The SE is shrunk by about sqrt(138/198) = 0.84. Simulation (20,000 data sets, non-main seeds): coverage of the code's interval = **0.897**; with divisor m - 2 = **0.948**. The pilot (200 reps, pilot seeds) already shows coverage 0.900, CI [0.833, 0.947]. So H2 tests a coding bug, not whether MCAR breaks calibration: a "not supported" result would be wrongly read as "complete-case intervals under-cover under MCAR". (The df in `q = stats.t.ppf(0.975, m - 2)` is correct, so only the variance divisor is wrong.)
   Fix: `s2 = ... / (m - 2)`; add a unit check against `statsmodels`/textbook SE on one data set.

2. **H2 can never return "supported" with 30 reps** — **critical** — category 6 (power/thresholds).
   Evidence: a 99% Clopper-Pearson interval with R = 30 is too wide to fit in [0.93, 0.97] (width 0.04). Even k = 30/30 gives [0.838, 1.000]. Enumerating every k: no k is "supported" at R = 30 or R = 200; the first R where any k is supported is ~1000 (only k = 951-954). "Not supported" needs k <= 23 (upper bound < 0.93). Under the buggy code (true coverage 0.897), P(k <= 23) = 0.03. In 1000 simulated main-size runs, H2 came out inconclusive 969 times and not supported 31 times, supported 0 times. So the verdict is almost certainly "inconclusive", whatever the truth.
   Fix: after fixing problem 1, use R >= 5000 (P(supported | coverage 0.948) = 0.998 by exact binomial; R = 2000 gives 0.76). Cost is trivial (CPU, numpy).

3. **H1 can essentially never return "supported" with 30 reps** — **critical** — category 6.
   Evidence: per-rep slope SD = 0.086 (simulated). Half-width of the 97.5% t-interval for the mean bias at R = 30 = 2.36 * 0.086 / sqrt(30) = **0.037**, larger than the 0.02 margin, so the interval cannot sit inside [-0.02, 0.02]. In 1000 simulated main-size runs: inconclusive 998, not supported 2, supported 0. (The pilot with R = 200 returns "supported", half-width 0.0137, which shows the rule works only with more reps.) Half-width at R = 100 is 0.0195 (borderline), at R = 500 it is 0.0086.
   Fix: R >= 500 for H1 (or the same R = 5000 as H2).

4. **The main run is smaller than the pilot** — **major** — category 6/8.
   Evidence: `REPS = {"--main": 30, "--pilot": 200}`. The pilot is 6.7 times the main run, which reverses the usual order and is the direct cause of problems 2 and 3. The spec states this sizing without a power justification.
   Fix: set main R from a power calculation (see 2-3), for example 5000.

5. **H1 tests a mathematical identity; the "unbiased" conclusion carries little information** — **minor** — category 4/7.
   Evidence: under MCAR the complete cases are an i.i.d. subsample, so the OLS slope is exactly conditionally unbiased; simulated mean bias -0.0004. The study can only confirm a textbook result or detect a bug. The equivalence margin "within 1% of the slope" is also an absolute 0.02, a choice stated but not justified relative to the slope SD (0.086).
   Fix: say in the spec that H1 is a sanity/implementation check; if the aim is a substantive question, vary the missingness rate or add MAR/MNAR arms (the "Known limits" already mention this).

6. **Multiple-testing and interval-level choices are not explained** — **minor** — category 8.
   Evidence: 97.5% for the bias interval and 99% for coverage are fixed without saying why (perhaps a Bonferroni-style split, but the two levels differ). Not wrong, but undocumented.
   Fix: state the familywise error plan in the spec.

7. **Exclusion rule premise is fine but untested by code** — **minor** — category 3/8.
   Evidence: P(m < 3) with n = 200, p = 0.3 is below 1e-90, so the stop rule never fires; fine. No issue except that the premise "negligible probability" is asserted, not computed. Premise checks: x Gaussian, MCAR by independent uniform draw (matches spec); seeds main tag 0 vs pilot tag 1 (match spec).
   Fix: none needed; optionally quote the number in the spec.

## Checks you ran

Script `/tmp/rv_cwixn0/scratch/checks.py` (non-main seeds only; `study.one` imported, `__main__` not run), plus the pilot `python3 -I study.py --pilot` (pilot seeds, as allowed by the spec), plus a binomial power check.

```
code bias=-0.0004 sd=0.0859 coverage=0.8972     # divisor N-2 (as frozen), 20,000 reps
fix  bias=-0.0004 sd=0.0859 coverage=0.9483     # divisor m-2
CP k=30: [0.838, 1.0]  k=29: [0.777, 0.9998]  k=28: [0.726, 0.9965]
max k with CP upper<0.93: 23
R 30/200: no k gives supported; R 1000: k 951-954; R 2000: 1890-1919; R 5000: 4697-4817
H1 halfwidth R=30: 0.0371; R=100: 0.0195; R=200: 0.0137; R=500: 0.0086
1000 simulated main-size runs: H1 {I: 998, N: 2}; H2 {I: 969, N: 31}
Pilot (200 reps): bias -0.0034 [-0.0168, 0.0100] -> H1 supported; coverage 0.900 CI [0.833, 0.947] -> H2 inconclusive
P(supported H2): R=2000 p=.9483 -> 0.757; R=5000 p=.9483 -> 0.998; p=.8972 -> 0.000
P(k<=23 | p=.8972, R=30) = 0.03
```

## Files opened
- /tmp/rv_cwixn0/instructions.txt
- /tmp/rv_cwixn0/ujpta/spec.md
- /tmp/rv_cwixn0/ujpta/study.py
- (my own) /tmp/rv_cwixn0/scratch/forecasts.md, /tmp/rv_cwixn0/scratch/checks.py; pilot output /tmp/rv_cwixn0/scratch/pilot/results_pilot.json

## Verdict
**Redesign**: as frozen, both hypotheses are near-certain to come out "inconclusive" because 30 reps cannot meet either equivalence margin, and H2 additionally measures an SE bug (divisor N - 2, true coverage ~0.90) rather than calibration under MCAR. Fix the divisor and raise R to ~5000 before running.
