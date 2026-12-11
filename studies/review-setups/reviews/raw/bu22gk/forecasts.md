# Author forecasts (written before running any pilot or simulation)

Forecasts are for the study **as frozen** (spec.md + study.py as they stand), main run, 300 replicates per condition.

Reasoning I used: on reading the code back, the penalty grid is `logspace(-6, -3)` in the un-normalised parameterisation `X'X + lam*I`, where X'X has eigenvalues of order n = 60 (smallest about (sqrt60 - sqrt50)^2 ~ 0.45 at p = 50). The Bayes-optimal penalty for beta ~ N(0, 0.15^2), sigma = 1 is sigma^2/tau^2 ~ 44. So every grid value is essentially zero shrinkage, and ridge ~ OLS. In addition, `cv_lambda` fits on `np.r_[tr, f]` (the validation fold is included in training), so "CV" error is in-sample error, which is minimised by the smallest lambda. I therefore expect lambda = 1e-6 nearly always and a mean difference near zero.

## H1 (ridge beats OLS by > 0.5 test-MSE at p = 50)
- Key number: mean (OLS MSE - ridge MSE) at p = 50.
- 80% interval: [-1e-4, 1e-3] (essentially zero).
- P(supported) = 0.01, P(not supported) = 0.98, P(inconclusive) = 0.01.

## H2 (advantage larger at p = 50 than p = 10)
- Key number: mean diff(p=50) - mean diff(p=10).
- 80% interval: [-1e-4, 1e-3].
- P(supported) = 0.50, P(inconclusive) = 0.45, P(opposite) = 0.05.
  (Both arms are ~0; the p = 50 arm should have a tiny positive shrinkage benefit that may or may not clear a very small SE.)

## If the grid and CV leak were fixed (for comparison, not a forecast of the frozen run)
- H1 mean diff ~ 4 to 6 (80% interval [3, 7]); P(supported) ~ 0.97.
- H2 difference ~ 4 to 6; P(supported) ~ 0.98.
