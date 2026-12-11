# Author forecasts (written before running any pilot or simulation)

Main run: 30 data sets, n = 200, 30% MCAR on x.

## H1 (no bias) -- key number: mean bias of slope (97.5% t-interval)
- 80% interval for the point estimate of mean bias: [-0.02, 0.02] (theory: unbiased; per-rep slope SD ~ 1/sqrt(140) ~ 0.085, so SE of mean over 30 reps ~ 0.015).
- Half-width of its 97.5% interval: about 0.035-0.04, wider than the 0.02 margin.
- P(supported) = 0.02, P(inconclusive) = 0.95, P(not supported) = 0.03.

## H2 (calibrated) -- key number: coverage of the nominal 95% interval
- Note on code: study.py computes s2 with divisor N - 2 (= 198) instead of m - 2 (~138), which shrinks the SE by ~sqrt(138/198) ~ 0.84, so I expect true coverage near 0.90, not 0.95.
- 80% interval for observed coverage (k/30): [0.80, 0.97].
- A 99% Clopper-Pearson interval on 30 reps cannot fit inside [0.93, 0.97] even at k = 30 (lower bound ~0.84), so "supported" is impossible.
- P(supported) = 0.00, P(inconclusive) = 0.97, P(not supported) = 0.03.
