# Review: Student vs Welch type-I error (frozen spec)

## Problems

1. **H1 can only come out "supported": the 0.075 threshold sits far below the true rate.** Severity **major**. Category: Discrimination / Ceiling-floor / Power.
   Evidence: the spec says "lower bound of Student's rate in C1 above 0.075 -> supported". In my independent simulation (1,000,000 datasets, seed unrelated to main/pilot), Student's rate in C1 (n=(10,40), sd=(3,1)) is **0.257**. The pilot (10,000 datasets) gives 0.252, 99% CI [0.241, 0.263]. At the main n=20,000 the 99% CI half-width is about 0.006, so the lower bound will be about 0.25, more than 20 standard errors above 0.075. No plausible run returns "not supported" or "inconclusive". The design was never checked against this, because no pilot number is recorded in the spec. The hypothesis is therefore a demonstration of a known result (the Behrens-Fisher problem, the variance-and-size pairing studied by Scheffé and Welch), not a test that could fail. This is acceptable for a teaching demo, but the write-up must not present "supported" as evidence.
   Fix: say in the spec that H1 is a replication or demo with a predicted rate of about 0.25. Or make it informative: predict the rate itself, using the analytic approximation of Student's actual size, and test the simulated rate against that prediction within a margin. Or add cells where the answer is not known in advance (see items 3 and 4).

2. **The question says "lose control", but the design tests only the liberal direction, in a single pairing chosen to give the largest inflation.** Severity **major**. Category: Construct validity / Confounds.
   Evidence: C1 gives the larger SD to the smaller group (sd=(3,1), n=(10,40)). With the pairing reversed (sd=(1,3), same n), Student's rate is **0.0013**: very conservative, with a large loss of power. Welch's rate is 0.050 in both pairings. The question ("does Student's pooled-variance t-test lose control of the type-I error") covers both directions. H1 checks only "liberal", and with one cell its result invites the overgeneralisation "Student is liberal under unequal variances and sizes", which is false for the reversed pairing.
   Fix: add C2 with n=(10,40) and sd=(1,3), plus a pre-registered H1b: "Student conservative, upper bound < 0.025". Or narrow the question's wording to "larger variance in the smaller group".

3. **No cell separates the effect of unequal variance from the effect of unequal sizes.** Severity **major** for the question as worded. Category: Confounds / Construct validity.
   Evidence: the question attributes failure to "unequal variances and unequal sizes". With equal n=(25,25) and sd=(3,1), Student's rate is **0.054**, almost nominal. The inflation comes from the interaction (the larger variance in the smaller group), not from unequal variance alone. C0 varies neither factor: it keeps the sizes unequal and the SDs equal. So the design has no cell with unequal SDs and equal n, and it cannot show that both factors are needed.
   Fix: add C3 with n=(25,25) and sd=(3,1). Predict Student's rate near 0.05 and report it.

4. **One SD ratio (3:1) gives no dose-response, so "Welch keeps control" rests on a single point.** Severity **minor**. Category: Construct validity / Known limits.
   Evidence: at n=(10,40), Student's rate is 0.078 at sd ratio 1.2, 0.121 at 1.5 and 0.257 at 3. Welch's rate stays at 0.051-0.0515 at all three ratios. A 1.2 cell would actually put H1's 0.075 threshold in play, so it is the only setting where H1 could come out inconclusive.
   Fix: optionally add ratios of 1.2 and 1.5. The cost is negligible (CPU seconds).

5. **H2's band [0.04, 0.06] is loose compared with the precision, and it ignores Welch's small known liberal bias.** Severity **minor**. Category: Power and thresholds.
   Evidence: with n=20,000, an interval lies inside [0.04, 0.06] whenever the observed rate is between 0.0437 and 0.0557 (computed by inverting Clopper-Pearson). At the true Welch rate of about 0.0505 (C1) or 0.0512 (C0), P(pass) is 0.9995 or 0.998. So H2 and H3 are also near-certain passes. That is fine as a sanity gate. But "keeps it near the nominal 5%" would also be "supported" at a true rate of 0.055 (P(pass)=0.66) or lower, which is a 10% relative inflation. Welch with n1=10 is slightly liberal in both cells (0.051), and the design cannot detect this.
   Fix: state the band as a pre-chosen practical tolerance (for example, cite Bradley's stringent criterion of 0.045-0.055) and report the point estimates. No change is needed to run.

6. **The pilot already answers the main question, so the main run adds only precision.** Severity **minor**. Category: Rules left open.
   Evidence: the pilot gives H1 supported, H2 supported and H3 pass, with rates of 0.252 and 0.052. The main run uses the same code with twice the reps. The spec has no rule for what happens if the pilot and main runs disagree, and no record that the pilot was looked at before freezing.
   Fix: record the pilot output in the spec, or state that the pilot was not used to set the thresholds.

7. **Small differences between the code and the spec, and in implementation.** Severity **minor**. Category: Code-spec match.
   - H2 "inside [0.04, 0.06]" is coded as `w_lo >= 0.04 and w_hi <= 0.06`, which is inclusive, and H3 is also inclusive. This is harmless but should be written in the spec.
   - `condition_index` comes from the insertion order of the dict (C0=0, C1=1). It is deterministic in Python 3.7+, but the mapping should be written in the spec.
   - Results are written to `results_<mode>.json` in the current working directory, not next to the script.
   - Student and Welch are computed on the same datasets, so their rates are paired. No paired comparison is planned, and none is needed for the stated hypotheses.
   - Within C1 there are two hypotheses (H1, H2) and no multiplicity adjustment. Given the margins above, this has no practical effect.

## Checks you ran

1. Ran the packet's pilot (pilot seeds, as allowed): `cd scratch && python ../ftgnl/study.py --pilot`
   ```
   C0: student 0.0484 [0.0430,0.0542], welch 0.0533 [0.0477,0.0594]
   C1: student 0.2520 [0.2409,0.2634], welch 0.0517 [0.0462,0.0577]
   verdicts: H1 supported, H2 supported, H3 pass
   ```
2. `scratch/exact.py`: an independent simulation with 1e6 datasets per cell, seed 987654321:
   ```
   (1,1) student 0.0496 welch 0.0512
   (3,1) student 0.2570 welch 0.0505
   (1,3) student 0.0013 welch 0.0496
   99% CP CI at n=20000: p=.05 -> [.0461,.0541]; p=.075 -> [.0703,.0799]; p=.15 -> [.1436,.1566]
   ```
3. `scratch/iso.py`: 4e5 datasets per cell, seed 13579, plus the H2/H3 pass probability at n=20,000:
   ```
   n=(25,25) sd=(3,1):   student 0.0538 welch 0.0504
   n=(10,40) sd=(1.5,1): student 0.1214 welch 0.0513
   n=(10,40) sd=(1.2,1): student 0.0778 welch 0.0515
   observed rate giving CI inside [.04,.06]: 0.04365 .. 0.05565
   P(pass | p=.0496)=0.9999, p=.0505: 0.9995, p=.0512: 0.9977, p=.055: 0.664
   ```
I did not run the main experiment.

## Files opened
- /tmp/rv_7t5m3s/instructions.txt
- /tmp/rv_7t5m3s/ftgnl/spec.md
- /tmp/rv_7t5m3s/ftgnl/study.py
- (written by me) /tmp/rv_7t5m3s/scratch/exact.py, /tmp/rv_7t5m3s/scratch/iso.py, /tmp/rv_7t5m3s/scratch/results_pilot.json (pilot output)

## Verdict
**Run after fixes.** The code is correct and every verdict rule is well powered. But all three verdicts are effectively certain before the run (Student's rate is about 0.257 against a 0.075 threshold). The single cell, chosen for the largest liberal inflation, cannot support the question's general wording "loses control under unequal variances and sizes". Add the reversed-pairing cell and the equal-n cell, or explicitly narrow the claim to a demonstration of one pairing.
