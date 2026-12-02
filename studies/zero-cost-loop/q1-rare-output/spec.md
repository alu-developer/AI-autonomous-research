# Q1 spec (frozen before the main run): estimating rare output probabilities in small networks, with and without Gaussian logits

Frozen 2026-12-02. Side path of the framework (the `airesearch` schema only fits reproduction claims; same as `studies/alignment-faking-prompt-wording/`). Question, decision sentence and gates: `../loop-plan.md` (Q1). Cost: 0 EUR (numpy on CPU). Status of every result: machine-computed, single AI author, not human-reviewed.

## Question
For a small classifier on Gaussian inputs, the quantity is p = E_x[softmax_0(x)] (average probability of class 0) with x ~ N(0, I_16). Which estimator is closest to brute force at a budget of 2^14 forward passes, and does the ranking depend on how Gaussian the logit difference d(x) = z_0 - logsumexp(z_other) is?

## Setting (all fixed)
- Models: 16 -> 32 -> 32 -> 20 networks, weights N(0, 2/fan_in) times an output gain. Family D: ReLU, gain 30. Family L: leaky ReLU slope 0.95 (near-linear, near-Gaussian d), gain 8. Gains come from a design pilot on seeds 1000+ (`pilot_design.py`, not in the main data): I chose them so that naive sampling is about equally hard in both families (median log10 error about 1.1 at p = 1e-5). Seeds 0-23 per family are the main models.
- Targets: per model 6 target probabilities p* drawn log-uniformly in [3e-6, 1e-3] (seeded); the shift delta is found by bisection so that p = E[sigmoid(d - delta)] equals p* in the brute-force histogram. Ground truth: 2^26 samples, 8 chunks, histogram of d (bin width 0.005), standard error from the chunks. A target with relative standard error above 0.15 is excluded (count reported).
- Estimators, each with exactly 2^14 forward passes (the gradient method counts its 100 gradient steps against the budget):
  - `naive`: mean of sigmoid(d - delta).
  - `gld`: Gaussian logit-difference extrapolation: fit a normal to d from the naive samples, integrate sigmoid(d - delta) under it (80-point Gauss-Hermite).
  - `ce_is`: cross-entropy importance sampling, diagonal Gaussian proposal, 4 rounds, smoothing 0.7, final-round estimate with likelihood-ratio weights.
  - `grad_is`: gradient importance sampling: 100 Adam steps (lr 0.1) maximising log f(x) - |x|^2/2 from x = 0, proposal N(x*, I), remaining passes as samples.
  - `const` (baseline, no sampling): the mean of log10 p over the other models' targets in the same family (leave-one-model-out). It knows the typical level but not the model.
- 10 repeats per estimator and target. Score per target: median over repeats of |log10(p_hat / p)|, with p_hat floored at 1e-12; also the share of repeats within a factor 2.
- Rare targets: true p < 1e-4. All tests use rare targets only.
- Intervals: cluster bootstrap over models (10,000 resamples, seed 20261202), 97.5% two-sided (2.5% tails).

## Hypotheses and verdict rules
- H1 (importance sampling wins in family D): the mean paired difference (score of the other minus score of the IS method) has lower bound above 0 for all three of: naive - grad_is, gld - grad_is, naive - ce_is. Otherwise "not supported".
- H2 (Gaussian extrapolation is barely better than a constant, as Wu and Hilton found for their GLD, family D): const - gld has lower bound above 0.25 -> "GLD clearly better"; upper bound below 0.25 -> "GLD not clearly better"; else inconclusive.
- H3 (Gaussianity matters): (gld - grad_is) in D minus (gld - grad_is) in L has lower bound above 0 -> supported; upper bound below 0 -> opposite; else inconclusive.
- Exploratory, no verdict: within-factor-2 shares, results by probability bin, ce_is vs grad_is.

## AI-strength evaluation fixed in advance
1. Literature label: task type T6 (small ML experiment), see `../../open-questions-ai-fit/capability-map.md`.
2. My forecasts below (written before the main run; I had seen only the design pilot, which printed naive errors for 3 gains).
3. Planted-defect tests in `tests/test_q1_rare_output.py`: ground truth against an analytic Gaussian case, all four estimators on a moderate case, and a deliberately broken importance sampler (no likelihood ratio) that the test must flag.
4. Log of my own errors during the study (`deviations.md`).

## My forecasts (80% intervals for the mean score over rare targets, log10 error; probabilities for verdicts)
| Quantity | Family D | Family L |
|---|---|---|
| naive | [0.4, 3.0] | [0.4, 3.0] |
| gld | [0.3, 2.5] | [0.02, 0.5] |
| ce_is | [0.1, 1.5] | [0.1, 1.5] |
| grad_is | [0.05, 1.0] | [0.05, 1.0] |
| const | [0.2, 0.8] | [0.2, 0.8] |

Verdict probabilities: H1 supported 0.65; H2 "GLD clearly better" 0.35; H3 supported 0.70. Scoring afterwards: coverage of the 10 intervals (80% intervals should cover about 8 of 10) and Brier score of the three verdict probabilities.

## Known limits (stated before the data)
- Random (untrained) networks on Gaussian inputs with large output gain are an artificial stand-in for language models; any ranking may not transfer.
- One baseline family of estimators, hand-built by me; Wu and Hilton's QLD and Metropolis-Hastings sampler are not reimplemented, so this is not a replication of their ranking, only of its first and last member.
- Targets are drawn from a probability range I chose; the "rare" cut at 1e-4 is mine.

## Amendment 1 (2026-12-02, before any valid main data existed)
The first main run was stopped after 12 target records because of my ground-truth bug (histogram range too narrow; details in `deviations.md`); its output is kept only in `../scratch-invalid/` and is not used. Changes: histogram range [-400, 400], bin width 0.02, a guard that raises if d reaches the top of the range, a test that fails on the old range. The design pilot was re-run with the fixed code: the naive-sampling difficulty at p = 1e-5 is unchanged (family D gain 30: 1.08; family L gain 8: 1.17 median log10 error; other gains tried: D 1, 3, 10; L 3, 15), so the gains 30 and 8 stay. Everything else in this spec, including the forecasts, is unchanged.
