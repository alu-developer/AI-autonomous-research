# Q2 spec (frozen before the main run): do attribution methods recover the known relevant inputs of tiny trained networks?

Frozen 2026-12-02. Side path of the framework (see Q1 spec). Question, decision sentence and gates: `../loop-plan.md` (Q2; honest expectation: low novelty, the weakest of the three candidates). Cost: 0 EUR. Machine-computed, single AI author, not human-reviewed.

## Question
For networks trained on boolean functions of 10 input bits (+1/-1) whose relevant bits are known by construction, how well does each of five input-attribution methods rank the relevant bits above the irrelevant ones, by function type?

## Setting (all fixed)
- Function types: AND (3 relevant bits), MAJ (majority of 3), XOR3 (product of 3), MIX (4 relevant bits: if x_c = +1 then x_a * x_b else x_d). The relevant bits are drawn per model (seeded).
- Model: 10 -> 32 tanh -> 1 logit, trained on all 1024 inputs (full batch, logistic loss, Adam lr 0.02, 6000 steps, seeds fixed). A model that does not reach 100% training accuracy is excluded (count reported). 40 seeds per type (160 models). Because the whole input space is the training set, "relevant" is exactly the set the function depends on.
- Methods (score per input bit): `gxi_abs` mean over inputs of |grad x input|; `gxi_signed` |mean over inputs of grad x input| (the classic average first-order effect); `ig_abs` mean |integrated gradients| (baseline 0, 20 steps); `ablate0` mean |change of logit when the bit is set to 0|; `permute` mean accuracy drop when the bit's column is permuted across samples (5 permutations).
- Metric per model: AUROC of the scores for relevant vs irrelevant bits (ties count 1/2); also whether the top-k bits are exactly the relevant set.
- Intervals: bootstrap over models (10,000 resamples, seed 20261202), 97.5% two-sided.

## Hypotheses and verdict rules
- H1 (average-then-abs attribution fails on XOR): for XOR3, the mean AUROC of `gxi_signed` has upper bound below 0.75 AND that of `permute` has lower bound above 0.9.
- H2 (everything works on a monotone function): for MAJ, all five methods have a lower bound above 0.9.
- H3 (the benchmark discriminates methods only on interaction-heavy functions): spread = max - min over methods of the mean AUROC; (mean spread of XOR3 and MIX) minus (spread of MAJ) has lower bound above 0.2 -> supported; upper bound below 0.2 -> not supported; else inconclusive.
- Exploratory, no verdict: top-k exact recovery, AND type, other pairs of methods.

## AI-strength evaluation fixed in advance
Literature label T6 (`../../open-questions-ai-fit/capability-map.md`); my forecasts below; planted-defect tests in `tests/test_q2_attribution.py` (hand-built network with a known answer for all methods, a sign-flip bug the AUROC check must catch, tie handling, training reaches 100% on a check task); my own errors logged in `deviations.md`.

## My forecasts (80% intervals for mean AUROC; probabilities for verdicts)
| Type | gxi_abs | gxi_signed | ig_abs | ablate0 | permute |
|---|---|---|---|---|---|
| XOR3 | [0.75, 1.0] | [0.35, 0.80] | [0.70, 1.0] | [0.60, 1.0] | [0.90, 1.0] |
| MAJ | - | [0.90, 1.0] | - | - | [0.90, 1.0] |
| MIX | - | [0.50, 0.90] | - | - | [0.85, 1.0] |

H1 supported 0.50; H2 supported 0.60; H3 supported 0.40. Scoring afterwards: coverage of the 9 intervals and Brier score of the three verdict probabilities.

## Known limits (stated before the data)
Training on the whole input space removes generalisation, so this is a clean ground-truth test but not like real models. Tiny width-32 networks; one architecture. Methods are standard textbook attribution, not circuit discovery (ACDC, EAP), which InterpBench covers.
