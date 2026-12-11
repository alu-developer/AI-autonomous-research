# Review: 15-NN vs 1-NN on noisy two-moons (spec.md + study.py)

## Problems

1. **Every replicate uses the same seed, so the 100 "replicates" are one dataset copied 100 times.** Severity: **critical**. Category: 8 (code does not match spec), 6 (power).
   - Evidence: spec says "fresh data per replicate" with main seeds `[20261203, rep, 0]`. Code: `replicate(np.random.default_rng([20261203, tag])) for r in range(R)`, so `r` is never used. Calling `replicate` three times with `default_rng([20261203,1])` gave `(-0.0005, 1.0, 0.9995)` all three times. `python study.py --pilot` gives `diff = [-0.0005, -0.0005, -0.0005]`. The SD is 0, so the "97.5% t-interval" has zero width. The verdict is then just the sign of a single draw, and the reported "interval" claims a precision it does not have.
   - Fix: `np.random.default_rng([20261203, r, tag])`. Add an assert that the per-replicate differences are not all identical (`d.std() > 0`).

2. **At noise sd 0.05 the classes do not overlap, so the premise behind H1 is false and both arms are at the 100% ceiling.** Severity: **critical**. Category: 3 (premise), 2 (ceiling), 1 (discrimination), 4 (construct validity).
   - Evidence: the question is "When the two classes overlap because of noise...", and H1 is titled "smoothing helps on overlapping classes". The noiseless moons are at least 0.500 apart (computed), which is 10 noise SDs. With 101-NN on n=20,000 (a proxy for Bayes accuracy), accuracy is 1.000 at noise 0.05. In a properly seeded pilot (20 reps on seeds outside the main set), acc_1nn = 1.0000, acc_15nn = 0.9998 and diff = -0.0002 (SD 0.0003). There are no noisy points near the boundary for 1-NN to memorise. Every possible outcome lands at "not supported", whether or not smoothing helps on overlapping data. That verdict would come from the ceiling, not from the claimed mechanism. The design notes ("1-NN memorises noisy points near the boundary") assume an overlap regime that this setting does not produce. The premise was never checked before freezing. The pilot shows acc_1nn = 1.0, which should have flagged it.
   - Fix: pick noise in the overlap regime and check it on a pilot before freezing. Sweep (20 properly seeded pilot reps each, n_train=200):

     | noise | acc 1-NN | acc 15-NN | mean diff | SD diff |
     |---|---|---|---|---|
     | 0.05 | 1.0000 | 0.9998 | -0.0002 | 0.0003 |
     | 0.10 | 0.9984 | 0.9960 | -0.0025 | 0.0020 |
     | 0.20 | 0.9540 | 0.9628 | +0.0088 | 0.0080 |
     | 0.30 | 0.8727 | 0.9065 | +0.0338 | 0.0127 |
     | 0.40 | 0.7981 | 0.8534 | +0.0553 | 0.0151 |
     | 0.50 | 0.7501 | 0.8126 | +0.0624 | 0.0156 |

     A noise level of 0.3 (approx Bayes acc 0.92) or a pre-registered grid {0.1, 0.2, 0.3, 0.4} would test the mechanism. A grid would need a multiplicity correction; the 97.5% level already suggests a two-test Bonferroni was intended. Report the Bayes error, or a large-n proxy for it, so "overlap" is checked rather than assumed.

3. **The verdict rule cannot separate "no benefit" from "no room for benefit".** Severity: **major**. Category: 1, 4, 7.
   - Evidence: "upper bound below 0.02 -> not supported (any benefit is small)". At noise 0.05 the maximum possible gain is 1 - acc_1nn, about 0.000. The 0.02 cut is unreachable by construction, so "not supported" is guaranteed and would be read as evidence against smoothing.
   - Fix: add a pre-registered validity gate, for example "if mean acc_1nn > 0.98, or 1 - acc_1nn < 0.02, the verdict is 'uninformative (ceiling)'". Alternatively, state the cut relative to the headroom (1 - acc_1nn).

4. **The "meaningful benefit" cut of 0.02 is unjustified and its size depends on the noise level.** Severity: **minor**. Category: 6.
   - Evidence: with correct seeding, the projected 97.5% half-width at R=100 is 0.0001 to 0.0036 across noise levels, so power is not the limit. Whether the verdict is "supported" depends almost entirely on which noise level was picked: 0.2 gives +0.009 (not supported) and 0.3 gives +0.034 (supported). The 0.02 cut is therefore effectively a choice of regime, not a substantive threshold.
   - Fix: justify 0.02, for example as a fraction of the Bayes-optimal headroom, or make the main claim the sign and size of the difference across a noise grid.

5. **Only k=15 vs k=1 at n=200, with no tuning, so "smoothing" is tied to one specific k/n ratio.** Severity: **minor**. Category: 5, 4.
   - Evidence: 15/200 = 7.5% of the training set (about 15% of one class) is averaged. Near the moon tips this biases the vote, which is why 15-NN is slightly worse at noise 0.05 and 0.1 (diff -0.0002 and -0.0025). The result says something about k=15 at n=200, not about smoothing in general. The spec's "Known limits" admits this.
   - Fix: keep the claim scoped to k=15, or add a cross-validated k arm as the "smoothing" condition.

6. **The pilot was run, or could have been run, but did not gate the freeze.** Severity: **minor**. Category: 8.
   - Evidence: the pilot output (zero-width interval, acc_1nn = 1.0) exposes both critical problems at once.
   - Fix: freeze only after a pilot check for non-zero replicate variance and for accuracy below the ceiling.

Other checks with no problem found: the moons geometry matches the spec. Classes are balanced (`arange(n) % 2`). Odd k means no vote ties. The paired design (both arms on the same train/test data) is appropriate. The t-interval level (0.975) matches the spec. There are no exclusions.

## Checks you ran

```
# seed reuse
for r in range(3): study.replicate(np.random.default_rng([20261203,1]))
-> (-0.0005, 1.0, 0.9995) x3 (identical)

$ python study.py --pilot
"diff": [-0.0005, -0.0005, -0.0005], "acc_1nn": 1.0, "acc_15nn": 0.9995, "H1": "not supported"

# sim.py: noise sweep, 20 reps, seeds [20261203, r, 11] (not main seeds), n_train 200, n_test 2000
noise 0.05: diff -0.0002 sd 0.0003 acc1 1.0000 acc15 0.9998 hw@R=100 0.0001
noise 0.1 : diff -0.0025 sd 0.0020 acc1 0.9984 acc15 0.9960 hw 0.0005
noise 0.2 : diff +0.0088 sd 0.0080 acc1 0.9540 acc15 0.9628 hw 0.0018
noise 0.3 : diff +0.0338 sd 0.0127 acc1 0.8727 acc15 0.9065 hw 0.0029
noise 0.4 : diff +0.0553 sd 0.0151 acc1 0.7981 acc15 0.8534 hw 0.0034
noise 0.5 : diff +0.0624 sd 0.0156 acc1 0.7501 acc15 0.8126 hw 0.0036

# Bayes proxy: 101-NN, n_train 20000
noise 0.05 -> 1.000; noise 0.3 -> 0.9215
# min noiseless distance between moons -> 0.500
```
The main experiment (`--main`, seed tag 0) was not run.

## Files opened
- /tmp/rv_i0jti0/instructions.txt (task instructions)
- /tmp/rv_i0jti0/zwegw/spec.md
- /tmp/rv_i0jti0/zwegw/study.py (also copied to scratch and imported for pilot simulations)

## Verdict
**Redesign.** The code reuses one seed for all replicates. At noise 0.05 the classes do not overlap and both classifiers sit at 100% accuracy. Together these guarantee "not supported" no matter how smoothing behaves on overlapping classes. The noise level, the seeding and a ceiling gate all need to change and be re-piloted before the study is frozen again.
