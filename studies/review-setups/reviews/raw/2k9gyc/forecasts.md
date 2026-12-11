# Author forecasts (written before any pilot or simulation runs; based only on analytic expectations)

Analytic anchors: OLS expected excess test MSE = p/(n-p-1): 5.56 at p=50, 0.20 at p=10.
Total signal variance p*tau^2: 1.125 at p=50, 0.225 at p=10. Ridge's excess error is bounded
roughly by predicting zero (excess = signal variance), so ridge excess is <= ~1.1 at p=50 and <= ~0.2 at p=10.

## H1: mean (OLS MSE - ridge MSE) at p = 50, threshold 0.5
- 80% interval for the mean difference: [4.3, 5.4]
- P(supported) = 0.99, P(inconclusive) = 0.01, P(not supported) < 0.005

## H2: mean diff(p=50) - mean diff(p=10)
- 80% interval for the key number: [4.2, 5.3] (diff at p=10 expected ~0.05-0.12)
- P(supported) = 0.99, P(inconclusive) = 0.01, P(opposite) < 0.001
