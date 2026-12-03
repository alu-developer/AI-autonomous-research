# Spec (frozen before the main run): does class imbalance in the training set lower the test AUROC of logistic regression?

Cost: 0 EUR, CPU only (numpy). Status of every result: machine-computed, not human-reviewed.

## Question
AUROC does not depend on the class ratio of the test set, but the classifier is fitted on the training set. Does training on a strongly imbalanced set (10% positives) lower test AUROC compared with a balanced training set, at the same total training size?

## Setting (all fixed)
- Class-conditional Gaussian data in 5 dimensions: x | y=0 ~ N(0, I), x | y=1 ~ N(mu, I), mu = (0.5, 0.4, 0.3, 0.2, 0.1). Logistic regression is the correctly specified model here; the best achievable AUROC is Phi(|mu| / sqrt 2), about 0.70.
- Arm BAL: 500 positives + 500 negatives. Arm IMB: 100 positives + 900 negatives. Same total n = 1,000, so the arms differ only in the class ratio.
- Fit: logistic regression with intercept, Newton's method, 30 iterations, L2 penalty 1e-4 on the slopes (for numerical stability only; it is negligible at this n).
- Test set per replicate: 5,000 + 5,000 fresh points, shared by both arms. AUROC by the rank formula.
- 300 replicates; in each, both arms are fitted on independent training sets. Main seeds `[20261203, rep, 0]`; pilot seeds `[20261203, rep, 1]` (`python study.py --pilot`, 30 replicates).
- Outcome per replicate: AUROC(BAL) - AUROC(IMB).

## Hypotheses and verdict rules
Interval: 97.5% two-sided t-interval over replicates.
- H1 (imbalance hurts by a meaningful amount): lower bound of the mean drop above 0.01 -> supported; upper bound below 0.01 -> not supported (any cost is small); else inconclusive.
- No exclusions. A fit that does not converge (gradient norm above 1e-6 after 30 iterations) is counted and reported, not dropped.

## Known limits
One separation, one imbalance ratio, well-specified Gaussian classes (real data are not), no resampling or reweighting remedies compared.
