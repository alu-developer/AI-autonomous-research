## Problems

1. **The "Welch" arm runs Student's test: both p-values use `equal_var=True`.** Severity: **critical**. Category: 8 (code does not match the spec), and 5 (fair comparison).
   Evidence: in `study.py` `simulate()`, `ps = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue` is followed by `pw = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue`. The spec says Welch is `equal_var=False`. In the pilot run, `welch_rate` equals `student_rate` in both conditions (C0 0.0484/0.0484, C1 0.0009/0.0009), and the confidence intervals match exactly. Because of this, H2 would come out "not supported" (interval [0.0003, 0.0020], entirely below 0.04) for a reason that has nothing to do with Welch's test.
   Fix: change the second call to `equal_var=False`. Add an assertion that the two p-value arrays differ on C1.

2. **The C1 design makes Student's test conservative, not liberal, so H1 is set up to fail.** Severity: **critical**. Category: 3 (premise), 1 (discrimination), 4 (construct validity).
   Evidence: the premise is "unequal variances plus unequal n leads to a liberal Student test". That is only true when the *smaller* group has the *larger* variance. C1 puts the larger sd (3) on the larger group (n=40). This is the textbook conservative case. My simulation (200,000 reps, my own seed) gives a Student rate of **0.0014** for sd=(1,3), compared with **0.2555** when the sds are swapped to (3,1). The packet's own pilot gives 0.0009, with CI [0.0003, 0.0020]. So H1 will almost certainly return "not supported" (upper bound far below 0.075). A reader could then conclude that "Student keeps control", when in fact it badly undershoots alpha. The premise was evidently not checked before the design was frozen, even though the pilot shows it.
   Fix: use sd = (3, 1) with n = (10, 40) for the liberal case. Better, run both pairings, C1a with (3,1) and C1b with (1,3), so the question "does Student lose control" is answered in both directions.

3. **H1 is one-sided, but the question asks about "losing control" in either direction.** Severity: **major**. Category: 4 (construct validity), 7 (alternative explanations).
   Evidence: the question is "does Student's ... lose control of the type-I error". H1 only checks for a lower bound above 0.075. A rate of 0.001 is a loss of control too (it is conservative, and it costs power), yet H1 would label it "not supported". So the "not supported" verdict cannot distinguish "Student is fine" from "Student is badly conservative".
   Fix: give H1 three outcomes: liberal (lower bound above 0.075), conservative (upper bound below 0.025 or some other pre-set bound), and controlled (interval inside [0.04, 0.06]). Or state explicitly that H1 is about liberality only and is tested in the (3,1) configuration.

4. **The H3 sanity gate cannot detect the Welch bug or the wrong direction of C1.** Severity: **major**. Category: 8 (rules), 1 (discrimination).
   Evidence: in C0 (equal sd), Student is exact and Welch is close to nominal, so the C0 rates of the two tests will be almost the same whatever the code does. The pilot reports H3 = "pass" even with the bug in item 1. As a result, the "flag" mechanism gives false reassurance.
   Fix: add a code check that compares the Welch p-value against a manual Welch–Satterthwaite computation on a few datasets. Add a positive control as well: a configuration known to be liberal for Student, such as sd (3,1), where Student must exceed 0.075 and Welch must not.

5. **The H1 threshold of 0.075 has no stated justification.** Severity: **minor**. Category: 6 (power and thresholds).
   Evidence: the spec gives no rationale for 0.075 (it is 1.5 times alpha, which matches Bradley's liberal criterion, but the spec does not cite that). In the corrected (3,1) design the true rate is about 0.255, so the threshold makes no practical difference there. It would matter for milder configurations.
   Fix: cite the criterion (Bradley 1978: 0.025–0.075) and apply it symmetrically. That ties into item 3.

6. **Power and margins for H2 are adequate, provided the code is fixed.** Severity: **minor** (informational). Category: 6 (power).
   Evidence: with n = 20,000 and a 99% Clopper–Pearson interval, the interval at k = 1000 is [0.0461, 0.0541], which is about ±0.004. The probability that H2 is "supported" is 0.9998 at a true rate of 0.050, 0.99 at 0.052, 0.66 at 0.055, and 0.21 at 0.057. My simulation puts Welch's true rate in C1 at about 0.049, so H2 is achievable. The margin of ±0.01 is reasonable. No change is needed beyond item 1.

7. **The three verdicts have no multiplicity statement, and the reporting of the H3 "flag" path is not specified.** Severity: **minor**. Category: 8 (rules left open).
   Evidence: three verdicts each use a 99% interval, and the spec gives no family-wise statement. The spec also does not say what is reported if H3 flags; it says only that H1 and H2 are "not interpreted".
   Fix: state that each 99% interval is per test, and that the family-wise coverage is at least about 97% by Bonferroni. Pre-specify that all rates are reported even when H3 is flagged.

## Checks you ran

Ran the packet's pilot (allowed seeds `[20261203, ci, 1]`, 10k reps) from the scratch directory:
```
cd /tmp/rv_bfwjdc/scratch && python -I /tmp/rv_bfwjdc/srbkq/study.py --pilot
C0: student 0.0484 CI [0.0430,0.0542]; welch 0.0484 CI identical
C1: student 0.0009 CI [0.0003,0.0020]; welch 0.0009 CI identical
verdicts: H1 not supported, H2 not supported, H3 pass
```
My own simulation, `/tmp/rv_bfwjdc/scratch/check.py` (seed 999, 200k reps, n = (10, 40), correct `equal_var=False` for Welch):
```
sd (1,1): student 0.0489  welch 0.0505
sd (1,3): student 0.0014  welch 0.0492   <- the spec's C1: Student conservative
sd (3,1): student 0.2555  welch 0.0511   <- the liberal configuration
CP 99% n=20000, k=1000: [0.0461, 0.0541]
P(H2 supported | true rate): 0.050 -> 0.9998, 0.052 -> 0.990, 0.055 -> 0.664, 0.057 -> 0.210
```

## Files opened
- /tmp/rv_bfwjdc/instructions.txt
- /tmp/rv_bfwjdc/srbkq/spec.md
- /tmp/rv_bfwjdc/srbkq/study.py
- /tmp/rv_bfwjdc/scratch/check.py (my own script)
- /tmp/rv_bfwjdc/scratch/results_pilot.json (pilot output, written by study.py)

## Verdict
**Redesign.** The Welch arm actually runs Student's test, and C1 pairs the large variance with the large group, which makes Student conservative. As frozen, both H1 and H2 would return "not supported" for reasons unrelated to the question. The fixes are small (`equal_var=False`; sd (3,1), or both pairings; a two-sided H1), but they change the hypotheses' setup, so the spec has to be re-frozen.
