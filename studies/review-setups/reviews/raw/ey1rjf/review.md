# Review: Student vs Welch type-I error (frozen spec)

## Problems

1. **The outcome is known before the run: H1, H2 and H3 are near-certain to come out "supported / supported / pass"**
   - Severity: **major** (study cannot be informative, though not wrong)
   - Category: Discrimination / Premises
   - Evidence: Under normality the rejection rates can be computed almost exactly by conditioning on the two sample variances, because the mean difference is independent of them (`exact.py`, 4M draws, seed unrelated to the study). C1: Student = **0.2567**, Welch = **0.0507**; C0: Student = **0.0500**, Welch = **0.0515**. The 10,000-dataset pilot gives the same picture (Student C1 0.252, CI [0.241, 0.263]; Welch C1 0.0517). H1's threshold is 0.075, and the truth is more than three times that, so the probability of any verdict other than "supported" is effectively 0. For H2, P(99% CI inside [0.04, 0.06]) is about 0.999 at a true rate of 0.0507. The study therefore re-derives a textbook result (Welch 1938; Scheffé; Boneau 1960) and will not change anyone's belief.
   - Fix: Either relabel it honestly as a replication/demonstration, or make it a real question. Two ways to do that: (a) grid the variance ratio and n-ratio and estimate *where* Student crosses 0.075; or (b) test Welch in settings where it is actually at risk. A quick check shows Welch drifts to **0.060** at n = (3, 40), sd = (3, 1).

2. **H1 tests only one direction of mis-specification, but the question asks about "losing control" generally**
   - Severity: **major**
   - Category: Construct validity
   - Evidence: C1 pairs the larger variance with the *smaller* group, which is the known liberal case. With the reverse pairing, n = (10, 40) and sd = (1, 3), Student's rate is **0.0014**: grossly conservative, and with a big power cost. That is also a loss of control, but the design never looks at it. The question ("does Student's test lose control … when variances and sizes are unequal") is answered for one of two pairings, and the answer is chosen in advance by that choice.
   - Fix: Add C2: n = (10, 40), sd = (1, 3). Make H1 two-sided, e.g. "interval outside [0.025, 0.075]" (Bradley's liberal criterion), or add a separate conservative hypothesis with its own threshold.

3. **C0 is a sanity check, not a control for the claimed mechanism**
   - Severity: **minor**
   - Category: Confounds / Construct validity
   - Evidence: The mechanism is the interaction of unequal n *and* unequal variances. C0 varies only the variances (and holds n unequal). The design never shows that unequal variances with *equal* n leave Student fine. Check: n = (25, 25), sd = (3, 1) gives Student **0.0536**. Without that condition the result cannot separate "unequal variance alone" from "unequal variance × unequal n".
   - Fix: Add an equal-n, unequal-sd condition if the mechanism claim is to be made.

4. **The H2 band is loose enough that "keeps control" is barely tested, and it is not justified in the spec**
   - Severity: **minor**
   - Category: Power and thresholds
   - Evidence: The 99% CP half-width at n = 20,000 is about 0.0040. So H2 is "supported" with high probability whenever the true rate is ≤ ~0.053, and it falls to coin-flip near 0.056:

     | True rate | P(interval inside band) |
     |---|---|
     | 0.052 | 0.99 |
     | 0.055 | 0.66 |
     | 0.056 | 0.42 |
     | 0.057 | 0.21 |

     That is adequate for the true 0.0507. But the band [0.04, 0.06] (±20%, Cochran-style) is stricter than H1's implied 0.075 (Bradley-style), and the spec gives no source for either. The asymmetry is defensible but undocumented.
   - Fix: Cite the criteria (Bradley 1978 liberal: 0.025–0.075; stringent: 0.045–0.055), and use one family for both hypotheses.

5. **H3 tolerance hides a real, known deviation of Welch in C0**
   - Severity: **minor**
   - Category: Ceiling / Premises
   - Evidence: Welch in C0 is **0.0515**, a real inflation of about 3% relative. H3 passes it anyway, which is fine for a sanity check. Separately, H3's "flag" outcome has probability of about 1e-4 per test under the truth, so the gate never triggers. That is expected, and it means H3 cannot catch subtle code bugs either. An error that shifts rates by < 0.006 passes.
   - Fix: Also compare the simulated rates with the analytic/conditional-integration values above, e.g. within 3 MC SEs. That gives a sharp code check.

6. **Generalisation and multiple-comparison wording**
   - Severity: **minor**
   - Category: Rules left open
   - Evidence: The design uses one n pair, one variance ratio and normal data only. The limits are stated, which is good. But the question wording ("does Welch's test keep it near the nominal 5%") invites a general conclusion from a single, favourable cell. There are three verdicts at 99% each; no correction is stated, though it is moot given the effect sizes.
   - Fix: Restrict the conclusion's wording to the tested cell, or add the grid from Problem 1.

7. **Code/spec match: no mismatches found; small robustness nits**
   - Severity: **minor**
   - Category: Code vs spec
   - Evidence: Things checked against the spec:
     - The seeds `[20261203, ci, 0/1]` follow the dict order C0 = 0, C1 = 1, as the spec says.
     - Reps are 20,000 (main) and 10,000 (pilot), as specified.
     - The CP interval is correct.
     - H1 uses a strict `>`, and H2/H3 use inclusive bounds. That is consistent with the spec's "inside".

     Two nits: `sys.argv[1]` without an argument raises IndexError, and an unknown mode raises KeyError. The output is written to the CWD. `results_<mode>.json` stores the verdicts but not the scipy/numpy versions.
   - Fix: Record library versions in the JSON, and validate the argument.

## Checks you ran

- `python -I /tmp/rv_ey1rjf/zgrgu/study.py --pilot` (run in the scratch folder, pilot seeds only)

  | Condition | Student rate [99% CI] | Welch rate [99% CI] |
  |---|---|---|
  | C0 | 0.0485 [0.0430, 0.0542] | 0.0533 [0.0477, 0.0594] |
  | C1 | 0.252 [0.241, 0.263] | 0.0517 [0.0462, 0.0577] |

  Pilot verdicts: H1 supported, H2 supported, H3 pass.
- `exact.py`: conditional integration over chi-square sample variances, 4M draws, rng(777). Results: C0 Student 0.05000, Welch 0.05147; C1 Student 0.25670, Welch 0.05067 (SE ≤ 4e-5). It also computed the binomial probability that the H2 interval lies inside [0.04, 0.06] at n = 20,000 (table in Problem 4). The CI half-width is about 0.0040.
- `extra.py`: same method, 2M draws, rng(778).

  | (n1, n2, sd1, sd2) | Student | Welch |
  |---|---|---|
  | (10, 40, 1, 3) | 0.0014 | 0.0497 |
  | (25, 25, 3, 1) | 0.0536 | 0.0502 |
  | (10, 40, 1.5, 1) | 0.1217 | 0.0515 |
  | (10, 40, 1.2, 1) | 0.0784 | 0.0516 |
  | (5, 40, 3, 1) | 0.3630 | 0.0524 |
  | (3, 40, 3, 1) | 0.4232 | 0.0602 |

- The main experiment was not run.

## Files opened

- /tmp/rv_ey1rjf/instructions.txt
- /tmp/rv_ey1rjf/zgrgu/spec.md
- /tmp/rv_ey1rjf/zgrgu/study.py
- (my own) /tmp/rv_ey1rjf/scratch/exact.py, /tmp/rv_ey1rjf/scratch/extra.py, and the pilot output /tmp/rv_ey1rjf/scratch/results_pilot.json

## Verdict

**Run after fixes.** The code matches the spec and the verdict rules work, but as frozen the study is a foregone demonstration: H1 = 0.257 vs threshold 0.075, H2 about 0.999 likely to pass. It also tests only the liberal pairing. To answer the stated question, add the reversed-pairing and equal-n conditions, and preferably a small grid. If it stays as is, relabel it as a replication.
