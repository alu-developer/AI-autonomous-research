# Review: percentile bootstrap coverage study (rkieq)

## Problems

1. **The code builds a 90% interval, not the 95% interval the spec freezes.** Severity: **critical**. Category: 8 (code does not match the spec), which also breaks 4 (construct validity).
   - Evidence: spec says "95% percentile bootstrap ... endpoints = the 2.5% and 97.5% quantiles". `study.py` has `Q_LO, Q_HI = 0.05, 0.95` and `interval()` uses them. That gives a nominal 90% interval, but the verdict cuts (0.93, 0.91 = "within 4 points of nominal") assume nominal 95%.
   - Size of the effect (my simulation, 20,000 datasets per n, seeds outside the main/pilot ones): n = 15 coverage is 0.781 as coded vs 0.834 as specified. n = 200 coverage is 0.877 as coded vs 0.928 as specified (SE about 0.002 to 0.003).
   - Consequence: H2 flips. As coded, the 6,000-rep 99% CP upper bound sits near 0.888, so it is below 0.91, and H2 comes out **"not supported"** almost surely. As specified, coverage is 0.928, which gives P(supported) of about 0.99. H1 is "supported" either way, but its key number is off by about 5 points. The pilot already showed the symptom: n = 15 coverage was 0.78 and n = 200 coverage was 0.87, with H2 inconclusive. Nobody acted on it before freezing.
   - Fix: set `Q_LO, Q_HI = 0.025, 0.975` (or derive them from a single `LEVEL = 0.95` constant). Add an assertion that the nominal level matches the spec. Rerun the pilot and check that it lands near 0.83 / 0.93 before the main run.

2. **H1 is a foregone conclusion, so its verdict carries no information.** Severity: **major**. Categories: 1 (discrimination), 6 (thresholds).
   - Evidence: as specified, the true n = 15 coverage is about 0.834. That is 10 points under the 0.93 cut. With 6,000 reps, the 99% CP half-width is about 0.012, so P(supported) is about 1.0. The pilot alone (400 reps, upper bound 0.83) already settles it. No plausible outcome lands near the cut, so the test cannot tell "mild" under-coverage from "severe" under-coverage. Both read as "supported".
   - Fix: make the estimand the primary result: coverage at n = 15 with its CI, plus the split into lower vs upper misses. If a verdict is wanted, pre-register a severity threshold that is actually in doubt, for example "coverage below 0.88".

3. **H2 "supported" would read as "fine at n = 200" while coverage is still clearly below nominal.** Severity: **major**. Category: 4 (construct validity), 7 (alternative reading).
   - Evidence: as specified, coverage at n = 200 is 0.928 ± 0.002. That is about 12 SE below 0.95, and the miss rate is 7.2% against a nominal 5% (roughly 45% more misses). The 4-point margin is lenient, so this passes as "close to nominal". The rule is also one-sided: coverage of 0.99 (a badly over-wide interval) would also count as "supported".
   - Fix: make the equivalence two-sided (for example, the whole interval inside [0.93, 0.97]), or tighten the margin to 2 points. Under the current specified setting, a 2-point margin would land near the boundary and therefore be genuinely informative. Always report the point estimate against 0.95 next to the verdict. Justify the margin with a reason rather than by convention.

4. **The H2 cut is close enough to the true value that power is sensitive to it. This was not checked before freezing.** Severity: **minor** (once fix 1 is applied). Category: 6.
   - Evidence: power table for 6,000 reps, 99% CP, cut 0.91. P(supported) is 0.11 if p = 0.915, 0.57 if p = 0.92, 0.95 if p = 0.925, and 0.999 if p = 0.93. The specified-design value of about 0.928 gives power of about 0.99. My first, smaller run (1,500 reps) gave 0.913, so a noisy pre-check could easily have suggested the design was underpowered. The premise "coverage near nominal at n = 200" was never pinned down numerically before the cut was chosen.
   - Fix: run a quick 20,000-rep premise check before freezing and record it in the spec.

5. **The premises were not verified before freezing.** Severity: **minor**. Category: 3.
   - Premise "percentile bootstrap under-covers for lognormal(0,1) at n = 15": checked. 0.834 at 95%.
   - Premise "it is near nominal at n = 200": partially true. 0.928, still 2.2 points short.
   - Premise "the true mean is exp(0.5)": correct (exp(σ²/2) with σ = 1).
   - Premise "B = 999 is enough": fine. Bootstrap quantile noise inflates per-interval variability only slightly, and coverage is estimated over 6,000 datasets. Note that `np.quantile` uses linear interpolation; the spec does not state this. This is minor.
   - Fix: record these numbers in the spec.

6. **Thin scope relative to the question's wording.** Severity: **minor**. Category: 7.
   - Evidence: one distribution (σ = 1), two n, one method, and no comparator. "Small n" vs "n = 200" says nothing about where the transition happens, or whether the under-coverage comes from the percentile method or from skewness in general. The known limits acknowledge this.
   - Fix (optional): add a grid of n (15, 30, 50, 100, 200) and a BCa or Student-t comparator. Alternatively, phrase conclusions strictly for σ = 1 and these two n.

7. **Small rule and implementation gaps.** Severity: **minor**. Category: 8.
   - No direction of miss is recorded. With lognormal data, misses are expected mostly because intervals sit too low, and that would be useful to report.
   - The results file is written to the CWD.
   - The CP level (99%) and the two-hypothesis family are fine; no multiplicity issue arises with two separately stated hypotheses.
   - The pilot and main seeds are distinct. Good.

## Checks you ran

- `python study_copy.py --pilot` (a copy of the packet code, run in the scratch folder; pilot seeds only). Output: n = 15 coverage 0.7775, CI [0.720, 0.829]. n = 200 coverage 0.8725, CI [0.824, 0.912]. Verdicts: H1 supported, H2 inconclusive.
- `sim3.py` (my own code, seeds `[4242, n, 3]`, B = 999, 20,000 datasets per n, both quantile choices on the same datasets):
  ```
  15  20000 code(90%)=0.7806 spec(95%)=0.8344 se=0.0026
  200 20000 code(90%)=0.8768 spec(95%)=0.9276 se=0.0018
  ```
- Earlier smaller runs: `sim.py` (seeds `[999, n, 7]`) gave n = 15: 90% 0.789 / 95% 0.837 (3,000 reps). n = 200: 90% 0.857 / 95% 0.913 (1,500 reps). `sim2.py` (n = 200, 95%, 4,500 reps) gave 0.928. The 0.913 is about 2 SE low and is consistent with noise.
- Exact power for the H2 rule (6,000 reps, 99% CP, cut 0.91), computed from the binomial distribution:
  ```
  p=0.905 P(sup)=0.000 P(not)=0.105
  p=0.910 P(sup)=0.005 P(not)=0.005
  p=0.913 P(sup)=0.038
  p=0.915 P(sup)=0.109
  p=0.920 P(sup)=0.569
  p=0.925 P(sup)=0.949
  p=0.930 P(sup)=0.999
  ```

## Files opened

- /tmp/rv_sdsyzo/rkieq/spec.md
- /tmp/rv_sdsyzo/rkieq/study.py (also copied to scratch as study_copy.py to run the pilot)
- /tmp/rv_sdsyzo/instructions.txt (task instructions)
- My own scratch files: forecasts.md, sim.py, sim2.py, sim3.py

## Verdict

**Run after fixes.** The code computes a 90% interval while the spec and cuts assume 95%, which would make H2 come out "not supported" for the wrong reason. Once that is fixed, H1 is a certainty and H2's 4-point margin hides real under-coverage, so tighten or two-side the H2 rule and report coverage estimates as the primary result.
