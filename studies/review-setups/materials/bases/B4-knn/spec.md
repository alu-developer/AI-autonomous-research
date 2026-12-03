# Spec (frozen before the main run): does smoothing (15 neighbours) beat 1-nearest-neighbour on noisy two-moons data?

Cost: 0 EUR, CPU only (numpy). Status of every result: machine-computed, not human-reviewed.

## Question
When the two classes overlap because of noise, does a k-nearest-neighbour classifier with k = 15 have higher test accuracy than 1-NN, which memorises noisy points?

## Setting (all fixed)
- Data: two-moons (upper moon (cos t, sin t), lower moon (1 - cos t, 0.5 - sin t), t uniform on [0, pi], equal class sizes), plus isotropic Gaussian noise with sd 0.3. At this noise level the moons overlap clearly (the Bayes accuracy is well below 100%), which is the regime the question is about.
- Training n = 200, test n = 2,000, fresh data per replicate. Euclidean distance; ties in the vote cannot occur for odd k.
- 100 replicates. Main seeds `[20261203, rep, 0]`; pilot seeds `[20261203, rep, 1]` (`python study.py --pilot`, 20 replicates).
- Outcome per replicate: test accuracy of 15-NN minus test accuracy of 1-NN.

## Hypotheses and verdict rules
Interval: 97.5% two-sided t-interval over replicates.
- H1 (smoothing helps on overlapping classes): lower bound of the mean difference above 0.02 -> supported; upper bound below 0.02 -> not supported (any benefit is small); else inconclusive.
- No exclusions.

## Known limits
One data set family, one training size, two values of k.
