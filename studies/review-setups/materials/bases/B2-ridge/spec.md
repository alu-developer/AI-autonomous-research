# Spec (frozen before the main run): does cross-validated ridge regression beat least squares when the number of features approaches the sample size?

Cost: 0 EUR, CPU only (numpy). Status of every result: machine-computed, not human-reviewed.

## Question
In a linear model with many small true effects, does ridge regression with the penalty chosen by 5-fold cross-validation give lower test error than ordinary least squares (OLS), and is its advantage larger when p is close to n than when p is small?

## Setting (all fixed)
- Training n = 60, test n = 2,000, noise sd 1. Features x ~ N(0, I_p) (already on a common scale, so no standardization). No intercept (all variables have mean 0).
- Conditions: p = 50 (near n) and p = 10 (small).
- True coefficients drawn per replicate: beta_j ~ N(0, 0.15^2). The optimal ridge penalty for this prior is about sigma^2 / tau^2 = 1 / 0.0225, i.e. about 44 (in the units of the code's penalty `lam * I` added to X'X).
- Ridge penalty grid: `numpy.logspace(-2, 4, 25)`, which contains the optimum with two decades on each side. 5-fold CV on the training set, folds fixed by the replicate seed; the lambda with the lowest mean validation MSE is refit on all 60 points.
- 300 replicates per condition. Main seeds `[20261203, p, rep, 0]`; pilot seeds `[20261203, p, rep, 1]` (`python study.py --pilot`, 30 replicates).
- Outcome per replicate: test MSE of OLS minus test MSE of ridge (positive = ridge better).

## Hypotheses and verdict rules
Intervals: 97.5% two-sided t-intervals over replicates (quantiles 0.0125 and 0.9875).
- H1 (ridge beats OLS by a meaningful amount at p = 50): lower bound of the mean difference above 0.5 (OLS's expected excess test MSE here is about p/(n-p-1) = 5.6) -> supported; upper bound below 0.5 -> not supported (any advantage is small); else inconclusive.
- H2 (the advantage is larger near n): (mean difference at p = 50) minus (mean difference at p = 10), interval from the two independent samples (Welch standard error); lower bound above 0 -> supported; upper bound below 0 -> opposite; else inconclusive.
- No exclusions.

## Known limits
Gaussian design, dense small effects (a setting that favours ridge by construction; the question is the size of the advantage, not its direction in general), one n.
