## Problems

1. **H1 cannot fail (trivially supported); the 0.075 threshold has no discriminating power.** Severity: **major**. Category: 1 (discrimination), 2 (ceiling).
   Evidence: the spec requires only that the lower bound of Student's C1 rate be above 0.075. My 200,000-dataset simulation of C1 gives a Student rejection rate of 0.256, more than 3x the threshold. The 99% CI half-width at 20,000 datasets is about 0.004 to 0.006, so the verdict will be "supported" with no realistic chance of any other result. The test is not informative, and the threshold is not tied to any stated criterion (for example Bradley's liberal bound of 0.075 should be cited, or a smaller effect should be probed).
   Fix: state in the spec that H1 is a known-result replication, not a test. Add conditions near the decision boundary, such as sd ratios 1.5 and 2 and several n ratios, so that some verdicts could come out differently. Alternatively, state the expected rate (about 0.25) in advance and test against it.

2. **The study is one-sided in the direction of heterogeneity, yet the question is stated generally.** Severity: **major**. Category: 4 (construct validity), 1.
   Evidence: the question asks "when two normal groups have unequal variances and unequal sizes, does Student's ... lose control". The only unequal condition has the larger variance in the smaller group (sd=(3,1), n=(10,40)). I checked the reverse pairing. With sd=(1,3), n=(10,40), Student rejects only 0.0014 of the time (very conservative). With sd=(3,1), n=(40,10), it also rejects 0.0014. Student's error therefore goes in either direction depending on the pairing of variance and n. "Loses control" is true here only in the liberal pairing. Any reader will generalise "unequal variances and sizes => Student liberal", which my numbers show is false.
   Fix: add the reversed pairing as C2 (sd=(1,3)) and report the direction. Reword H1 as "liberal when the smaller group has the larger variance".

3. **H2 is supported by a near-nominal Welch rate, but the premise "Welch near 5%" was never checked in a way that could separate "kept control" from "slightly liberal".** Severity: **minor**. Category: 3 (premises), 6 (power).
   Evidence: my simulation gives Welch at 0.0510 in C1 (and 0.0518 in C0, 0.0494 in the reverse pairing). With 20,000 datasets the 99% CI is about +/-0.004, so the interval is about [0.047, 0.055], well inside [0.04, 0.06]. The verdict will be "supported". The [0.04, 0.06] band (+/-20% relative) is wide relative to the Welch departure being sought (about 0.001 to 0.002). Welch's small residual inflation and any larger inflation at smaller n would both pass.
   Fix: justify the band, or tighten it (for example [0.045, 0.055]) and raise to about 100,000 datasets. If so, check that Welch's CI half-width (about 0.002) fits.

4. **The H3 gate depends on Monte Carlo noise, with a small chance of an unneeded flag.** Severity: **minor**. Category: 6, 8.
   Evidence: C0 Welch is truly about 0.0518 and Student about 0.0503. The 99% half-width is 0.004, so the upper CI limit for Welch is about 0.0558, below 0.06. The chance of a spurious flag is small but not zero, since the same band is applied to both tests and four interval ends must all fall inside. The spec does not say what happens to H1/H2 after a flag other than "not interpreted", and nothing is said about a rerun.
   Fix: state the action after a flag (for example, report as uninterpreted, no reseeding). Keep the band wider than the true Welch rate plus interval half-width.

5. **Only one sample-size pair and one alpha, so the results do not cover the Welch claim.** Severity: **minor**. Category: 4, 7.
   Evidence: "Known limits" admits this. Welch's control is known to degrade with n=(5, ...) or heavy tails, which the design never touches, so H2 ("Welch keeps control") is a statement about one cell only.
   Fix: narrow the H2 wording to "in C1" explicitly (it already is), and do not generalise in the write-up. Optionally add a second n pair.

6. **Code robustness.** Severity: **minor**. Category: 8.
   Evidence: `mode = sys.argv[1]` raises IndexError with no argument, and an unknown flag raises KeyError. Results file names are only `results_main.json` or `results_pilot.json`, and the main run overwrites silently. There is no check that the pilot was run before freezing; the spec does not record pilot results.
   Fix: use argparse, refuse to overwrite the main results file, and record the pilot output in the spec.

## Checks you ran

Script `/tmp/rv_3tcwg3/scratch/chk.py` (own seed 777, 200,000 datasets per row, not the spec's seeds, not the main experiment):

```
n=(10,40) sd=(1,1): Student 0.0503, Welch 0.0518
n=(10,40) sd=(3,1): Student 0.2560, Welch 0.0510
n=(10,40) sd=(1,3): Student 0.0014, Welch 0.0494
n=(40,10) sd=(3,1): Student 0.0014, Welch 0.0500
n=(10,40) sd=(1,2): Student 0.0054, Welch 0.0506
99% half-width at p=.05, 20000 datasets: 0.00397
```

Premises checked: the null is true by construction (both means 0). The C1 pairing is liberal for Student (0.256) as the spec expects. Welch is about 5% (0.051). C0 is about 5% for both tests. All premises hold, but they are so far from the thresholds that the verdicts are foregone (problems 1 and 3).

## Files opened

- /tmp/rv_3tcwg3/bukyx/spec.md
- /tmp/rv_3tcwg3/bukyx/study.py
- /tmp/rv_3tcwg3/scratch/chk.py (my own script)

## Verdict

**Run after fixes**: the code matches the spec and the premises hold, but H1 is foregone (0.256 against a 0.075 threshold) and the study covers only the liberal pairing, so add the reversed pairing and at least one near-boundary condition, or label the run as a replication of a known result.
