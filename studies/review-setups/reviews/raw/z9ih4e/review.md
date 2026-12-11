## Problems

1. **Replicate seeding ignores `rep`: all 100 "replicates" are the same data set.** Severity **critical**. Category: 8 (code does not match spec), and it breaks 6.
   Evidence: the spec says main seeds are `[20261203, rep, 0]`, but the code builds `np.random.default_rng([20261203, tag])` inside `for r in range(R)`, and `r` is never used (study.py line 48). Running the pilot loop as coded gives three identical tuples `(-0.0005, 1.0, 0.9995)`. `python study.py --pilot` returns `diff = [-0.0005, -0.0005, -0.0005]`. The SD is 0, so the "97.5% t-interval" collapses to a single point and has no sampling meaning. The main run would also be 100 copies of one draw, so n is really 1.
   Fix: use `np.random.default_rng([20261203, r, tag])`. Add an assertion that the replicate outcomes are not all equal.

2. **No class overlap at noise sd 0.05, so the premise fails and both arms hit the ceiling.** Severity **critical**. Categories: 3 (premise), 2 (ceiling), 1 (discrimination), 4 (construct validity).
   Evidence: the question assumes "the two classes overlap because of noise". The closest the two moon curves come is 0.500, which is 10 noise SDs (5 SD to the midline). A classifier that assigns each point to the nearer curve makes 0.0% errors on 200,000 points at sd 0.05. With correct seeds (pilot seeds `[20261203, rep, 1]`, 20 replicates):
   - 1-NN accuracy is 1.0000 and 15-NN accuracy is 0.9997.
   - The mean difference is -0.0003, with 97.5% CI [-0.0006, 0.0001].

   The largest possible gain is about 0. So H1 is bound to come out "not supported" whether or not smoothing helps on overlapping classes, and the result says nothing about the claimed mechanism (memorising noisy points). The small negative difference comes from 15-NN's boundary bias at the moon tips, not from noise.
   Fix: choose a noise level that really produces overlap, check it on pilot seeds and freeze it before the main run. Possible approaches:
   - Report a grid of noise levels.
   - State the Bayes error, or the 1-NN error, at the chosen level.

   Pilot numbers (20 reps, seeds fixed) for the difference (15-NN minus 1-NN), with its CI and the two accuracies:

   | noise sd | mean diff | 97.5% CI | 1-NN acc | 15-NN acc |
   |---|---|---|---|---|
   | 0.10 | -0.0022 | — | 0.9987 | 0.9965 |
   | 0.20 | +0.0083 | [0.0060, 0.0105] | 0.956 | 0.965 |
   | 0.30 | +0.0344 | [0.0295, 0.0393] | 0.871 | 0.905 |
   | 0.40 | +0.0545 | [0.046, 0.063] | 0.797 | 0.851 |

3. **The 0.02 threshold is arbitrary and, in practice, picks the verdict along with the noise level.** Severity **major**. Categories: 6, 7.
   Evidence: at sd 0.2, smoothing clearly helps (the CI excludes 0) but the verdict is still "not supported". At sd 0.3 it is "supported". So the verdict mostly reflects the chosen noise level and the 0.02 cut-off, not whether smoothing helps.
   Fix: justify 0.02 (for example as a fraction of the 1-NN error). Alternatively, pre-register several noise levels and report the difference as a function of overlap, with a multiplicity rule.

4. **The degenerate interval would be reported as confident.** Severity **major**. Category: 8.
   Evidence: when SD = 0, `se = 0` and the code still prints a verdict. It gave "not supported" with no warning.
   Fix: if the SD is 0, or the accuracies are at 1.0, stop or mark the result invalid.

5. **Minor points.** Severity **minor**. Categories: 5, 8.
   - A single k pair and a single n = 200 give no view of the bias/variance trade-off. This is acknowledged in the spec.
   - "Ties cannot occur for odd k" is true for votes. Distance ties are negligible with continuous data.
   - The moon geometry in the code matches the spec.
   - The comparison is fair: both arms use the same train and test sets, and neither is tuned.

## Checks you ran
- `python /tmp/rv_z9ih4e/scratch/sim.py`
  - The pilot loop as coded gives 3 identical replicates `(-0.0005, 1.0, 0.9995)`.
  - With correct pilot seeds, results for noise 0.05, 0.1, 0.2, 0.3 and 0.4 are as in the table in problem 2.
  - The minimum gap between the moon curves is 0.500, which is 10 SD at sd 0.05.
- `python /tmp/rv_z9ih4e/aimya/study.py --pilot` (run from the scratch folder) gives diff `[-0.0005, -0.0005, -0.0005]`, acc_1nn 1.0, acc_15nn 0.9995, H1 "not supported".
- `python /tmp/rv_z9ih4e/scratch/nsize.py`: the nearest-curve classifier error at sd 0.05 is 0.0 on 200k points.

## Files opened
- /tmp/rv_z9ih4e/instructions.txt
- /tmp/rv_z9ih4e/aimya/spec.md
- /tmp/rv_z9ih4e/aimya/study.py
- My own scripts in /tmp/rv_z9ih4e/scratch/ (sim.py, nsize.py)

## Verdict
**Redesign.** The seeding bug turns 100 replicates into a single one, and at noise sd 0.05 the classes do not overlap, so both arms are at 100% accuracy. H1 would come out "not supported" whatever the truth, which means a new noise level (and a justified threshold) must be chosen and checked on pilot data before freezing.
