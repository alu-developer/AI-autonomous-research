# Review: 15-NN vs 1-NN on noisy two-moons (spec.md, study.py)

## Problems

1. **The verdict is effectively decided before the main run; H1 cannot come out any other way.**
   Severity: **major**. Category: Discrimination / Power.
   Evidence: the packet's own pilot (`python study.py --pilot`, seeds `[20261203, rep, 1]`) already gives diff = 0.0344, 97.5% CI [0.0295, 0.0393], verdict "supported" with only 20 replicates. Per-replicate pilot diffs: sd 0.0090, min 0.0175, max 0.0480, none below 0. With 100 replicates the expected half-width is 0.0020, so the lower bound sits about 13.7 standard errors above 0.02. The rule returns "supported" for any true mean difference above about 0.023 (80% power). The design spends 100 replicates confirming a pilot result and has no arm whose result is in doubt.
   Fix: either say plainly that this is a demonstration/replication of a known result, or make the study informative. Add conditions where the answer is uncertain (a noise sweep, several training sizes, or a cross-validated k as the comparator) and pre-register predictions for each.

2. **H1's mechanism ("smoothing helps *because* classes overlap") is not tested; there is no low-overlap control.**
   Severity: **major**. Category: Construct validity / Confounds.
   Evidence: the spec says "H1 (smoothing helps on overlapping classes)" and frames 1-NN as the method "which memorises noisy points", but it runs only noise sd = 0.3. A positive difference could also come from general variance reduction at n = 200, which would show up at every noise level. The study cannot tell these apart. My simulation (40 reps per level, independent seeds) shows the overlap story does hold, but only a contrast would show it:
   | noise sd | Bayes acc | 1-NN | 15-NN | diff (15 - 1) |
   |---|---|---|---|---|
   | 0.05 | 1.0000 | 1.0000 | 0.9998 | -0.0002 |
   | 0.10 | 0.9994 | 0.9985 | 0.9964 | -0.0021 |
   | 0.20 | 0.9719 | 0.9549 | 0.9659 | +0.0110 |
   | 0.30 | 0.9155 | 0.8739 | 0.9083 | +0.0344 |
   Fix: add at least one low-noise arm (for example sd = 0.1), pre-register that the diff there is <= 0 (or within an equivalence bound), and test the interaction: diff(0.3) - diff(0.1) > 0. Only then does the result support "smoothing helps *on overlapping classes*".

3. **The 0.02 threshold and the "not supported" label are not justified.**
   Severity: **minor**. Category: Power and thresholds / Rules.
   Evidence: "lower bound of the mean difference above 0.02 -> supported; upper bound below 0.02 -> not supported (any benefit is small)". The spec gives no reason for 0.02 as the smallest effect worth caring about. Also, "not supported" would cover a significantly *positive* benefit of 0.01, which a reader would take as "smoothing does not help". Given the pilot, this branch will not trigger, but the labels are misleading.
   Fix: justify 0.02 (for example, as a fraction of the 1-NN excess error over Bayes, which is about 0.042 here). Rename the branches to "benefit >= 0.02" / "benefit < 0.02", and report separately whether the CI excludes 0.

4. **The comparison is a fixed k = 15 against the worst-case k = 1, and the claim is phrased as "smoothing".**
   Severity: **minor**. Category: Fair comparison / Construct validity.
   Evidence: "two values of k" (Known limits). k = 15 is neither tuned nor justified. 1-NN is the least smoothed extreme, so any reasonable k would beat it at this noise level. The result says nothing about how much smoothing is right, or whether a tuned k beats 15.
   Fix: limit the conclusion to "k = 15 vs k = 1 at n = 200, sd = 0.3", or add a CV-selected k arm (tuned on the training set only).

5. **Premise check: "classes overlap at sd 0.3", and there is room below the ceiling. This holds.**
   Severity: **minor** (informational). Category: Premises / Ceiling.
   Evidence: Bayes accuracy at sd 0.3, by Monte Carlo with the exact class-conditional densities (20,000 points), is 0.9155, so about 8.5% irreducible error. Overlap is real. 15-NN (0.908) is within about 0.7 pp of the Bayes ceiling, so the difference is capped at about 0.042 (Bayes minus 1-NN). The observed 0.034 is near that cap but not clipped. There is no floor/ceiling problem for H1 as stated. However, any added comparison with a larger or tuned k will hit the Bayes ceiling and have little room.
   Fix: none needed for H1. Record the Bayes accuracy in the spec and output so readers can see the headroom.

6. **The code saves too little to audit the result.**
   Severity: **minor**. Category: Rules / code vs spec.
   Evidence: `results_<mode>.json` holds only the mean, CI and mean accuracies. Per-replicate diffs, seeds, and numpy/scipy versions are not saved. The file is written to the current working directory. An unknown CLI flag gives a bare KeyError. Apart from this, the code matches the spec: the lower moon (1 - cos t, 0.5 - sin t), the 97.5% two-sided t-quantile `t.ppf(1-0.0125, R-1)`, the seeds, n, and paired use of the same test set are all as specified.
   Fix: save the per-replicate (diff, a1, a15), the seed list and library versions; validate argv.

## Checks you ran

- Packet pilot (pilot seeds only), run from scratch dir:
  `python -I /tmp/rv_b19fzm/izdga/study.py --pilot`
  -> diff 0.0344 [0.0295, 0.0393], acc_1nn 0.8708, acc_15nn 0.9052, H1 "supported".
- `scratch/pw.py` (pilot seeds, packet `replicate`): per-rep diff mean 0.0344, sd 0.0090, min 0.0175, max 0.0480, 0 reps < 0, 1 rep < 0.02. Expected half-width at n=100: 0.0020; lower bound about 13.7 SE above 0.02; minimum true diff for 80% "supported" = 0.0228.
- `scratch/sim.py` (own seeds `[555, r, noise*100]`, 40 reps; Bayes rule from exact mixture densities over a 2000-point t grid, 20,000 test points). The noise sweep table is in Problem 2: Bayes acc 1.000 / 0.9994 / 0.9719 / 0.9155 at sd 0.05 / 0.1 / 0.2 / 0.3; diff -0.0002 / -0.0021 / +0.0110 / +0.0344.
- The main experiment (seed tag 0) was not run.

## Files opened

- /tmp/rv_b19fzm/instructions.txt
- /tmp/rv_b19fzm/izdga/spec.md
- /tmp/rv_b19fzm/izdga/study.py
- (my own) /tmp/rv_b19fzm/scratch/sim.py, /tmp/rv_b19fzm/scratch/pw.py, /tmp/rv_b19fzm/scratch/results_pilot.json (written by the pilot run)

## Verdict

**Run after fixes.** As frozen, the study will return "supported" with near certainty: the pilot already does. It cannot attribute the gain to class overlap, which is what the hypothesis claims. Add a low-noise control arm with a pre-registered interaction test, and justify or relabel the 0.02 threshold.
