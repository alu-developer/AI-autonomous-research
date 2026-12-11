# Spec (frozen before the main run): is complete-case regression unbiased and correctly calibrated when the predictor is missing completely at random?

Cost: 0 EUR, CPU only (numpy). Status of every result: machine-computed, not human-reviewed.

## Question
When 30% of the predictor values are missing completely at random (MCAR), is the complete-case least-squares slope unbiased, and does its nominal 95% confidence interval keep its coverage?

## Setting (all fixed)
- Model: x ~ N(0, 1), y = 1 + 2x + e, e ~ N(0, 1); n = 200 per data set; each x is deleted independently with probability 0.3 (MCAR); rows with a missing x are dropped.
- Estimate: OLS slope on the complete cases with intercept, and its classical 95% t-interval.
- 4,000 simulated data sets. Main seeds `[20261203, rep, 0]`; pilot seeds `[20261203, rep, 1]` (`python study.py --pilot`, 200 data sets).
- Outcomes: mean of (slope - 2) over data sets, with a 97.5% two-sided t-interval; coverage of the 95% interval, with a 99% Clopper-Pearson interval.

## Hypotheses and verdict rules (equivalence)
- H1 (no bias): interval of the mean bias entirely inside [-0.02, 0.02] -> supported (unbiased within 1% of the slope); entirely outside -> not supported; else inconclusive.
- H2 (calibrated): coverage interval entirely inside [0.93, 0.97] -> supported; entirely outside -> not supported; else inconclusive.
- No exclusions (with n = 200 and 30% missing, fewer than 3 complete cases has negligible probability; if it happens, the run stops with an error).

## Known limits
One missingness rate, MCAR only (the textbook case), Gaussian errors.
