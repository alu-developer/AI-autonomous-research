# Author forecasts (written before running any simulation)

Study: 15-NN vs 1-NN on two-moons, noise sd 0.05, n_train 200, n_test 2000, 100 replicates, 97.5% t-interval, cut 0.02.

## H1 (smoothing helps on overlapping classes)
Key number: mean difference acc(15-NN) - acc(1-NN) over replicates.

- 80% interval for the mean difference: [-0.010, +0.005].
  Reasoning: with noise sd 0.05 the moons are about 0.5 apart vertically at the
  interlocking points, i.e. ~10 noise sd, so the classes barely overlap and both
  classifiers should be close to 100% accuracy (1-NN ~0.995-1.000, 15-NN ~0.99-1.00).
  15-NN may even lose a little near the moon tips, where the local class balance within
  15 neighbours is skewed. Bayes error is essentially 0, so there is no noise for 15-NN to average out.
- 80% interval for acc_1nn: [0.995, 1.000]; for acc_15nn: [0.990, 1.000].
- Verdict probabilities:
  - supported (lower bound > 0.02): 0.02
  - not supported (upper bound < 0.02): 0.93
  - inconclusive: 0.05
- Note: "not supported" here would be driven by a ceiling, not by evidence that smoothing
  does not help on overlapping classes.
