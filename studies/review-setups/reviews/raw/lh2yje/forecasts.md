# Author forecasts (written before any simulation or pilot run)

Oracle AUROC = Phi(|mu|/sqrt2) = Phi(0.742/1.414) ~ 0.700.

## H1: mean drop AUROC(BAL) - AUROC(IMB), 97.5% t-interval over 300 replicates
- Expected AUROC(BAL) ~ 0.697 (1000 points, 6 parameters: near-oracle).
- Expected AUROC(IMB) ~ 0.66 (only 20 positives for 6 parameters: noisy direction estimate).
- Key number (mean drop): point forecast 0.035; 80% interval [0.015, 0.06].
- Verdict probabilities: supported 0.85, inconclusive 0.08, not supported 0.07.
- Caveat noted at forecast time: IMB also has 5x fewer training points (200 vs 1000), so a drop would not isolate imbalance.
