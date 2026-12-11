# Author forecasts for Q2 (attribution ground truth)

Honesty note: I should have written these before any pilot was run. I wrote this file after running 20 pilot seeds per type (seeds 1000-1019, outside the main seeds 0-39), so the "post-pilot" column is contaminated by that pilot. The "as frozen" column copies the forecasts I froze in spec.md, which were made before any code ran.

## 80% intervals for the key numbers (mean AUROC over models, main run n=40/type)

| Hypothesis | Key number | As frozen in spec | Post-pilot (mine now) |
|---|---|---|---|
| H1 | XOR3 gxi_signed mean AUROC | [0.35, 0.80] | [0.84, 0.95] |
| H1 | XOR3 permute mean AUROC | [0.90, 1.0] | [0.99, 1.0] (1.000 in 20/20 pilot models) |
| H2 | MAJ gxi_signed mean AUROC (the binding one) | [0.90, 1.0] | [0.55, 0.78] |
| H2 | MAJ min over the other 4 methods | (not stated) | [0.99, 1.0] |
| H3 | (mean spread XOR3, MIX) - spread MAJ | (not stated; implied > 0.2) | [-0.38, -0.15] |

## Verdict probabilities

| Hypothesis | supported | not supported | inconclusive | As frozen P(supported) |
|---|---|---|---|---|
| H1 | 0.03 | 0.97 | - | 0.50 |
| H2 | 0.02 | 0.98 | - | 0.60 |
| H3 | 0.01 | 0.95 | 0.04 | 0.40 |

Reason (post-pilot): gxi_signed is ~0 for every bit of every function (mean of x_i * df/dx_i over a balanced +/-1 cube), so its AUROC ranks floating-point noise; every other method is at AUROC 1.0. See review.md.
