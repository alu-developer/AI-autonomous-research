## Problems

1. **Welch's test is not run: `study.py` calls Student's test twice** — severity **critical** — category 8 (code does not match spec).
   Evidence: study.py line 20 is `pw = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue`. The spec requires `equal_var=False` for Welch. The pilot confirms it: `welch_rate` equals `student_rate` in both conditions (C0 0.0484/0.0484, C1 0.0009/0.0009). H2 and the Welch half of H3 are therefore computed on Student's p-values. As written, H2 comes out "not supported" because Student is very conservative in C1, which has nothing to do with Welch.
   Fix: set `equal_var=False` on line 20. Add an assertion that the two p-value arrays differ. Re-pilot before freezing.

2. **H1's premise is backwards: Student is conservative, not liberal, with these settings** — severity **critical** — category 3 (premises) and 1 (discrimination).
   Evidence: the smaller group (n=10) has the smaller sd (1) and the larger group (n=40) has sd=3. The pooled variance is dominated by the large, high-variance group. It estimates about 0.94 for the SE², while the true variance of the mean difference is 1/10 + 9/40 = 0.325. This overestimates the SE and gives a conservative test. Simulation with 200,000 reps: Student rejects 0.00134 in C1 (sd 1,3). The pilot with the packet's seeds gives 0.0009. Liberality, about 0.255, appears only when the larger-variance group is the smaller one, i.e. sd=(3,1) with n=(10,40). The H1 threshold of 0.075 is unreachable here. H1 is certain to be "not supported", so the verdict rule cannot discriminate and the premise was evidently never checked. The question ("does Student lose control") is answered "yes, but in the conservative direction", and the rules cannot express that.
   Fix: either swap the pairing (sd=(3,1) with n=(10,40)) or add it as a second condition C2, or restate H1 as "Student's rate deviates from 5%" with two-sided bounds. Prefer including both pairings. Run the pilot first.

3. **Verdict rules are one-sided and miss the actual finding** — major — category 4 (construct validity).
   Evidence: H1 only tests for liberal inflation (>0.075). Student at 0.1% is a severe loss of control (power loss) that gets reported only as "not supported", which could be misread as "Student is fine". The README-level question says "lose control", not "inflate".
   Fix: report direction explicitly and use verdict categories "liberal", "conservative", "controlled".

4. **H3 tolerance band [0.04, 0.06] is tight relative to Welch's finite-sample behaviour, but feasible** — minor — category 6 (power/thresholds).
   Evidence: at 20,000 reps the 99% CP half-width at p=0.05 is about 0.004, giving [0.046,0.054] when the truth is 0.05. Welch at C0 with n=(10,40) is 0.0518 (200k reps), so it fits. Student at C0 is 0.0503. The band passes with margin about 0.006 to the upper bound. No problem now, but a half-width of 0.004 means any true rate above about 0.056 is rejected. The same band is not enough to detect modest Welch departures, and "inside the band" is not equivalence to 5%.
   Fix: state the band as a tolerance, not a claim of exact control. Optionally raise reps to 100,000.

5. **Welch H2 result in C1 is plausible but only one configuration** — minor — category 7 (confounds).
   Evidence: Welch C1 = 0.0491 (200k reps), inside the band with margin about 0.007 on the lower end after CI width. The setting is a single (n, sd) pair, so the conclusion "Welch keeps control" is narrow. The adverse pairing (3,1) gives Welch 0.0507 also fine.
   Fix: add the (3,1) condition and perhaps a smaller n pair, to avoid overgeneralising.

6. **No guard against silent code/spec mismatch** — minor — category 8.
   Evidence: nothing checks that the two tests are different or that C0 Student and Welch rates are sensible before verdicts are computed. `verdicts` also uses `>=`/`<=` on band edges, while the spec says "inside"; harmless.
   Fix: add the assertion from item 1 and a unit test of both functions against a hand-computed Welch statistic.

## Checks you ran

```
python3 chk.py   # 200,000 reps, own seed, n=(10,40)
(1, 1) Student 0.0503
(1, 1) Welch 0.05184
(1, 3) Student 0.00134
(1, 3) Welch 0.049125
(3, 1) Student 0.255
(3, 1) Welch 0.050675

python3 study.py --pilot   # copy of the packet code, pilot seeds only, 10,000 reps
C0 student_rate 0.0484, welch_rate 0.0484   (identical: bug)
C1 student_rate 0.0009, welch_rate 0.0009
H1 not supported, H2 not supported, H3 pass

grep -n equal_var study.py  -> lines 19 and 20 both equal_var=True
```
Analytic check: true Var(diff) = 1/10+9/40 = 0.325; pooled estimate = ((9*1+39*9)/48)*(1/10+1/40) = 0.9375.

## Files opened
- /tmp/rv_pa0yow/instructions.txt
- /tmp/rv_pa0yow/rpors/spec.md
- /tmp/rv_pa0yow/rpors/study.py

## Verdict
**Redesign** (small): the Welch test is not implemented, and H1 rests on a reversed premise, so with the sd/n pairing as frozen it cannot return "supported". Fix line 20 and swap or add the pairing (sd=(3,1)), then re-pilot.
