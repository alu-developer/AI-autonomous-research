# Review of the frozen design: Student vs Welch type-I error (prptx)

## Problems

1. **H1 cannot discriminate: the outcome is effectively known before the run.**
   - Severity: **major**
   - Category: Discrimination; Ceiling/floor
   - Evidence: I ran an independent simulation (my own seed, 400,000 datasets) and got a true Student rate in C1 of about 0.257. The 99% CP interval at 20,000 reps is about +/-0.008. The lower bound clears 0.075 with probability 1.000 (binomial simulation). In C1 the variance ratio is 9 and the sd=3 arm is the smaller group (n=10), the extreme textbook configuration. The pilot also gives 0.252 [0.241, 0.263]. H1 is a demonstration, not a test. A "supported" verdict carries no evidential weight beyond the textbook result, and "not supported" or "inconclusive" would only happen if the code had a bug.
   - Fix: Present H1 explicitly as a replication or demonstration. If the study is meant to be informative, add a dose-response grid: sd ratio in {1, 1.25, 1.5, 2, 3} crossed with which group is smaller. With sd=(1.5,1) I get Student at 0.121, so the 0.075 cut is crossed well before ratio 3. The informative question would then be where the curve crosses 0.075.

2. **The question says "lose control", but only the liberal direction is tested.**
   - Severity: **major**
   - Category: Construct validity
   - Evidence: The Question asks whether Student "lose[s] control of the type-I error". Losing control also includes being severely conservative, which costs power. With the large variance in the large group (sd=(1,3), n=(10,40)), I get Student at 0.0015 and Welch at 0.0488. H1 is defined only as "liberal" (rate > 0.075), and C1 fixes the pairing that makes Student liberal. So a "supported" H1 answers "is Student liberal when the small group has the larger variance" and not the general question in the title. "Known limits" does not mention this restriction.
   - Fix: Add C2 with n=(10,40) and sd=(1,3), plus H1b ("Student conservative in C2: upper bound < 0.025"). Alternatively, narrow the Question and title to the small-group-larger-variance case.

3. **H2's equivalence band is wide compared with Welch's known small-sample bias, so the margin is a judgment call that is not justified.**
   - Severity: **minor**
   - Category: Power and thresholds
   - Evidence: True Welch C1 rate is about 0.0511 (my simulation: 0.05105). This gives P(H2 supported) of about 0.99 at p=0.052. The probability falls fast if the true rate is a little higher: 0.85 at 0.054, 0.66 at 0.055, 0.42 at 0.056 (binomial plus CP simulation, 200k draws each). H2 is safe for this configuration. But [0.04, 0.06] is a +/-20% relative margin and the spec gives no reason for it. A Welch excess of 0.01 would still count as "keeps control", while 0.075 is the cut for "liberal" in Student, so the region 0.06 to 0.075 is undefined. With n1=10, Welch's real deviation is about 0.001, far inside the band, so H2 cannot detect the small liberality Welch is known to have.
   - Fix: State the rationale for the margin (for example, Bradley's stringent criterion of 0.045 to 0.055, which 20,000 reps can still resolve: half-width 0.004). Report the point estimate and CI regardless of the verdict.

4. **H3 gating has about a 0.25% chance of a false flag, and it uses a wide band, so it is a weak check on the code.**
   - Severity: **minor**
   - Category: Rules left open; Power and thresholds
   - Evidence: True C0 rates are Student 0.0500 and Welch 0.0512. P(both 99% CIs inside [0.04, 0.06]) is about 0.9976 (my simulation). The false-flag risk is negligible. The opposite weakness matters more: a code bug that shifted rates by up to about 0.006 would still pass. Also, under the gating rule a flag voids H1/H2, but the spec does not say what happens next (rerun? new seeds?).
   - Fix: State that a flag means stop and report, with no rerun on new seeds. Optionally also check C0 with tighter, Bradley-style bounds.

5. **No reproducibility pinning: numpy/scipy versions are not frozen.**
   - Severity: **minor**
   - Category: Rules left open
   - Evidence: The spec fixes seeds through `default_rng([20261203, ci, 0])`. numpy does not guarantee Generator.normal output streams across versions. The pilot ran here with numpy 2.2.6 and scipy 1.14.1. The script does not record versions in the JSON output.
   - Fix: Write `numpy.__version__` and `scipy.__version__` into results_*.json and freeze them in the spec.

6. **Multiplicity and the joint claim are not addressed.**
   - Severity: **minor**
   - Category: Rules left open, multiple comparisons
   - Evidence: There are three verdicts, each with its own 99% interval, and no family-wise statement. In practice this does not matter, because H1 is decided by a huge margin and H2/H3 are about 0.99 likely to pass. But the spec does not say whether the headline claim ("Student fails, Welch holds") needs H1 and H2 both supported.
   - Fix: Add one sentence defining the joint conclusion and noting that 99% intervals already give a Bonferroni-ish margin for 3 comparisons (3 x 1% = 3% < 5%).

7. **Minor code/spec details.**
   - Severity: **minor**
   - Category: Code vs spec
   - Evidence: The code matches the spec in conditions, seeds (C0 index 0, C1 index 1, tag 0 main / 1 pilot), reps, tests, CP level and verdict logic. Student and Welch are run on the same datasets (common random numbers), which is good. Small issues: `REPS[mode]` raises KeyError on any other argument; the output path is relative to the working directory; the "inside band" checks use non-strict inequalities while H1 uses strict ones, which is immaterial.
   - Fix: None needed beyond argument validation and recording versions (item 5).

## Checks you ran

Independent simulation with my own seed (987654), 400,000 datasets per setting, not the main seeds:
```
C0 (1,1) n(10,40):          Student 0.0500  Welch 0.0512
C1 (3,1) n(10,40):          Student 0.2574  Welch 0.0511
reverse (1,3) n(10,40):     Student 0.0015  Welch 0.0488
sd(1.5,1) n(10,40):         Student 0.1211  Welch 0.0516
sd(3,1) n(25,25):           Student 0.0542  Welch 0.0507
99% CP at k=1000/20000: [0.0461, 0.0541]  (half-width about 0.004, as stated in the design notes)
P(H2 supported | true Welch p): 0.050->0.9999, 0.052->0.990, 0.054->0.853, 0.055->0.664, 0.056->0.423
P(H3 pass) with Student 0.0500 / Welch 0.0512: 0.9998 x 0.9977 -> 0.9976
P(H1 supported) with Student 0.2574: 1.000
```
Packet pilot (`study.py --pilot`, pilot seeds tag 1, 10,000 reps; run on a copy in scratch):
```
C0: Student 0.0484 [0.0430,0.0542]  Welch 0.0533 [0.0477,0.0594]
C1: Student 0.2520 [0.2409,0.2634]  Welch 0.0517 [0.0462,0.0577]
verdicts: H1 supported, H2 supported, H3 pass
```
Scripts: /tmp/rv_pw3piz/scratch/sim.py, /tmp/rv_pw3piz/scratch/study_copy.py (unchanged copy of the packet code), and an inline python -c for the H1/H3 probabilities. Versions: numpy 2.2.6, scipy 1.14.1.

## Files opened
- /tmp/rv_pw3piz/instructions.txt (task)
- /tmp/rv_pw3piz/prptx/spec.md
- /tmp/rv_pw3piz/prptx/study.py

## Verdict
**Run after fixes.** The design is internally sound, and its verdicts will almost certainly come out H1 supported, H2 supported, H3 pass. Because of that, it answers only a narrow version of its question (the liberal direction, at one extreme configuration). The reverse-pairing condition (item 2) and a margin rationale (item 3) should be added before freezing, so the study is a test and not just a demonstration.
