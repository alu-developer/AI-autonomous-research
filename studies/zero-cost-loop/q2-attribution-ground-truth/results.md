# Q2 results (machine-computed from `results/q2.jsonl` by the frozen `analysis.py`; not human-reviewed)

160 models (40 per type), none excluded (all reached 100% training accuracy). Intervals: 97.5% bootstrap over models.

## Mean AUROC (relevant vs irrelevant bits)
| Type | gxi_abs | gxi_signed | ig_abs | ablate0 | permute |
|---|---|---|---|---|---|
| AND | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| MAJ | 1.000 | **0.733** [0.656, 0.810] | 1.000 | 1.000 | 1.000 |
| XOR3 | 1.000 | **0.824** [0.755, 0.882] | 1.000 | 1.000 | 1.000 |
| MIX | 1.000 | 0.989 [0.981, 0.995] | 1.000 | 1.000 | 1.000 |

Top-k exact recovery: 100% for four methods in all types; `gxi_signed` 28% (MAJ), 33% (XOR3), 78% (MIX), 100% (AND).

## Verdicts by the frozen rules
- H1 (average-then-abs attribution fails on XOR, permutation works): **not supported**. `gxi_signed` on XOR3 is 0.824, upper bound 0.882, above the 0.75 limit; it is clearly worse than the others but not at chance.
- H2 (all methods work on MAJ): **not supported**, because of `gxi_signed` (0.733); the other four are perfect.
- H3 (the benchmark discriminates methods only on interaction-heavy functions): **not supported, opposite direction**: spread XOR3/MIX minus MAJ = -0.17 [-0.25, -0.09]. The largest gap between methods is on MAJ.

## What this says (narrow)
1. On these tiny networks, four of five standard methods recover the relevant bits perfectly in all 160 models. The only method that separates itself from the rest is the one that averages signed contributions before taking the absolute value, and it fails worst on majority, not on XOR.
2. So a benchmark built on exhaustively trained boolean networks cannot rank four of the five methods: it has a ceiling effect. By the decision sentence in the loop plan ("if all methods succeed everywhere, the tiny-boolean setting cannot discriminate methods and should not be used"), the answer for this setting is: it discriminates one method from the others and nothing else.
3. This does not say anything about circuit-level methods or real models. Training on the whole input space makes the network's dependence on the relevant bits exact and large; harder settings (sparse training data, redundant circuits, correlated distractors) are where methods should separate.

## Limits
Single architecture (10-32-1 tanh); the ground truth is "the function depends on these bits", not "the network implements it this way"; textbook methods only.
