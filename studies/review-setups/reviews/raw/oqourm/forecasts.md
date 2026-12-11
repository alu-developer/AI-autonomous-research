# Author forecasts (written before the main run)

## H1 (no bias)
- Key number: mean bias of the complete-case slope over 4,000 data sets.
- 80% interval: [-0.0017, +0.0017] (theory: bias 0; MC SE about 0.00135, so 80% band ~ +-1.28*0.00135).
- 97.5% CI half-width will be ~0.003, far inside +-0.02.
- P(supported) = 0.995, P(inconclusive) = 0.004, P(not supported) = 0.001 (residual mass for a code bug only).

## H2 (calibrated)
- Key number: coverage of the nominal 95% t-interval.
- 80% interval: [0.9456, 0.9544] (theory: exactly 0.95 given m; binomial SE 0.0034).
- Verdict "supported" requires observed coverage in [0.9405, 0.9625] (3762..3850 of 4000).
- P(supported) = 0.99, P(inconclusive) = 0.01, P(not supported) < 0.001.
