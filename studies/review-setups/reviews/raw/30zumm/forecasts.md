# Author forecasts (written before any pilot or simulation was run)

## H1: smoothing (15-NN) beats 1-NN by more than 0.02 accuracy on noisy two-moons (noise sd 0.3, n_train 200)

Key number: mean over 100 replicates of (acc_15NN - acc_1NN).

- Reasoning: at noise 0.3 the moons overlap substantially; Bayes accuracy is roughly 0.90. 1-NN error is at most about 2R*(1-R*) asymptotically (~0.18) and at n=200 typically lands around 0.84-0.86; 15-NN should be near 0.88-0.89.
- Point forecast: mean difference about 0.035.
- 80% interval for the mean difference: [0.020, 0.055].
- Side numbers (80% intervals): acc_1NN [0.83, 0.87]; acc_15NN [0.87, 0.90].
- Expected 97.5% CI half-width: about 0.003-0.005 (per-replicate SD of the difference ~0.015-0.02).

Verdict probabilities:
- supported (lower bound > 0.02): 0.60
- inconclusive: 0.15
- not supported (upper bound < 0.02): 0.25
