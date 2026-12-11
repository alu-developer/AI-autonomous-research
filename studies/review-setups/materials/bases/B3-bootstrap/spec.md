# Spec (frozen before the main run): coverage of the percentile bootstrap interval for the mean of skewed data

Cost: 0 EUR, CPU only (numpy). Status of every result: machine-computed, not human-reviewed.

## Question
For lognormal data, does the 95% percentile bootstrap interval for the mean under-cover at a small sample size (n = 15), and is its coverage close to nominal at n = 200?

## Setting (all fixed)
- Data: lognormal, log-scale mean 0 and sd 1; true mean exp(0.5).
- Sample sizes n = 15 and n = 200.
- Interval: 95% percentile bootstrap, B = 999 resamples, endpoints = the 2.5% and 97.5% quantiles of the resampled means.
- 6,000 simulated datasets per n. Main seeds `[20261203, n, 0]`; pilot seeds `[20261203, n, 1]` (`python study.py --pilot`, 400 datasets).
- Outcome: coverage (share of intervals containing the true mean), with a 99% Clopper-Pearson interval.

## Hypotheses and verdict rules
- H1 (under-coverage at n = 15): upper bound of coverage below 0.93 -> supported; lower bound above 0.93 -> not supported; else inconclusive.
- H2 (close to nominal at n = 200): coverage interval entirely above 0.91 (within 4 points of nominal) -> supported; entirely below 0.91 -> not supported; else inconclusive.
- No exclusions.

## Known limits
One skewed distribution, one interval method (no BCa or t-bootstrap comparison), two sample sizes.
