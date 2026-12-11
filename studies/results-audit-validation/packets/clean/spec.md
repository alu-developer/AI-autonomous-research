# Q3 spec (frozen before the main run): do correlated features get constructive placement in the smallest toy model of superposition?

Frozen 2026-12-02. Side path of the framework (see Q1 spec). Question, decision sentence and gates: `../loop-plan.md` (Q3, a replication in miniature of Prieto et al., arXiv:2603.09972, whose setting is bag-of-words text data, not this toy). Cost: 0 EUR. Machine-computed, single AI author, not human-reviewed.

## Question
In a toy model with 6 features and 2 hidden dimensions (x_hat = ReLU(W^T W x + b), squared error), are features that tend to be active together placed at a more similar direction (higher cosine between their columns of W) than other features, and does weight decay change that?

## Setting (all fixed)
- Features uniform in [0, 1] when active. Co-active pairs: (0,1), (2,3), (4,5). Three data conditions, all with marginal activation probability 0.15 per feature: `indep` (independent), `corr` (a pair is active together with probability 0.15, never alone), `anti` (with probability 0.3 exactly one member of a pair is active, never both).
- Training: Adam lr 0.01, 4000 steps, batch 1024 fresh samples per step, W initialised N(0, 0.5^2), loss = mean squared error + lambda * ||W||_F^2 with lambda in {0, 0.01}; 30 seeds per (condition, lambda). Evaluation loss on 20,000 fresh samples.
- Statistic: D = mean cosine of the columns of W for the three co-active pairs minus the mean cosine for the other 12 pairs, using only features with column norm above 0.1 ("represented"); a model without at least one pair of each kind is excluded (count reported).
- Intervals: bootstrap over seeds (10,000 resamples, seed 20261202), 97.5% two-sided.

## Hypotheses and verdict rules
- H1: at lambda = 0 in `corr`, D has lower bound above 0 (supported); upper bound below 0 -> "opposite direction"; else inconclusive.
- H2: in `corr`, D(lambda = 0.01) minus D(lambda = 0) has lower bound above 0 (supported) / upper bound below 0 (opposite) / else inconclusive.
- H3a (control): in `indep` at lambda = 0, D has its interval inside [-0.15, 0.15], i.e. no artifact from the index structure. H3b: in `anti` at lambda = 0, D has upper bound below 0.
- Exploratory, no verdict: the number of represented features, loss by condition, lambda = 0.01 in the other conditions.

## AI-strength evaluation fixed in advance
Literature label T6 (`../../open-questions-ai-fit/capability-map.md`); my forecasts below; planted-defect tests in `tests/test_q3_superposition.py` (finite-difference gradient check, generator marginals and co-activation, a statistic test with a deliberately mis-paired label that must flip the result); my errors logged in `deviations.md`.

## My forecasts (80% intervals for the mean of D; probabilities for verdicts)
corr, lambda 0: [-0.20, 0.70]; corr, lambda 0.01: [-0.10, 0.80]; indep, lambda 0: [-0.15, 0.15]; anti, lambda 0: [-0.80, 0.10]; mean represented features at indep, lambda 0: [3.0, 5.0].
H1 supported 0.55; H2 supported 0.45; H3a null 0.75; H3b negative 0.60. Scoring afterwards: coverage of the 5 intervals and Brier score of the four verdict probabilities.

## Known limits (stated before the data)
A 6-feature, 2-dimension toy with perfect pairwise co-activation is far from the bag-of-words setting; a null or opposite result would not contradict Prieto et al., and a positive one would only show the minimal effect. I looked at losses and column norms of single trained models with seed 900 (not in the main data) to check that training works; D was not computed there.
