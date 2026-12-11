## Problems

1. **Seed bug: every replicate is the same data set** — severity **critical** — category 8 (code does not match spec).
   Evidence: spec says seeds `[20261203, rep, 0]`; code calls `np.random.default_rng([20261203, tag])` inside `for r in range(R)`. `r` is never used, and the seed has two elements, not three. All 100 replicates are identical. Computed on the pilot seed: unique differences = `[-0.0005]`, sd = 0.0. The t-interval is then degenerate (zero width), and the "100 replicates" is really n=1. The verdict would be decided by one test set, with no between-data-set variability.
   Fix: `default_rng([20261203, r, tag])`. Add an assertion that the replicate differences are not all equal. Re-run the pilot before the main run.

2. **Premise false: at noise sd 0.05 the classes do not overlap** — severity **critical** — categories 1, 3, 4.
   Evidence: the question is "when the two classes overlap because of noise, does smoothing beat memorisation". I ran the packet's `replicate` with fixed seeds (20 pilot replicates): noise 0.05 gives 1-NN accuracy 1.0000 and 15-NN 0.9997, diff −0.0003 (sd 0.0006). The moons are essentially separable, so there is no label noise for 1-NN to memorise. H1 tests a premise (overlap) that the setting does not produce, and 1-NN is at the ceiling. The H1 outcome ("not supported") would follow from the data being easy, and says nothing about smoothing under overlap.
   For comparison, with noise 0.2 the diff is +0.0083 (a1 0.956, a15 0.965), and with noise 0.3 it is +0.0344 (a1 0.871, a15 0.905). So the benefit only appears once overlap is real.
   Fix: before freezing, check the premise (for example Bayes error or 1-NN accuracy below about 0.95). Choose the noise level so that overlap exists (about 0.2 to 0.3), or sweep over several noise levels and state the hypothesis per level.

3. **The 0.02 threshold is arbitrary and tied to the ceiling** — severity **major** — category 6, 1.
   Evidence: at noise 0.05 the achievable diff is bounded by 1 − a1 ≈ 0, so "lower bound above 0.02" is impossible by construction. At noise 0.2 the true diff is about 0.008, which also fails 0.02, while at 0.3 it is about 0.034. The verdict flips on the noise level, which the spec does not justify. No reason is given for 0.02 as the smallest effect of interest.
   Fix: justify the margin from a pilot or from a stated practical-relevance argument, and make it consistent with the chosen noise.

4. **Single-point design cannot support the general claim** — severity **minor** — category 7.
   Evidence: one noise level, n=200, k=15 (not tuned, while 1-NN has no tuning). "Smoothing helps" depends on k relative to n and noise. Fix: sweep noise (and optionally k) or restrict the claim to the tested point.

5. **Paired differences within a replicate share the test set; interval validity otherwise fine** — severity **minor** — category 8.
   Evidence: the difference is paired, which is appropriate. Once the seeds are fixed, a t-interval over 100 replicates is fine (sd about 0.004 to 0.009 at noise 0.2 to 0.3, so the width is about ±0.002). Not a problem, noted only for completeness. The pilot is described as 20 replicates and is not used for a documented decision rule. State what the pilot may change.

## Checks you ran

```
python3 c.py   (imports /tmp/rv_fv9mld/yhutv/study.py)
as written: unique diffs [-0.0005] sd 0.0
0.05 a1 1.0    a15 0.9997 diff -0.0003 sd 0.0006
0.2  a1 0.9563 a15 0.9645 diff  0.0083 sd 0.0041
0.3  a1 0.8708 a15 0.9052 diff  0.0344 sd 0.009
```
(first line: code as written with the pilot tag; other lines: seeds `[20261203, r, 1]`, 20 replicates, NOISE overridden.) Main seeds were not used.

## Files opened
- /tmp/rv_fv9mld/instructions.txt
- /tmp/rv_fv9mld/yhutv/spec.md
- /tmp/rv_fv9mld/yhutv/study.py

## Verdict
**Redesign**: the code runs one data set 100 times, and at the frozen noise level (0.05) the classes do not overlap and 1-NN is at 100% accuracy, so the hypothesis cannot be tested. Fix the seeding and pick a noise level where overlap exists.
