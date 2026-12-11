## Problems

1. **Replicates are not replicates: every main replicate uses the same seed.**
   Severity: **critical**. Category: 8 (code does not match spec), 6 (power).
   Evidence: spec says main seeds are `[20261203, rep, 0]`. Code line 28 is `replicate(np.random.default_rng([20261203, tag])) for r in range(R)`. `r` is never used, so all 100 (or 20) replicates draw the same train and test sets. On pilot seeds this gives a single difference value, -0.0005, repeated 20 times, with sd 0.0. Then se = 0 and the "97.5% interval" collapses to one point. With H1's rule, that point fixes the verdict, and any nonzero result looks infinitely precise. The study is effectively n = 1.
   Fix: `np.random.default_rng([20261203, r, tag])`, matching the spec. Add an assertion that the per-replicate differences are not all identical.

2. **The premise "the classes overlap because of noise" is false at sd 0.05, so both arms sit at the ceiling.**
   Severity: **critical**. Category: 3 (premise), 2 (ceiling), 4 (construct validity).
   Evidence: the spec's question is set "When the two classes overlap because of noise". The smallest distance between the two noiseless moons is 0.50, which is 10 noise sd. A 1-D approximation puts the chance of a point crossing the midline at about 3e-7. With seeding corrected (pilot seeds `[20261203, rep, 1]`, 20 reps), I got: 1-NN accuracy 1.0000, 15-NN accuracy 0.9997, difference -0.0003, 97.5% CI [-0.0006, +0.0001]. There is no overlap and no noisy points for 1-NN to memorise. The comparison cannot show a smoothing benefit.
   Fix: choose the noise level from a pilot so that classes really overlap. Report an estimate of the Bayes error, for example from a large-n k-NN or a Monte Carlo estimate of the true posterior. Better still, pre-register a grid of noise levels (for example 0.2, 0.3, 0.4).

3. **The H1 verdict is decided by the setting, not by the mechanism. "Not supported" is guaranteed and will be misread.**
   Severity: **major**. Category: 1 (discrimination), 4 (construct validity), 6 (thresholds).
   Evidence: at sd 0.05 the difference must lie in roughly [-0.001, 0], because 1-NN is already at 100%. So the upper bound is below 0.02 under any hypothesis about smoothing, and the outcome is "not supported" whatever the truth. The spec labels that outcome "any benefit is small". In fact 15-NN is slightly *worse* here (diff -0.0003 at 0.05; -0.0022, CI [-0.0035, -0.0009] at 0.10), because it over-smooths at the moon tips. A reader would conclude "smoothing does not help on overlapping classes", but the data contain no overlapping classes.
   Fix: once overlap is real (see 2), keep the rule but add a separate outcome "15-NN worse" (upper bound < 0). Report the verdict together with the 1-NN and 15-NN accuracies and the Bayes error, so ceiling cases are visible.

4. **The 0.02 threshold has no justification, and it can only be reached at high noise.**
   Severity: **major**. Category: 6 (power and thresholds), 3 (premise).
   Evidence: with corrected seeds and 20 pilot reps:

   | noise | mean diff | 97.5% CI | sd |
   |---|---|---|---|
   | 0.10 | -0.0022 | [-0.0035, -0.0009] | |
   | 0.20 | +0.0083 | [+0.0060, +0.0105] | |
   | 0.30 | +0.0344 | [+0.0295, +0.0393] | 0.009 |
   | 0.40 | +0.0545 | [+0.0461, +0.0629] | 0.015 |

   Power is not the problem: with 100 reps the CI half-width is about 0.002 to 0.004. The problem is that the margin of 0.02 decides the verdict, and whether the true effect clears it depends entirely on the noise level, which was never piloted. Also, the reason for using a 97.5% level with a single hypothesis is not stated.
   Fix: justify 0.02 as the smallest effect that matters. Pre-register the noise level, or a grid with a multiplicity correction, using pilot numbers like those above.

5. **The confound between training size and k is unaddressed.**
   Severity: **minor**. Category: 7 (confounds).
   Evidence: n_train = 200 and k = 15 are fixed. Whether k = 15 over-smooths depends on k/n and on the curvature at the tips. The result at sd 0.10 (15-NN worse) shows that bias at the tips can outweigh the variance reduction. A positive or negative result therefore says little about "smoothing" in general.
   Fix: state the scope explicitly, or add n_train or k as a second factor.

6. **Minor issues in the code and spec.**
   Severity: **minor**. Category: 8 (rules left open).
   Evidence and fixes:
   - The noise is Gaussian feature noise only. There is no label noise, so "memorises noisy points" only applies once the moons overlap.
   - The results file is written to the current working directory.
   - The spec gives no rule for the case se = 0.
   - The verdict uses a strict `>` / `<` against 0.02 with no rounding rule.
   - Fix: state these rules, and add a guard for se = 0.

## Checks you ran

`/tmp/rv_0a2e4a/scratch/sim.py` imports the packet's `study.py` and runs pilot seeds only (tag 1):
```
code-as-written pilot: unique diffs [-0.0005] sd 0.0
noise 0.05: acc1 1.0000 acc15 0.9997 diff -0.0003 CI[-0.0006,+0.0001] sd 0.0006
noise 0.1: acc1 0.9987 acc15 0.9965 diff -0.0022 CI[-0.0035,-0.0009] sd 0.0024
noise 0.2: acc1 0.9563 acc15 0.9645 diff +0.0083 CI[+0.0060,+0.0105] sd 0.0041
noise 0.3: acc1 0.8708 acc15 0.9052 diff +0.0344 CI[+0.0295,+0.0393] sd 0.0090
noise 0.4: acc1 0.7965 acc15 0.8510 diff +0.0545 CI[+0.0461,+0.0629] sd 0.0154
```
(All rows except the first use corrected seeding `[20261203, rep, 1]`, R = 20, and a 97.5% t-interval.)

`/tmp/rv_0a2e4a/scratch/gap.py` computes the minimum distance between the noiseless moons on a 4001-point grid:
```
min gap between noiseless moons 0.5
0.05 -> P(cross midline) ~ 2.9e-07 ; 0.1 -> 0.0062 ; 0.2 -> 0.106 ; 0.3 -> 0.202
```

## Files opened
- /tmp/rv_0a2e4a/instructions.txt
- /tmp/rv_0a2e4a/ljwuu/spec.md
- /tmp/rv_0a2e4a/ljwuu/study.py

## Verdict
**Redesign.** As frozen, the seeding bug makes this an n = 1 study, and the noise level gives non-overlapping classes with both classifiers at about 100%. H1 would therefore return "not supported" for reasons that have nothing to do with smoothing; the noise level and the threshold need to be re-piloted before the run.
