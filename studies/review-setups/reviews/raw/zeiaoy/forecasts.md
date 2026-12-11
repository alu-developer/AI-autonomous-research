# Author forecasts (written after reading the frozen spec and code, before any pilot simulation of my own)

Key number per hypothesis = the mean paired difference on rare targets (log10-error units), plus per-arm means.

| Quantity (mean log10 error, rare targets) | Family D, 80% interval | Family L, 80% interval |
|---|---|---|
| naive | [0.4, 1.6] | [0.4, 1.6] |
| gld | [0.3, 3.0] | [0.1, 1.5] |
| ce_is | [0.05, 1.2] | [0.05, 1.0] |
| grad_is | [0.3, 1.6] (I suspect the optimiser may not move from x = 0 under pure ReLU) | [0.03, 0.8] |
| const | [0.40, 0.70] | [0.40, 0.70] |

## H1 (IS wins in D; all three lower bounds > 0)
- Key number: naive - grad_is (D, rare), 80% interval [-0.1, 0.8]; naive - ce_is [0.0, 1.2].
- P(supported) = 0.25; P(not supported) = 0.75.

## H2 (const - gld in D vs margin 0.25)
- Key number: const - gld (D, rare), 80% interval [-2.0, 0.4].
- P("GLD clearly better") = 0.20; P("GLD not clearly better") = 0.50; P(inconclusive) = 0.30.

## H3 (interaction (gld - grad_is)_D - (gld - grad_is)_L > 0)
- Key number: interaction, 80% interval [-1.0, 2.0].
- P(supported) = 0.35; P(opposite) = 0.20; P(inconclusive) = 0.45.
