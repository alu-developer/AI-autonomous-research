# Q2 rerun spec: same question, harder material and more models, as the go/no-go gate demands (frozen before the main run)

Written 2026-12-14 at the author's request: rerun the free studies that ended inconclusive, through the full current framework (`docs/rules.md`, including the step 3 go/no-go gate of PR 12). Cost: 0 EUR (CPU only). Status of every result: machine-produced, not reviewed by a human expert.

## Question (unchanged from `../../zero-cost-loop/q2-attribution-ground-truth/spec.md`)
For tiny networks trained on boolean functions of 10 input bits (+1/-1) whose relevant bits are known by construction, how well does each of five input-attribution methods (`gxi_abs`, `gxi_signed`, `ig_abs`, `ablate0`, `permute`, definitions unchanged) rank the relevant bits above the irrelevant ones, by function type (AND, MAJ, XOR3, MIX)? Decision sentence (original): if the benchmark cannot tell the methods apart, it should not be used to rank them.

## What the original left undecided
The original (40 models per type, trained on all 1,024 inputs, uniform inputs) sat at the ceiling: four of five methods had AUROC 1.000 everywhere. `gxi_signed` was exactly uninformative on MAJ and XOR3 by a symmetry proof (odd functions on a symmetric cube). So H1-H3 were fixed by a proof plus the ceiling, not by data (amendment 2).

## Gate on the original design
Pilot = the original 160 models. Every type/method cell except `gxi_signed` is at AUROC 1.000 with no spread, and `gxi_signed` on MAJ/XOR3 is 0.5 by proof. The gate counts outcomes at a ceiling as undecided, so all three primary hypotheses fail it (0% decisive in any resample of that pilot: the verdicts cannot depend on the data). Remedy demanded: harder material.

## What changes (only what the gate demands)
1. **Harder material, calibrated before the main run** (`harness_q2_rerun.py`, `pilot_q2_rerun.py`, `calibrate_q2_rerun.py`; the rule was committed in 7e5baa6 before the pilot ran). Two changes, both from the original study's own "proposed next step": inputs are biased (each bit +1 with probability 0.7, which also removes the symmetry that made `gxi_signed` zero by proof), and the net is trained on `m_train` inputs drawn from that distribution, with attributions computed on a fresh evaluation sample of 1,024 inputs. Network, optimiser, steps, methods and the AUROC metric are the original code. Rule: the largest `m_train` in {256, 128, 64, 32} with at least 2 of 5 methods at pooled mean AUROC <= 0.95 and at most 50% exclusions per type. Pilot (seeds 500-519, 20 per type; `results/calibration.json`): only `m_train` = 32 qualifies (pooled: gxi_abs 0.90, gxi_signed 0.74, ig_abs 0.86, ablate0 0.93, permute 0.995; no exclusions; evaluation accuracy 0.84). At 64 and above, 4 of 5 methods are at or above 0.97.
2. **H1 and H2 get an "inconclusive" zone** (the original rules had only supported / not supported, so a near-threshold result could not be told from a decided one):
   - H1 (XOR3): supported if `gxi_signed` upper bound < 0.75 and `permute` lower bound > 0.9; not supported if `gxi_signed` lower bound >= 0.75 or `permute` upper bound <= 0.9; else inconclusive.
   - H2 (MAJ): supported if all five methods have lower bound > 0.9; not supported if any method has upper bound < 0.9; else inconclusive.
   - H3: unchanged (spread = max - min over methods of mean AUROC; mean spread of XOR3 and MIX minus spread of MAJ: lower bound > 0.2 supported, upper bound < 0.2 not supported, else inconclusive).
3. **More models.** Gate (`gate_q2.py`, `gate_results.json`): expected world per hypothesis = a type-stratified bootstrap replicate of the calibration pilot whose deciding margin sits at the 60%-interval bound nearer the threshold (safeguard; real records, nothing invented); 200 simulated main runs per size, frozen analysis with 2,000 resamples.

   | models per type | H1 decisive | H2 decisive | H3 decisive (expected world) |
   |---|---|---|---|
   | 20 | 100% | 76% | 28% |
   | 40 (original size) | 100% | 98% | 46% |
   | 80 | 100% | 100% | 76% |
   | 160 | 100% | 100% | 98% |

   Chosen: **160 models per type** (640 models), seeds 1000-1159.
4. Intervals at the stated level (1.25% / 98.75%), bootstrap stratified by type, 10,000 resamples, seed 20261214 (`analysis_q2_rerun.py`). Exclusion as in the original: training accuracy < 1.0 (counts reported).

## Forecasts (before the main run; the pilot is known to me)
- H1 supported 0.9; H2 not supported 0.9; H3 not supported 0.75, inconclusive 0.15, supported 0.10.
- 80% intervals for mean AUROC: XOR3 gxi_signed [0.45, 0.65]; XOR3 permute [0.97, 1.0]; MAJ gxi_signed [0.62, 0.80]; MIX ablate0 [0.75, 0.90].

## Known limits (stated before the run)
- The calibration chose the hardest setting on the grid; methods now separate, but on a benchmark whose difficulty I tuned until they did. Rankings are specific to 32 training inputs, bias 0.7, width 32, tanh.
- With 32 training inputs out of 1,024, a net may genuinely use irrelevant bits (it fits a function consistent with the training set, not the target). A low AUROC then measures the net, not the method. All methods share this; `permute` uses the true labels of the evaluation sample, so it measures accuracy loss against the target function and is favoured by construction when the net generalises imperfectly.
- `gxi_signed` still measures the network's curvature off the cube for a smooth net (amendment 2 limit); with biased inputs its expectation is no longer zero by symmetry, but it remains a weak attribution.
- Same 5 textbook methods; no circuit-discovery methods; tiny networks.
- Hindsight: the original results and the pilot are known to me.

## v2: after blind design review round 1 (before any main-run data; log `design-review.md`)
The reviewer found two critical problems; both hold.
- **The target's support is not the net's ground truth at `m_train` = 32.** Checked with the reviewer's script (exact flip influence of each bit on the net's sign over the weighted cube, seeds 90000-90019): MIX, the bits the net actually uses differ from the target's (an oracle that is perfectly faithful to the net scores AUROC 0.82 against the target's relevant bits; evaluation accuracy 0.75). So low AUROC at m = 32 measures how well the net generalised, not the method.
- **H3 is decided by `gxi_signed`** (the method the original study's amendment 2 already called meaningless here): it is the minimum method on MAJ, XOR3 and MIX in the pilot, and the verdict flips from "not supported" to "supported" when it is left out (reviewer's simulation, 200/200 each way).
Fix tried (rule committed before its pilot, `calibrate_v2_q2_rerun.py`, commit 090249f): count a model only if it computes the target (training accuracy 1.0 and exact weighted cube accuracy >= 0.99), judge the ceiling on the four methods other than `gxi_signed`, per type, over m_train in {32, 48, 64, 96, 128}, 30 pilot seeds per type (600-629; `results/pilot_v2.jsonl`, `results/calibration_v2.json`).
**Result: no setting qualifies.** In every cell where some models compute the target, all four methods (gxi_abs, ig_abs, ablate0, permute) have mean AUROC >= 0.984 on every type (MIX at 128: 1.000; XOR3 at 48: >= 0.984), and MIX models compute the target only at m >= 96 (17% retained at 96, 53% at 128). Method differences appear only in models that do not compute the target, where they are not attribution failures.
**Consequence under rules step 3:** no primary hypothesis can be made decisive on valid material in this design family, so the study is **not run as designed** (no main run; nothing is spent). The original decision sentence is answered by the calibration pilots, labelled as pilot evidence, not a preregistered finding: this tiny boolean benchmark cannot rank these attribution methods, and the ceiling is not caused by training on the full cube: making training harder either leaves the methods at the ceiling (when the net computes the target) or breaks the ground truth (when it does not). A useful Q2 needs a different ground truth (for example each net's own exact flip influence), which is a new question for the author to choose.
