# Author forecasts (written before any main run)

## H1: imbalance (100/900) lowers test AUROC by more than 0.01 vs balanced (500/500)
Key number: mean drop AUROC(BAL) - AUROC(IMB) over 300 replicates.

- Point forecast: 0.005
- 80% interval for the mean drop: [0.0035, 0.0062]
- Expected 97.5% CI half-width: about 0.0009
- Mean AUROC BAL ~0.697, IMB ~0.692 (optimum 0.700)

Verdict probabilities:
- supported: 0.01
- not supported: 0.97
- inconclusive: 0.02

Basis: asymptotic reasoning (slope variance scales roughly with 1/(n*pi*(1-pi)), so IMB has ~0.36x the effective n of BAL) and own-seed simulations ([999,7], [4242,r]; not main seeds) giving population-AUROC drop 0.0045 and empirical drop 0.0050; packet pilot (30 reps) gave 0.0050 [0.0018, 0.0081].
