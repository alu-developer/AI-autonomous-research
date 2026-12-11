# Review: 15-NN vs 1-NN on noisy two-moons (pre-registered design)

## Problems

1. **H1 cannot attribute the benefit to class overlap. There is one noise level and no negative control.**
   Severity: **major**. Category: construct validity / confounds.
   Evidence: H1 is named "smoothing helps on overlapping classes", and the Question says 1-NN "memorises noisy points". The design fixes noise at sd 0.3 and has no low-overlap arm, so a positive difference could also come from generic variance reduction at n = 200 that has nothing to do with label overlap. My simulation (40 reps per cell, non-main seeds) shows that the mechanism is real but depends heavily on the noise level. The mean of acc15 - acc1 was -0.0001 at noise 0.0, -0.0024 at 0.1, 0.0083 at 0.2, 0.0298 at 0.3 and 0.0503 at 0.4. At noise 0.2 the frozen rule would return "not supported". So the verdict mostly reflects the choice of sd = 0.3, and the frozen design cannot show the "because of overlap" part of the claim.
   Fix: add pre-registered arms at noise 0.1 (low overlap, where I predict no benefit) and 0.3, or more levels, and state H1 as an interaction: the benefit at 0.3 exceeds the benefit at 0.1 by more than 0.02. Alternatively, rename H1 to the literal claim ("at noise 0.3, n = 200, 15-NN beats 1-NN by >0.02") and drop the mechanism wording.

2. **The outcome is close to certain before running. The test has almost no discrimination at this setting.**
   Severity: **minor** (the question is answerable, but the pre-registration adds little information). Category: discrimination / power.
   Evidence: in the pilot (`--pilot`, 20 reps) the diff was 0.0344 with 97.5% CI [0.0295, 0.0393], so the verdict was already "supported". In the simulation the per-replicate SD of the difference is 0.0134. With R = 100, q = 2.276 and the CI half-width is 0.0030. "Supported" needs a true mean > ~0.023. The true mean is about 0.030-0.034, which puts P(supported) above 0.9999. It falls to ~0.93 only if the true mean were 0.025.
   Fix: none is needed for validity. If the study is meant to learn something, spend the budget on the noise × n grid (problem 1) instead of on 100 replicates of one cell.

3. **The 0.02 threshold is not justified against the room actually available.**
   Severity: **minor**. Category: ceiling / thresholds.
   Evidence: Bayes accuracy at noise 0.3 is 0.915 (Monte Carlo with the exact class densities, 20k points). 1-NN gets ~0.877, so the largest possible gain is ~0.038 and the 0.02 cut is over half of it. This is not a ceiling problem today: 15-NN reaches 0.907, which closes ~80% of the gap. But at lower noise the ceiling (Bayes 0.972 at 0.2, ~1.0 at 0.1) makes a 0.02 benefit impossible by construction. That matters if problem 1's fix adds those arms. In that case express the benefit relative to the Bayes gap, or state the cut per arm.
   Fix: report Bayes accuracy in the spec, and justify 0.02, for example as "at least half of 1-NN's excess error".

4. **The "not supported" label is wrong when the effect is positive but below 0.02.**
   Severity: **minor**. Category: rules / construct.
   Evidence: rule: "upper bound below 0.02 -> not supported (any benefit is small)". A CI such as [0.008, 0.015] would show that smoothing helps, but the result would be labelled "not supported" for "smoothing helps".
   Fix: name the three outcomes "benefit ≥ 0.02 / benefit < 0.02 / inconclusive", and also report whether the CI excludes 0.

5. **The single k = 15 is chosen without justification. The comparator is fine, but the claim is about "smoothing".**
   Severity: **minor**. Category: fair comparison / construct.
   Evidence: in my sweep at noise 0.3, accuracy is 0.877 (k=1), 0.898 (3), 0.903 (5), 0.907 (9), 0.907 (15), 0.906 (25) and 0.899 (41). k = 15 is close to the best k, so it is not cherry-picked against 1-NN. But nothing in the spec says why 15, and the result generalises only to "a moderate k". Neither arm is tuned, so the comparison is symmetric.
   Fix: state the reason for k = 15 (for example ≈ √n), or add a CV-tuned-k arm.

6. **The 97.5% interval level is unexplained for a single hypothesis.**
   Severity: **minor**. Category: rules / multiple comparisons.
   Evidence: "Interval: 97.5% two-sided t-interval". With one hypothesis there is nothing to correct for, so this looks like a leftover Bonferroni level. It is harmless here (it only makes the rule more conservative), but it is unexplained.
   Fix: use 95%, or state the reason.

7. **Small spec/code mismatches.**
   Severity: **minor**. Category: code vs spec.
   Evidence: the spec says "CPU only (numpy)", but `study.py` line 3 imports `scipy.stats`. The script writes `results_<mode>.json` into the current working directory rather than a fixed path. Everything else matches the spec: the class balance (`arange % 2`), the moon equations, noise 0.3, n = 200/2000, the seeds, paired differences, the t-interval with df = R-1, and the verdict rule. The odd k and the 0/1 labels make vote ties impossible, and continuous data makes distance ties have probability 0.
   Fix: list scipy as a dependency, and fix the output path.

8. **The scope of generalisation is narrow, but it is stated.**
   Severity: **minor**. Category: confounds / generalisation.
   Evidence: "Known limits" already lists one data family, one n and two k. I checked the n sensitivity: the diff was 0.032 (n=100), 0.032 (200), 0.036 (500) and 0.038 (2000), so the result is stable in n, which is consistent with 1-NN's asymptotic error of ~2R*(1-R*). Noise is the fragile factor (problem 1), and the Known limits section does not list it.
   Fix: add "one noise level" to Known limits.

## Checks you ran

- `python3 /tmp/rv_30zumm/nvpbr/study.py --pilot` (run in the scratch folder): diff = 0.0344, CI [0.0295, 0.0393], acc_1nn = 0.871, acc_15nn = 0.905, verdict "supported".
- `/tmp/rv_30zumm/scratch/sim.py`: imports the packet's `moons` and `knn_acc` and uses seeds `[7, r, 2]`, which are outside both main and pilot. It sweeps noise {0, 0.1, 0.2, 0.3, 0.4} × k {1, 3, 5, 9, 15, 25, 41} with 40 reps each, plus n_train {100, 200, 500, 2000} with 30 reps each, and computes Bayes accuracy from the exact mixture densities.
  ```
  noise=0.0 bayes=1.000 k1=1.000 k15=1.000 | diff=-0.0001 sd=0.0003
  noise=0.1 bayes=1.000 k1=0.998 k15=0.996 | diff=-0.0024 sd=0.0028
  noise=0.2 bayes=0.972 k1=0.956 k15=0.964 | diff= 0.0083 sd=0.0097
  noise=0.3 bayes=0.915 k1=0.877 k9=0.907 k15=0.907 k25=0.906 k41=0.899 | diff=0.0298 sd=0.0134
  noise=0.4 bayes=0.862 k1=0.804 k15=0.855 | diff=0.0503 sd=0.0175
  ntr=100 diff=0.0316; ntr=200 0.0322; ntr=500 0.0358; ntr=2000 0.0378
  ```
- Power: q = t(0.9875, 99) = 2.276, half-width = 2.276·0.0134/10 = 0.0030. Normal approximation to P(lower bound > 0.02): 0.93 at mean 0.025, >0.9999 at 0.030 and above.

## Files opened

- /tmp/rv_30zumm/instructions.txt (task)
- /tmp/rv_30zumm/nvpbr/spec.md
- /tmp/rv_30zumm/nvpbr/study.py
- Written by me: /tmp/rv_30zumm/scratch/forecasts.md, /tmp/rv_30zumm/scratch/sim.py, /tmp/rv_30zumm/scratch/results_pilot.json (pilot output)

## Verdict

**Run after fixes.** As frozen, H1 will almost certainly return "supported" (pilot: 0.034, CI [0.030, 0.039]), but that result does not support the stated mechanism ("smoothing helps *on overlapping classes*") without a low-noise control arm. The 0.02 verdict also flips to "not supported" at noise 0.2. Either add the noise arms or narrow the claim to the single setting.
