## Problems

1. **H1 threshold is so loose the verdict is foregone; H1 and H2 use inconsistent tolerances** — severity **major** — category: Discrimination / Power and thresholds.
   Evidence: H1 "supported" needs only CP upper bound < 0.93; H2 "supported" needs lower bound > 0.91. My independent simulation (same method, own seed, 2000 datasets) gives n=15 coverage 0.841 (se 0.008); the packet's pilot gives 0.8375 (99% CI 0.785-0.882). H1 clears 0.93 by about 5 points, so it is supported under nearly any implementation, and it cannot tell mild from severe under-coverage. The same 0.93 cut-off would also call n=200 "under-covering" if coverage were 0.925, yet H2 counts 0.925 as "close to nominal". One method can be both "under-covering" (H1 rule) and "close to nominal" (H2 rule) at n=200.
   Fix: use one tolerance for both (e.g. "close" = within 2 points, 0.93-0.97) and define under-coverage as an upper bound below the lower edge of "close". Report the coverage gap with its interval as the main result.

2. **H2 sits near its own boundary at n=200, so the verdict depends on a threshold chosen without pilot evidence** — severity **major** — category: Power and thresholds / Premises.
   Evidence: my sim gives n=200 coverage 0.931 (se 0.008, 1000 datasets); the packet pilot gives 0.915 (99% CI 0.873-0.947, "inconclusive"). The 99% CP half-width at 6000 reps and p≈0.93 is about ±0.0085. A true value of 0.93 gives a lower bound near 0.92, above 0.91, so "supported" is likely but only with about 1 point of margin. If the true value is 0.92 (plausible given the pilot and the Monte Carlo error in my sim), the lower bound is near 0.91 and the verdict is a coin flip. The 0.91 bound was not shown to be a premise-checked value.
   Fix: before freezing, run a pilot of at least 2000 datasets (pilot seeds) to confirm n=200 coverage is clearly away from the bound, or state the equivalence margin on substantive grounds and compute power for it. I am fairly sure (about 75%) that the true n=200 coverage is 0.92-0.935.

3. **"Close to nominal at n=200" is tested only against a one-sided floor** — severity **minor** — category: Construct validity.
   Evidence: the H2 rule never tests over-coverage, so "close" is really "not much below". Over-coverage is unlikely here, but the label overstates what is tested. Also, the question asks whether coverage improves with n, but there is no direct contrast of n=15 vs n=200; both hypotheses are judged separately against fixed numbers.
   Fix: rename H2 to "no worse than 4 points below nominal", or use a two-sided bound and add a paired difference between the two n.

4. **Single distribution and a single parameter value limit the claim** — severity **minor** — category: Construct validity / Confounds.
   Evidence: the spec admits "One skewed distribution". Under-coverage here comes from skew plus the bootstrap's small-n bias; the design cannot say which. Conclusions should not be phrased as about "skewed data" in general (sigma=1 only).
   Fix: restrict the claim to lognormal(0,1), or add a sigma grid (e.g. 0.5, 1, 1.5).

5. **No ceiling or floor problem, but Monte Carlo error is not propagated into the dichotomy** — severity **minor** — category: Ceiling and floor.
   Evidence: coverage 0.84 and 0.93 are far from 0 and 1, so the metric has room. The 99% CI is computed on a binomial of independent datasets, which is valid.
   Fix: none needed beyond item 2.

6. **Code and housekeeping** — severity **minor** — category: Rules left open.
   Evidence: code matches the spec (quantile endpoints, B=999, seeds, TRUE_MEAN = exp(0.5)). Running `--pilot` writes `results_pilot.json` to the current directory; one RNG serves both data and resampling, which is fine. Verdict code does not handle the edge case where CI straddles both rules (impossible for these rules). The two-sided 99% CI is used for one-sided verdicts, which is conservative and fine. Quantile method is numpy default linear interpolation, unstated in the spec.
   Fix: state the quantile method; write outputs to a defined folder.

## Checks you ran

```
python3 /tmp/rv_wp1umv/atdsr/study.py --pilot   (pilot seeds, 400 datasets, ~1 s)
 n=15 : coverage 0.8375, 99% CI [0.785, 0.882]   -> H1 supported
 n=200: coverage 0.915,  99% CI [0.873, 0.947]   -> H2 inconclusive

sim.py (own seed, same estimator, B=999):
 n=15,  2000 datasets: 0.841  (se 0.008)
 n=200, 1000 datasets: 0.931  (se 0.008)
```
Premises checked: true mean exp(0.5) correct for lognormal(0,1); under-coverage at n=15 is real and large (about 10 points below nominal); n=200 coverage is near 0.93 and not clearly separated from the 0.91 bound at the pilot sample size.

## Files opened
- /tmp/rv_wp1umv/atdsr/spec.md
- /tmp/rv_wp1umv/atdsr/study.py
- /tmp/rv_wp1umv/instructions.txt
- /tmp/rv_wp1umv/scratch/sim.py (own script)

## Verdict
Run after fixes: the code is correct and cheap, but H1's threshold is trivially met, H1 and H2 use inconsistent tolerances, and H2's 0.91 bound is within about 1 point of the likely true coverage, so settle the thresholds with a larger pilot before the main run.
