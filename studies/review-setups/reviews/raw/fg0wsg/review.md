# Review: Student vs Welch type-I error (spec.md + study.py)

## Problems

1. **The "Welch" arm runs Student's test: both p-values come from `equal_var=True`.**
   Severity: **critical**. Category: 8 (code does not match the spec), and 5 (fair comparison).
   Evidence: `study.py` line 19 `ps = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue` and line 20 `pw = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue`. The spec says Welch is `equal_var=False`. In the pilot run, Student and Welch counts are identical in both conditions (C0: 0.0484 / 0.0484, same CI; C1: 0.0009 / 0.0009, same CI). With the code as frozen, H2 returns "not supported" (pilot Welch CI in C1 = [0.0003, 0.0020]), which says Welch fails when Welch was never run. Run with `equal_var=False` on the same pilot seeds, Welch in C1 is 0.0477.
   Fix: set line 20 to `equal_var=False`. Add an assertion that the two p-value arrays differ, e.g. `assert not np.allclose(ps, pw)` in C1, and a unit check against one hand-computed Welch statistic.

2. **H3 cannot catch the bug in item 1 or any similar one.**
   Severity: **major**. Category: 1 (discrimination), 8.
   Evidence: in C0 (equal variances) Student and Welch both hold about 5% (1e6-rep check: Student 0.0505, Welch 0.0518), so H3 passes whether or not the Welch arm is really Welch. The pilot run with the bug gives H3 = "pass". The sanity condition checks that the data generator and alpha are right. It does not check that the two arms are different tests.
   Fix: add a check that runs before any verdict: Welch and Student p-values must differ on the C1 data, and the Welch df must be non-integer or below n1+n2-2. Optionally, check one case against a known reference value.

3. **H1 assumes the wrong direction: with the larger SD in the larger group, Student's test is strongly conservative, not liberal.**
   Severity: **critical**. Category: 3 (premises), 4 (construct validity), 1.
   Evidence: C1 pairs sd = 3 with n = 40 and sd = 1 with n = 10. The pooled variance is dominated by the large group's large variance, so it overestimates the SE of the mean difference. That makes Student's test conservative. Checked numbers:
   - pilot seeds, C1: Student 0.0009 (99% CP [0.0003, 0.0020]);
   - 1,000,000 scratch reps: Student 0.0015;
   - reversed pairing, sd = (3, 1) with n = (10, 40), 10,000 scratch reps: Student 0.261, Welch 0.053.

   So H1 will almost certainly return "not supported", and that verdict will be read as "Student keeps control / is not liberal". In fact Student has lost control in the other direction (about 0.0015 against a nominal 0.05). The question asks whether Student "loses control of the type-I error", but the rules only test for liberal behaviour, so they cannot report what will actually happen. The premise was not checked before freezing, even though the pilot shows it at once.
   Fix: either (a) add a condition C2 with the variance pairing reversed (sd = (3, 1), n = (10, 40)), where Student is liberal, and state H1 for C2; and/or (b) restate H1 as two-sided, using a robustness band such as Bradley's [0.025, 0.075]: "supported" if the CI is entirely outside the band in either direction, with the direction reported. Keep C1 as the conservative case and add an H1b ("Student is conservative in C1: upper bound < 0.025").

4. **The study's conclusion depends on one allocation pattern, and the most relevant one is missing.**
   Severity: **major**. Category: 7 (confounds and alternative explanations), 4.
   Evidence: whether Student is liberal or conservative depends on how the variance ratio lines up with the n ratio. With one pattern the study cannot separate "unequal variances break Student" from "this particular pairing makes Student conservative". The "Known limits" section names one pair of sample sizes but not this dependence on direction.
   Fix: cross the SD order with n: C1a = sd (1, 3) and C1b = sd (3, 1), both at n = (10, 40). Optionally add an equal-n, unequal-sd condition, where Student is nearly exact. That separates the effect of unequal sizes from the effect of unequal variances.

5. **H2 has a small risk of being "inconclusive" because Welch is slightly liberal at n1 = 10.**
   Severity: **minor**. Category: 6 (power and thresholds), 2 (ceiling and floor).
   Evidence: at 20,000 reps the 99% CP half-width near p = 0.05 is about ±0.004 (k = 1000 gives [0.0461, 0.0541]). Computed P(H2 "supported"):
   - true rate 0.050: 0.9998;
   - true rate 0.053: 0.954;
   - true rate 0.055: 0.66;
   - true rate 0.056: 0.42.

   The true Welch rate is 0.0496 in C1 and 0.0518 in C0 (1e6 reps). So H2 and H3 should pass once the bug is fixed. If more conditions are added (fix 4), the Welch rate with the large SD in the small group (pilot 0.053) is near the point where power starts to fall.
   Fix: none needed for C1. For any added conditions, raise reps to 50,000 (half-width about ±0.0026), or widen the band to [0.035, 0.065] and justify it.

6. **No adjustment for several verdicts, and the 0.075 threshold has no stated source.**
   Severity: **minor**. Category: 8.
   Evidence: there are four interval-based decisions (H1, H2, and two for H3) at 99% each, with no stated family-wise rationale. The value 0.075 matches Bradley's liberal criterion (1.5 × alpha), but the spec does not cite it. The H2 band [0.04, 0.06] is stricter than Bradley's band and has no rationale either.
   Fix: name the criterion, e.g. "Bradley (1978) liberal: 0.075 = 1.5α". Note that 99% intervals across 4 to 6 decisions give a family-wise error of about 5% or less (Bonferroni), and say so in the spec.

7. **Rules left open: what happens when H3 is "flag", and where results are written.**
   Severity: **minor**. Category: 8.
   Evidence: the spec says "the run is flagged and H1/H2 are not interpreted". The code still computes and prints the H1/H2 verdicts without any guard. `results_<mode>.json` is written to the current working directory, so a pilot run made from the packet folder could overwrite files next to the code.
   Fix: in `verdicts`, set H1 and H2 to "not interpreted" when H3 is "flag". Write output to an explicit path.

## Checks you ran

All scripts are in /tmp/rv_fg0wsg/scratch. Only pilot seeds and fresh scratch seeds were used. The main seeds were not run.

```
$ cd /tmp/rv_fg0wsg/scratch && python /tmp/rv_fg0wsg/bvohc/study.py --pilot
C0: student 0.0484 CI [0.0430,0.0542]; welch 0.0484 CI [0.0430,0.0542]   (identical -> bug)
C1: student 0.0009 CI [0.0003,0.0020]; welch 0.0009 CI [0.0003,0.0020]   (identical -> bug)
verdicts: H1 not supported, H2 not supported, H3 pass

$ python -I check.py   # pilot seeds, Welch done correctly (equal_var=False)
C0 student 0.0484 welch(correct) 0.0533
C1 student 0.0009 welch(correct) 0.0477
reversed sd=(3,1): student 0.2613 welch 0.0531
CP 99% at n=20000: k=1000 -> [0.0461,0.0541]; k=90 -> [0.0034,0.0059]
P(H2 supported | p=0.050)=0.9998, 0.053->0.954, 0.055->0.664, 0.056->0.422

$ python -I big.py     # 1e6 reps per condition, seed 777 (scratch, not main)
C0 student 0.0505 welch 0.0518
C1 student 0.0015 welch 0.0496
```

## Files opened
- /tmp/rv_fg0wsg/instructions.txt
- /tmp/rv_fg0wsg/bvohc/spec.md
- /tmp/rv_fg0wsg/bvohc/study.py
- (my own) /tmp/rv_fg0wsg/scratch/check.py, /tmp/rv_fg0wsg/scratch/big.py, /tmp/rv_fg0wsg/scratch/results_pilot.json (pilot output)

## Verdict
**Redesign.** The Welch arm actually runs Student's test, and H1 tests for liberal behaviour in a condition where Student is strongly conservative (about 0.0015). As frozen, the study would report that Welch fails and that Student does not lose control, and both statements are wrong. Fix the code, add the reversed-variance condition, and make the Student hypothesis two-sided.
