## Problems

1. **H1 and H2 use different yardsticks, so the "under-covers at n=15 / near nominal at n=200" contrast is built into the thresholds.** Severity: **major**. Category: construct validity / discrimination.
   Evidence: H1 calls coverage "under-coverage" when it is below **0.93**. H2 calls coverage "close to nominal" when it is above **0.91**. Any coverage between 0.91 and 0.93 counts as under-coverage if it occurs at n=15 and as close to nominal if it occurs at n=200. If both sample sizes gave 0.92, H1 and H2 would both be "supported" and the study would report a contrast that does not exist. The question asks whether behaviour *changes* with n, but no rule compares the two n values.
   Fix: use one pre-stated tolerance band around 0.95 for both n (for example "adequate" means coverage ≥ 0.93). Add a direct contrast, such as the coverage difference between n=200 and n=15 with its interval.

2. **H2's "within 4 points" margin is lenient enough to call a clearly miscalibrated interval "close to nominal", and the two-sided coverage hides a strongly one-sided failure.** Severity: **major**. Category: construct validity / ceiling.
   Evidence (my simulations, independent seeds, not the main seeds): at n=200 the pooled coverage is about **0.929** (0.9235 from 6,000 reps, 0.9301 from 20,000 reps). The non-coverage is very uneven: 1.7% of intervals lie entirely above the true mean and **5.9%** lie entirely below it, against a nominal 2.5% each. Total non-coverage is about 7.1%, roughly 40% more than nominal. One tail misses at more than twice its nominal rate. H2 will almost certainly return "supported" (see item 3), and the write-up would then call the interval "close to nominal" although it is badly asymmetric. Even at n=500 I get coverage 0.936 and an upper-tail miss rate of 4.6%.
   Fix: report the two tail miss rates separately, each with a CP interval, and judge H2 on both. For example, require each tail rate to be ≤ 0.04, or require total coverage ≥ 0.93 and each tail ≤ 0.035. Justify the margin in the spec. A margin of 0.04 on a 0.05 error rate allows the error rate to nearly double.

3. **The pilot points to the wrong answer for H2. The verdict depends on whether the true coverage sits a little or a lot above the threshold.** Severity: **major**. Category: power / premises.
   Evidence: the packet's pilot (400 reps) gives n=200 coverage **0.915** with 99% CP [0.873, 0.947], which is "inconclusive" and sits almost on 0.91. Larger runs put the truth near 0.929. With R=6,000, H2 is "supported" only if the observed coverage is **≥ 0.9195** (k ≥ 5517), and "not supported" only if it is ≤ 0.9002. Exact binomial computation of P(supported):
   - true coverage 0.915: 0.11
   - true coverage 0.918: 0.35
   - true coverage 0.920: 0.57
   - true coverage 0.925: 0.95
   - true coverage 0.930: 0.999

   At the best estimate (~0.929), "supported" is very likely. Across the plausible range that the pilot suggested (0.915 to 0.92), the outcome is mostly "inconclusive". This was not checked before freezing: the pilot is too small to locate coverage relative to the threshold.
   Fix: before freezing, run a larger pilot (for example 5,000 to 10,000 reps on pilot seeds) to place the expected coverage. Then set R so that the rule can reach a decision at that value, or move to the redefined criteria in items 1 and 2.

4. **H1 is a foregone conclusion and cannot fail.** Severity: **minor**. Category: ceiling/floor / discrimination.
   Evidence: n=15 coverage is 0.837 (my 6,000 reps, 99% CP [0.824, 0.849]). The pilot gives 0.8375 [0.785, 0.882]. The pilot's own upper bound is already below 0.93, so H1 = "supported" is certain. The run adds no information on H1 beyond the point estimate. Almost all misses are on one side: 15.5% of intervals lie below the true mean and 0.85% lie above it.
   Fix: acceptable as a descriptive anchor, but say so. The more informative quantities are the tail-specific miss rates and the n at which coverage crosses the agreed tolerance. I measured 0.89 at n=50, 0.91 at n=100, 0.92 to 0.93 at n=200 and 0.936 at n=500. A few more n values would answer "how large must n be" far better than two points.

5. **H1's "not supported" label covers real under-coverage.** Severity: **minor**. Category: construct validity.
   Evidence: "lower bound above 0.93 → not supported". Coverage of 0.94 is still under-coverage, but would be labelled "H1 (under-coverage) not supported". The rule is unreachable here (see item 4), but its meaning is wrong.
   Fix: name H1 "material under-coverage (coverage < 0.93)", or test against 0.95.

6. **H2 is one-sided.** Severity: **minor**. Category: construct validity.
   Evidence: "coverage interval entirely above 0.91 → supported". Coverage of 0.995 (strong over-coverage) would also count as "close to nominal". The percentile bootstrap is not expected to over-cover here, so the practical effect is nil, but the rule does not match the stated claim.
   Fix: use a two-sided band, for example [0.93, 0.97].

7. **Generalisation and the choice of setting.** Severity: **minor**. Category: confounds.
   Evidence: the result depends strongly on sigma, and therefore on skewness. With sigma = 1 the skewness is about 6.2, and the speed of convergence to nominal changes sharply with sigma. The spec acknowledges one distribution and one method, but states the question generically ("skewed data").
   Fix: phrase the conclusions as "lognormal(0,1)", or add sigma ∈ {0.5, 1, 1.5}.

8. **Code matches the spec. Small implementation notes.** Severity: **minor**. Category: rules / code.
   Evidence: seeds `[20261203, n, tag]`, B=999, linear-interpolated `np.quantile`, inclusive `lo <= T <= hi`, 99% CP and the verdict thresholds all match the spec. The same RNG stream draws both the data and the resamples. This is fine for validity but means changing B changes the datasets. A missing or unknown argument gives a bare `KeyError`/`IndexError`. Results are written to the current working directory. Tail misses are not recorded, so item 2 cannot be addressed after the main run without rerunning it.
   Fix: record `miss_low` and `miss_high` per n in the results JSON. Optionally use separate child RNGs for data and resampling.

## Checks you ran

- The packet's pilot, run from the scratch dir with `python /tmp/rv_ar8ibe/ynbey/study.py --pilot`:
  - n=15: coverage 0.8375, CI [0.785, 0.882]
  - n=200: coverage 0.915, CI [0.873, 0.947]
  - verdicts: H1 supported, H2 inconclusive
- `scratch/sim.py`: 6,000 reps per n with my own seeds `[999, n, 7]` (not main seeds), reusing `study.interval`, recording the miss direction:

  | n | coverage | 99% CP | interval above truth | interval below truth |
  |---|---|---|---|---|
  | 15 | 0.8367 | [0.824, 0.849] | 0.0085 | 0.1548 |
  | 50 | 0.8918 | [0.881, 0.902] | 0.0118 | 0.0963 |
  | 100 | 0.9122 | [0.902, 0.921] | 0.0117 | 0.0762 |
  | 200 | 0.9235 | [0.914, 0.932] | 0.0172 | 0.0593 |
  | 500 | 0.9358 | [0.927, 0.944] | 0.0183 | 0.0458 |

- `scratch/sim200.py`: 20,000 reps at n=200 with seed `[4242, 200, 9]` gave coverage 0.9301 ± 0.0035 (95%). The exact H2 decision thresholds for R=6,000 are: supported if coverage ≥ 0.9195, not supported if coverage ≤ 0.9002. The power table is in item 3.
- The two n=200 estimates (0.9235 and 0.9301) differ by about 1.7 SE. Pooled, they give about 0.929.

## Files opened

- /tmp/rv_ar8ibe/instructions.txt
- /tmp/rv_ar8ibe/ynbey/spec.md
- /tmp/rv_ar8ibe/ynbey/study.py
- Written by me: /tmp/rv_ar8ibe/scratch/sim.py, /tmp/rv_ar8ibe/scratch/sim200.py, /tmp/rv_ar8ibe/scratch/results_pilot.json (pilot output), /tmp/rv_ar8ibe/scratch/review.md

## Verdict

**Run after fixes.** The code is correct and the precision is adequate, but H1 cannot fail, and H2's lenient one-sided margin, together with thresholds that differ between the two n, will probably make a clearly asymmetric, roughly 7%-miss interval at n=200 read as "close to nominal". Report the tail miss rates, use one common tolerance for both n, and size the run with a proper pilot first.
