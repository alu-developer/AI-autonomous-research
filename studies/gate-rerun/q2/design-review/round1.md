# Design review: Q2 rerun (`studies/gate-rerun/q2/spec.md`)

## Problems

1. **The target's support is no longer the ground truth for the network, so a low AUROC measures how well the net generalised, not how good the method is**
   - Severity: **critical**
   - Category: construct validity, confound (applies to H1, H3 and the question as a whole)
   - Evidence: at `m_train` = 32 the nets do not learn the target. Pilot evaluation accuracy is 0.72 on XOR3 and 0.74 on MIX (0.94 on AND, 0.96 on MAJ). Across the 20 XOR3 pilot models, per-model AUROC tracks evaluation accuracy: r = 0.75 for gxi_abs, 0.66 for ig_abs and 0.73 for ablate0 (MIX: 0.58, 0.54, 0.69). I computed an exact, perfectly faithful "oracle" for each net on my own seeds 90000-90029: for each bit, the probability under the p = 0.7 distribution that flipping it changes sign(net). Ranked against the target's support, this oracle reaches AUROC 0.959 on XOR3 (27% of nets below 1) and only **0.817 on MIX** (77% of nets below 1). On MIX the largest influence of an irrelevant bit (0.297 on average) is above the smallest influence of a relevant bit (0.160). So on MIX a method that reports exactly what the net does scores about 0.82. The question ("how well does each method rank the relevant bits") and the decision sentence assume a known ground truth, and that no longer holds. The spec's "Known limits" names this, but the hypotheses and the reading of results do not account for it.
   - Fix: define ground truth per network, for example the exact flip-influence on the 1,024-point cube, which is cheap. Then score methods against it, or keep only models whose cube accuracy against the target is at least 0.99. Alternatively, raise `m_train` and instead make the task harder in ways that keep the net equal to the target (label noise, more relevant bits, correlated inputs). Report the oracle's own AUROC beside every method.

2. **`permute` is favoured by its access to the true labels, so its "working" leg in H1 and its role as the maximum in H3 reflect that access, not attribution quality**
   - Severity: **major** (critical for H3, combined with item 3)
   - Category: fair comparison, construct validity
   - Evidence: on seeds 90000-90019 I ran the same `permute` code twice, once against the true labels and once against the net's own predictions. MIX AUROC: 0.992 with true labels, **0.848** with the net's own predictions. XOR3: 1.000 against 0.962. With true labels, `permute` scores above the exact oracle of item 1 (MIX 0.963 against 0.817), which a method that explains the net cannot do. `permute` is the maximum method in the H3 spread for XOR3 and MIX, and it is H1's "works" condition.
   - Fix: compute `permute` against the net's own predictions (fidelity), or drop it from the spread and from H1. Keep the label version as an exploratory number.

3. **The H3 statistic reduces to the gap between `gxi_signed` and `permute`, and its verdict flips depending on whether `gxi_signed` is included**
   - Severity: **critical**
   - Category: construct validity, discrimination
   - Evidence: in the pilot the minimum method is `gxi_signed` for MAJ, XOR3 and MIX. The maximum is `permute` (XOR3, MIX) or a method tied at 1.0 (MAJ). The MAJ spread of 0.295 comes entirely from `gxi_signed`: the other four methods are all at 1.000 on MAJ. Spread difference on the pilot, with 200 simulated main runs at n = 160 (the frozen rule at 97.5%):
     - all 5 methods (frozen rule): 0.064, "not supported" in 200 of 200 runs;
     - without `gxi_signed`: 0.270, **"supported" in 200 of 200 runs**;
     - with only `gxi_signed` and `permute`: 0.064, identical to the frozen rule.

     The amendment-2 results already call `gxi_signed` "not a meaningful attribution in this setting at all". H3 asks whether the benchmark discriminates methods only on interaction-heavy functions. Among the four meaningful methods the answer is clearly yes: they are all at 1.0 on MAJ and spread 0.70-1.0 on XOR3. The frozen statistic would report "not supported" because of one discredited method. The forecast (H3 not supported 0.75) and the gate's "98% decisive" are both about this artefact.
   - Fix: predefine H3 on the methods that are meaningful (exclude `gxi_signed`, and `permute` if it keeps label access), or use a statistic that is robust to one outlier method (for example the SD across methods, or a leave-one-method-out check that must agree). Run the gate again on the new statistic.

4. **H2 is decided by `gxi_signed` alone, and the other four methods are still at the ceiling on MAJ**
   - Severity: **major**
   - Category: ceiling, construct validity, discrimination
   - Evidence: pilot MAJ means are gxi_abs, ig_abs, ablate0 and permute all 1.000 with SD 0, and gxi_signed 0.705. On my seeds the four are at 0.997-1.000 and gxi_signed is 0.783. "Not supported" fires if any upper bound is below 0.9, so the verdict is fixed by the single method already called meaningless. The four meaningful methods have no room to fail: they sit at 1.0 with no spread, which is the same ceiling the gate was meant to remove. AND is also at 1.000 for all five methods. H2 "not supported" is therefore known before the run (the forecast is 0.9), and it says nothing about whether "everything works on a monotone function".
   - Fix: state H2 without `gxi_signed`, or relabel it "estimate only". Also admit that MAJ and AND remain at the ceiling for 4 of 5 methods: the calibration rule pooled AUROC over all types, so two types can stay at the ceiling while the rule is met.

5. **H1 tests neither "on XOR" nor the claimed averaging mechanism**
   - Severity: **major**
   - Category: construct validity, alternative explanations
   - Evidence:
     - With biased inputs the mechanism is gone for the target itself. For the multilinear target, E[x_i D_i f] = E[x_i]·E[D_i f]. That gives 0.4·0.16 = 0.064 for XOR3 bits, 0.4·0.42 = 0.168 for MAJ bits and 0 for irrelevant bits. So `gxi_signed` on the target ranks perfectly (AUROC 1) for any bias other than p = 0.5.
     - What remains is a small relevant signal against the irrelevant-bit term 0.4·E[g_i] of a net that generalises poorly. The size of that signal is set by the chosen bias of 0.7, not by any XOR-specific cancellation.
     - `gxi_signed` also fails on MAJ (pilot 0.705) and MIX (0.706), not only on XOR3 (0.555). H1 has no non-XOR contrast, which is the same defect amendment 2 identified ("equally true for MAJ").
     - H1 is decided by the pilot alone: the gate gives 100% "supported" already at n = 20. The permute leg sits at the ceiling (1.000, SD 0 in 20 pilot models and in 30 of my models) because of label access (item 2).
   - Fix: make H1 a contrast, for example gxi_signed(XOR3) minus gxi_signed(MAJ or AND) below a margin. Score it against the per-net ground truth of item 1. Use a fidelity `permute`. Otherwise, relabel H1 "estimate only".

6. **The calibration chose the edge of the grid; difficulty was tuned on the same functions, and the setting changes the question**
   - Severity: **major**
   - Category: premises, construct validity
   - Evidence: only `m_train` = 32, the smallest value on the grid, qualifies. At 64, three methods are at or above 0.97 when pooled. The rule looks only at method AUROC, never at whether the net learned the target (evaluation accuracy 0.72 on XOR3 at 32). Nothing checks that the material is hard for the methods rather than hard for the net. Also, the "fresh evaluation sample" is not held out: on my seeds, about **12%** of the evaluation draws are training points, because inputs are heavily biased (the all-+1 input alone has probability 0.028).
   - Fix: add a premise check to the rule (net accuracy against the target of at least 0.99), extend the grid in other directions of difficulty, and report how much the evaluation set overlaps the training set, or evaluate on the full cube weighted by the input distribution.

7. **The gate's expected worlds cannot represent the uncertainty for cells that are at the ceiling in the pilot**
   - Severity: **minor**
   - Category: power and thresholds
   - Evidence: the H1 margin is min(0.75 − g, p − 0.9). The pilot permute value for XOR3 is 1.0 with no variance, so every bootstrap replicate has a margin of exactly 0.1 and the "safeguard" shrinks nothing (`expected_margins.H1` equals `pilot_margins.H1` = 0.09999). With 0/20 failures, the true failure rate of permute could still be up to about 15% of models. The 100% figures for H1 and H2 come from 20 unique records resampled with replacement.
   - Fix: plant a nonzero failure rate in ceiling cells when building the expected world, or report the gate result for those cells as unknown.

8. **The verdict code never returns "ceiling", although the spec's logic depends on it**
   - Severity: **minor**
   - Category: rules left open
   - Evidence: in a synthetic world where every method is at 1.0, the frozen analysis returns H1 "not supported", H2 "supported", H3 "not supported". The spec says the gate counts outcomes at a ceiling as undecided, but `analysis_q2_rerun.py` has no ceiling check, so a ceiling outcome would be reported as decided.
   - Fix: add a ceiling or degenerate flag, for example when every model in a deciding cell is at 1.0 (or when `sanity.not_degenerate` fails on the per-model AUROC).

9. **Several rules for the main run are missing or do not match the spec**
   - Severity: **minor**
   - Category: code does not match spec, rules left open
   - Evidence:
     - (a) The `__main__` block of `analysis_q2_rerun.py` crashes with `KeyError('eval_acc')` if any job failed: `run_q2_rerun.one` writes error records without `eval_acc`. I reproduced this.
     - (b) Errors are silently counted as "excluded" in `n_excluded`.
     - (c) There is no rule for what happens if many models are excluded in the main run; the 50% limit applies only to the calibration.
     - (d) There are three primary hypotheses, but the spec states no multiplicity correction. `rules.md` step 2 requires one; 97.5% is inherited without justification.
     - (e) H2's "any of 5 upper bounds < 0.9" gives five chances to reach "not supported".
     - (f) `top_k_exact` breaks ties by bit index.
   - Fix: write `eval_acc` (or skip it) for error records and report errors separately from exclusions, set a stopping or exclusion rule for the main run, state the correction, and break ties at random or count them as half.

## Checks you ran
- **Pilot by type** (from `results/pilot.jsonl`, `m_train` = 32):
  - Evaluation accuracy: AND 0.940, MAJ 0.955, XOR3 0.720, MIX 0.739.
  - Correlation of per-model AUROC with evaluation accuracy on XOR3: gxi_abs 0.75, ig_abs 0.66, ablate0 0.73.
  - MAJ: four methods at 1.000 with SD 0. AND: all five at 1.000.
- **`scratch/oracle.py`** (seeds 90000-90029, real harness, exact flip-influence over the 1,024-point cube weighted by p = 0.7):

  | Type | Oracle AUROC (share of nets < 1) | gxi_abs | gxi_signed | ig_abs | ablate0 | permute | Accuracy vs target | Eval draws in training set |
  |---|---|---|---|---|---|---|---|---|
  | XOR3 | 0.959 (0.27) | 0.879 | 0.619 | 0.771 | 0.952 | 1.000 | 0.766 | 0.12 |
  | MIX | 0.817 (0.77) | 0.792 | 0.657 | 0.722 | 0.819 | 0.963 | 0.732 | 0.11 |
  | MAJ | 0.998 | 0.997 | 0.783 | 0.997 | 0.998 | 1.000 | 0.964 | 0.12 |

- **`scratch/perm.py`** (seeds 90000-90019): `permute` against true labels compared with the net's own predictions. MIX 0.992 against 0.848; XOR3 1.000 against 0.962.
- **`scratch/h3.py`** (pilot resampled to n = 160, 200 simulations, 2,000-resample analysis at 97.5%):
  - H3 with all 5 methods: 0.064, "not supported" in 200/200.
  - Without gxi_signed: 0.270, "supported" in 200/200.
  - Without gxi_signed and permute: 0.138, "not supported" in 200/200.
  - Only gxi_signed and permute: 0.064.
  - Spread minimum is gxi_signed in MAJ, XOR3 and MIX.
- **Analytic check:** E[x_i·D_i f] under p = 0.7 is 0.064 for XOR3, 0.168 for MAJ and 0 for irrelevant bits, so `gxi_signed` on the true target has AUROC 1.
- **Analysis edge cases** (synthetic records): an error record makes the `__main__` block raise `KeyError('eval_acc')`; an all-ceiling world gives H1 "not supported", H2 "supported", H3 "not supported".

## Files opened
- rules.md
- airesearch/discrimination.py
- airesearch/sanity.py
- studies/gate-rerun/q2/spec.md
- studies/gate-rerun/q2/harness_q2_rerun.py
- studies/gate-rerun/q2/run_q2_rerun.py
- studies/gate-rerun/q2/analysis_q2_rerun.py
- studies/gate-rerun/q2/calibrate_q2_rerun.py
- studies/gate-rerun/q2/pilot_q2_rerun.py
- studies/gate-rerun/q2/gate_q2.py
- studies/gate-rerun/q2/gate_results.json
- studies/gate-rerun/q2/tests/test_q2_rerun.py
- studies/gate-rerun/q2/results/calibration.json
- studies/gate-rerun/q2/results/pilot.jsonl
- studies/zero-cost-loop/q2-attribution-ground-truth/spec.md
- studies/zero-cost-loop/q2-attribution-ground-truth/harness.py
- studies/zero-cost-loop/q2-attribution-ground-truth/amendment-2-results.md

## Verdict
**Redesign.** The calibrated setting removes the known ground truth (a perfectly faithful oracle scores 0.82 on MIX). H2 and H3 are decided by the method the earlier study already discredited, and H3 flips to "supported" when that method is left out. H1's "works" leg rests on `permute`'s access to the true labels. So all three verdicts would reflect design artefacts rather than how well the methods attribute.
