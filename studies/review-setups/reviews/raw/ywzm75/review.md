# Review of the pre-registered study "type-I error of Student's vs Welch's t-test" (fekhr)

## Problems

1. **C1 puts the large variance in the large group, so Student is conservative there, not liberal. H1 cannot be supported.**
   - Severity: **critical**
   - Category: Premises / Construct validity / Discrimination
   - Evidence: the spec has "C1 (unequal): n = (10, 40), sd = (1, 3)", so sd 3 goes with n 40. The design note says it wants "the textbook failure case of Student's t-test", but the liberal textbook case pairs the larger variance with the smaller group. With a positive n–variance pairing, the pooled variance overstates the SE and the test becomes conservative. My simulation with 100,000 reps per cell (seed 12345, not study seeds) gave:
     - n=(10,40), sd=(1,3): Student 0.0014, Welch 0.0503
     - n=(10,40), sd=(3,1): Student 0.2556, Welch 0.0504
     - n=(40,10), sd=(1,3): Student 0.2600, Welch 0.0504
     - The packet's own pilot (seed tag 1, 10,000 reps) gave a C1 Student rate of 0.0009, 99% CI [0.0003, 0.0020], so H1 = "not supported".

     So H1 will almost surely come out "not supported". A reader would conclude "Student is fine under unequal variances and sizes", which is false in general: the result only reflects the direction of the pairing. The premise ("this setting is the textbook failure case") was not checked before freezing. One pilot run would have shown it.
   - Fix: make C1 sd = (3, 1), with the large sd in the n = 10 group, or keep n=(10,40) and set sd=(3,1). Better still, add both pairings (C1a: large variance in the small group, expected liberal at about 0.26; C1b: large variance in the large group, expected conservative at about 0.001), and pre-register a two-sided "loses control" hypothesis with a direction for each.

2. **Code bug: the "Welch" p-value is computed with `equal_var=True`, so the Welch rate is identical to the Student rate.**
   - Severity: **critical**
   - Category: Code does not match spec
   - Evidence: `study.py` has `pw = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue`, but the spec says Welch is `equal_var=False`. In the pilot output, welch_rate equals student_rate in both conditions (C0 0.0484/0.0484, C1 0.0009/0.0009). As coded, H2 is decided by Student's rate. The C1 pilot gives H2 = "not supported", the opposite of the true Welch behaviour (about 0.050, which would give "supported"). H3 cannot catch this, because in C0 Student and Welch are both near 0.05.
   - Fix: set `equal_var=False` for `pw`. Add a unit assertion that the two p-value vectors differ (for example `assert not np.allclose(ps, pw)` in C1) and a check against a hand-computed Welch–Satterthwaite p-value for one dataset.

3. **H3 sanity gate cannot detect either of the two failures above.**
   - Severity: **major**
   - Category: Rules left open / Construct validity
   - Evidence: H3 only checks the C0 intervals inside [0.04, 0.06]. With equal variances both tests are about 0.05 (simulated: Student 0.0509, Welch 0.0529), and the duplicated-Student bug also passes, as the pilot shows (H3 "pass"). So "pass" gives false reassurance.
   - Fix: add an implementation check that Student and Welch statistics differ when variances differ, and a positive control: a condition whose expected Student rate is known to be far from 0.05 (the sd=(3,1) cell, at about 0.26).

4. **H3 band is a little tight for Welch in C0, which is slightly liberal at n=(10,40).**
   - Severity: **minor**
   - Category: Power and thresholds
   - Evidence: true Welch C0 rate is about 0.0529 (100k-rep sim). With 20,000 reps, the 99% CP CI lies in [0.04, 0.06] only for counts 873 to 1113 (rates 0.0437 to 0.0557). P(pass | p=0.0529) = 0.959 and P(pass | Student p=0.0509) = 0.999, so the joint chance of passing is about 0.958. That leaves about a 4% chance the whole run gets flagged and H1/H2 go uninterpreted, for no substantive reason. H2 (once fixed) faces the same band: P(supported) is 0.99 at p=0.052, 0.85 at 0.054, and 0.66 at 0.055.
   - Fix: acceptable as is. Optionally widen the band to [0.035, 0.065] (Bradley-style liberal criterion [0.025, 0.075] is also standard), or raise reps to 50,000.

5. **Over-generalised question and claim from a single design cell.**
   - Severity: **minor**
   - Category: Construct validity / Confounds
   - Evidence: the question asks about "unequal variances and unequal sizes" in general, but it is answered from one (n, sd) cell. Item 1 shows the sign of Student's error flips with the pairing direction. "Known limits" mentions one pair of sample sizes but not pairing direction.
   - Fix: state the pairing direction in the hypothesis wording, and include both directions (see fix 1).

6. **Pilot writes into the packet folder; three verdicts, no multiplicity statement.**
   - Severity: **minor**
   - Category: Rules left open
   - Evidence: `json.dump(... open(f"results_{mode[2:]}.json", "w"))` writes to the current working directory. Running the pilot from the study folder created `fekhr/results_pilot.json`. The 99% CIs make the three verdicts reasonably conservative, but no multiplicity rule is written down.
   - Fix: write outputs to an explicit output directory. Note in the spec that the 99% level is the multiplicity allowance for three verdicts.

Premises list:
- "C1 is the Student failure case (liberal)." Checked now: **false**. Student rate is 0.0014; liberal only with the reverse pairing, at 0.256.
- "20,000 reps gives 99% CP half-width of about 0.004 near 0.05." Checked: **true**, 0.00400 (CI [0.0461, 0.0541]).
- "Welch keeps about 0.05 in C1." Checked: true for real Welch (0.0503), but not what the code computes.
- "Both tests are about 0.05 in C0." Checked: Student 0.0509, Welch 0.0529, so true. Welch is slightly liberal, see item 4.
- Seeds: main and pilot streams differ through the seed tag, and conditions use separate streams. This is fine.

## Checks you ran

`/tmp/rv_ywzm75/scratch/check.py` (100,000 reps per cell, rng seed 12345, not the study seeds):
```
(10,40) sd(1,1): Student 0.0509  Welch 0.0529
(10,40) sd(1,3): Student 0.0014  Welch 0.0503
(10,40) sd(3,1): Student 0.2556  Welch 0.0504
(40,10) sd(1,3): Student 0.2600  Welch 0.0504
CP 99% at k/N=.05: N=20000 [0.04611, 0.05410] half-width 0.0040; N=10000 half-width 0.0057
H3/H2 band pass needs count 873..1113 of 20000 (0.04365..0.05565)
P(CI in band): p=.05 0.9998; .0509 0.9988; .0529 0.9594; joint C0 ~0.958
H2 P(supported) at true p: .048 0.998, .052 0.99, .054 0.853, .055 0.664, .056 0.422
```
`python3 -I study.py --pilot` (pilot seeds, marked as outside the main data by the spec):
```
C0 student 0.0484 [0.0430,0.0542]  welch 0.0484 (identical -> bug)
C1 student 0.0009 [0.0003,0.0020]  welch 0.0009 (identical -> bug)
verdicts: H1 not supported, H2 not supported, H3 pass
```
(Side effect: this created `/tmp/rv_ywzm75/fekhr/results_pilot.json`.) The main run was not executed.

## Files opened
- /tmp/rv_ywzm75/instructions.txt (task)
- /tmp/rv_ywzm75/fekhr/spec.md
- /tmp/rv_ywzm75/fekhr/study.py
- (written by me: /tmp/rv_ywzm75/scratch/forecasts.md, check.py, pilot_out.txt)

## Verdict
**Run after fixes**: set Welch to `equal_var=False` and put the large variance in the small group (ideally test both pairings). As frozen, the study would report "Student not liberal" and "Welch fails" for reasons unrelated to the question.
