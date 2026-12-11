## Problems

1. **Variance uses N-2 instead of m-2 (code contradicts the stated "classical t-interval")** — severity **critical** — category: code/spec mismatch, premises.
   Evidence: `s2 = ((y - X @ b) ** 2).sum() / (N - 2)` while the fit uses only `m` (about 140) complete cases, and the t quantile uses `m - 2`. The residual variance is therefore too small by about (m-2)/(N-2), roughly 0.70, so the SE is about 16% too small. I ran the code's `one()` on 20,000 of my own seeds. Coverage was **0.9005**. A corrected m-2 version gave 0.9499. The "known" textbook answer (H2 calibrated) is turned into a false result by a bug. H2 would then test the bug, not MCAR. Bias is unaffected (0.00004).
   Fix: divide by `m - 2`, or use a library OLS, and unit-test it against `scipy.stats.linregress` on a pilot seed before freezing.

2. **H1 cannot return "supported" at 30 reps** — severity **critical** — category: power and thresholds.
   Evidence: the per-dataset SD of the slope error is about 0.085 (0.0848 coded, 0.0858 fixed). With R=30 the SE is 0.0155. The 97.5% t half-width is 2.36 × 0.0155 ≈ 0.037, but the equivalence bound is ±0.02. The interval cannot fit inside the bound even when the true bias is exactly 0. Simulating the full verdict rule 1,000 times with a correct estimator gave H1: inconclusive 1000/1000, supported 0. About 94 reps are needed for the half-width to reach 0.02, and more than that for any real chance of "supported". The spec's claim that 0.02 is "within 1% of the slope" is fine, but the sample size was not matched to it.
   Fix: use at least about 400 reps (a half-width of about 0.008 leaves room). Or widen the bound to about ±0.05 and justify it. Compute the reps needed from the pilot SD before freezing.

3. **H2 cannot return "supported" at 30 reps** — severity **critical** — category: power and thresholds.
   Evidence: with k/30 coverage, the 99% Clopper-Pearson interval for the best case k=30 is [0.838, 1], and for k=29 it is [0.777, ...]. A lower bound of 0.93 or more and an upper bound of 0.97 or less is unreachable. Simulation with a correct estimator: inconclusive 998/1000, not supported 2/1000, supported 0. This is an arithmetic impossibility, not a matter of luck. At p=0.95 the 99% interval half-width is about 2.576*sqrt(0.0475/R); this is 0.02 only at R of about 790, so reaching 'supported' with any reliability needs R of about 2,000 to 5,000 data sets. Fix: R of about 3,000 to 5,000 (cheap, each rep takes microseconds). Either way, the budget is 0 EUR and the cost is trivial.

4. **With the bug, the likely outcome is a spurious "not supported" for H2 and a wrong scientific conclusion** — severity **major** — category: construct validity.
   Evidence: true coded coverage is 0.90, so at larger R, H2 would be "not supported" because of a software bug. At 30 reps it returned "not supported" in 19/1000 simulated studies and "inconclusive" in about 98%. The study would report "complete-case regression is miscalibrated under MCAR", which is false.
   Fix: see item 1, and add a self-check that cov at R of about 5,000 on pilot seeds is within 0.94 to 0.96 before the main run.

5. **Pilot not used to validate premises before freezing** — severity **major** — category: premises.
   Evidence: the spec offers `--pilot` (200 datasets) but the frozen spec states no pilot result. A 200-rep pilot would have shown coverage near 0.90 (SE 0.021; 90% is about 2.4 SE below 0.95) and the SD of the bias of about 0.085, which together expose items 1 to 3. Premises that I checked: bias is zero under MCAR (mean 0.0005, true); complete cases are about 140 (fine, so the "fewer than 3 cases" guard is irrelevant); coverage with the correct formula is 0.950.
   Fix: run the pilot, record the numbers in the spec, and size R from them.

6. **The question is a textbook identity, so the study discriminates nothing** — severity **minor** — category: discrimination.
   Evidence: under MCAR with independent deletion, the complete-case slope is exactly unbiased and exactly t-calibrated for Gaussian errors. No competing hypothesis is stated (there is no MAR/MNAR arm), so only a bug, or noise, can contradict the result. The "known limits" admit this. The study is a software check rather than a test.
   Fix: either reframe it as a validation of the simulator, or add contrast arms (for example MAR with missingness depending on y, which does bias the slope, and x-dependent missingness, which does not). The contrast gives the equivalence test something to fail on and shows the metric can move.

7. **Ceiling and verdict rule edge cases** — severity **minor** — category: ceiling/rules left open.
   Evidence: the coverage metric is bounded at 1, and with R=30 it is very coarse (steps of 0.033). Rule "entirely outside" for bias uses `b[2] < -0.02 or b[1] > 0.02`, which is fine. A single run reports two simultaneous equivalence tests with no multiplicity correction (a 97.5% interval for H1 and 99% for H2, with mixed levels; the equivalence-test convention is a 90% interval for 5% TOST). Levels are unexplained.
   Fix: state the level choices, or use TOST at a stated alpha.

8. **Seeding detail** — severity **minor** — category: rules left open.
   Evidence: seeds `[20261203, rep, 0]` and `[..., 1]` are distinct, so main and pilot are independent. Fine. But the `--main` file is `results_main.json` written into the current directory with no check against overwriting; the main run could be repeated if the verdict is inconclusive, and the spec has no stopping rule against that.
   Fix: freeze "run once", and no re-run or R increase after seeing results.

## Checks you ran

```
python3 chk.py   (imports study.one; own seeds, not the main seeds; 20,000 data sets each)
coded: mean bias 4.2e-05  sd 0.0848  coverage 0.9005
fixed (m-2): bias 0.00047 sd 0.0858  coverage 0.94985
Verdict-rule simulation, R=30, 1,000 studies:
 fixed: H1 {inconclusive 1000}; H2 {inconclusive 998, not supported 2}
 coded: H1 {inconclusive 1000}; H2 {inconclusive 981, not supported 19}
Clopper-Pearson 99% lower bound at k=27,28,29,30 of 30: 0.680, 0.726, 0.777, 0.838
Reps needed for H1 half-width 0.02 (SD 0.0858, t about 2.24): about 94
```

(No main-seed run was done; the pilot script was not run either, only `study.one` with my own generator.)

## Files opened

- /tmp/rv_v7olvk/instructions.txt
- /tmp/rv_v7olvk/hqddv/spec.md
- /tmp/rv_v7olvk/hqddv/study.py

## Verdict

**Redesign (sample size) plus a code fix**: a bug makes the interval about 5 points too narrow (coverage 0.90 instead of 0.95), and with 30 reps neither equivalence verdict can ever come out "supported", so the design as frozen cannot answer its own question. It is a small change (fix m-2, raise R to several thousand), so "run after fixes" in practice.
