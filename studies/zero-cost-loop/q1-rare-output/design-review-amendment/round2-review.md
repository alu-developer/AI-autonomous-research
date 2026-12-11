# Round 2 review: Q1 amendment 2 (revised) and Q2 amendment 1 (revised)

Summary: the round-1 majors are fixed.
- Q1: the wide bracket works on the pilot models that broke in round 1, and the stronger v2 test now catches a disabled Adam.
- Q2: the threshold sensitivity is withdrawn. `analysis_v2.py` matches the amendment exactly.

What is left is minor and only affects reporting. None of it needs a change to the run.

## Problems

1. **The v1 to v2 change of grad_is is now confounded with the change of target set.**
   Severity **minor**. Categories: confounds (7), fair comparison (5).
   - Evidence: `run_main_v2.py` changes two things at once: the bracket ([-60, 60] to [-400, 400]) and grad_is (v1 to v2). The original targets that sat at the bracket now get new deltas. In the pilot, for example:
     - L 1006 j3: delta 60.00 to 84.14, p 2.6e-4 to 3.4e-6;
     - D 1007 j2: 60.00 to 73.52.
   - So the rare set changes. It gains targets from the heaviest-tailed models: L 1006 goes from 0 to 5 rare targets, L 1007 from 0 to 6, and D 1007 from 1 distinct target to 6. These are targets where naive and ce_is do worst: ce_is scores 4 to 6.7 decades on them, and naive scores up to 4.9.
   - The v2 means of naive, gld and ce_is will therefore move against the original results even though those estimators did not change. "grad_is v2 vs grad_is v1" cannot be read off original vs v2.
   - Fix (no rerun needed):
     - (a) state in the results that every estimator's numbers change because the target set changes;
     - (b) report v1 vs v2 only on the targets that were not clipped in the original run. Their deltas agree (pilot: `delta_old == delta` on every unclipped target), so the stored v1 values and the new v2 values refer to the same targets.

2. **No reproduction check of the unchanged estimators.**
   Severity **minor**. Category: code vs spec (8).
   - Evidence: the amendment says the rerun uses "all four estimators ... with their frozen seeds, same models and target draws". `run_main_v2.py` builds its seeds as `[MASTER_SEED, seed, j, ei, r]`, with ei following the dict order naive, gld, ce_is, grad_is, which is the same as `h.ESTIMATORS`. So on unclipped targets, the v2 values of naive, gld and ce_is should equal the stored values up to the last bits of delta. Nothing checks this, and it is the cheapest guard against a seed or ordering slip.
   - Fix: after the run, compare v2 with stored naive, gld and ce_is on unclipped targets (relative tolerance about 1e-9) and report the count of mismatches.

3. **The H2 constant baseline is now a pure function of the target-drawing design.**
   Severity **minor**. Category: construct validity (4).
   - Evidence: with the wide bracket, p equals the drawn p* (pilot: all 48 targets hit p*). So `const` (the leave-one-model-out mean of log10 p) is about the mean of a log-uniform draw on [3e-6, 1e-3], which is -4.26. Its expected error on rare targets is then (1.262^2 + 0.261^2) / (2 × 1.523) ≈ **0.55 decades** in closed form, whatever the network.
   - H2 therefore reduces to "is GLD's mean rare error below about 0.3 decades?". In the pilot, GLD's mean rare score is 2.31 (D) and 1.77 (L), so the new "GLD worse than constant" label will almost surely fire. That is correct, but the reader should know that the baseline encodes the target range, not anything about the model.
   - Fix: add one sentence to the H2 report giving the constant's design-implied error (about 0.55).

4. **The Q2 reading labels are unconditional, and verdict words are still printed.**
   Severity **minor**. Categories: construct validity (4), code vs spec (8).
   - Evidence: `analysis_v2.py` hard-codes `"H2": "not applicable: fails only through gxi_signed on MAJ ..."` without checking that the other four MAJ methods have lower bound > 0.9. In round 1's pilot they did (all 1.0), so the label is very likely true, but the code does not verify it.
   - `out["H1"]`, `out["H2"]` and `out["H3"]` still hold "supported" or "not supported" next to the "not applicable" readings. On my synthetic data the output was `'H1': 'supported'` next to `reading.H1 = 'not applicable'`.
   - The Q1 `H1_note` is unconditional in the same way.
   - Fix: compute the label from the numbers (for example "H2 fails only through gxi_signed" if `all(lb > 0.9 for the other four)`, otherwise print which methods fail), and rename the verdict keys to `frozen_rule_output` so that nobody quotes them as findings.

5. **Superseded text is still in the body of Q1 amendment 2.**
   Severity **minor**. Category: rules left open (8).
   - Evidence: change 2 (reuse stored targets, `--no-clipped`), change 5 (the old test description) and the forecast "H1 supported 0.15" are still written as current rules. They are only withdrawn at the end, under "Revision".
   - Fix: strike them through or add "(withdrawn, see Revision 1)" inline, so the results writer cannot follow the old rule.

6. **A model whose targets are all excluded would not appear in `per_model_rare`.**
   Severity **minor** (practically negligible). Category: code vs spec (8).
   - Evidence: `per_model_rare` iterates over seeds in `S[f]`, which is built from non-excluded targets only. On synthetic data where all 6 targets of seed 3 were excluded, seed 3 was missing from the dict.
   - In the pilot the largest relative standard error is 0.074, against a cut of 0.15, so no exclusions are expected.
   - Fix: iterate over `range(24)` and also report excluded targets per model.

Round-1 items checked as resolved:
- Q1:
  - 1: bracket fixed, verified by pilot.
  - 2: H1 note added.
  - 3: H2 label added.
  - 4: both widths reported; the `--alpha95` run uses the same RNG stream.
  - 5: the test now fails with steps = 0, verified.
  - 6: moot.
  - 7: H3 has no verdict.
  - 8: forecasts are not scored.
- Q2:
  - 9: the ceiling is acknowledged and the verdicts are labelled "not applicable".
  - 10 to 14: moot, because the sensitivity analysis and `rerun_scores.py` are withdrawn.

## Checks you ran
All in /tmp/rs-dr5/scratch. Pilot seeds 1000+ only; the main experiment was not run.

- **`q1/pilot_v2.py FAM SEED 5`** (uses `run_main_v2.delta_for_p_wide` and `EST`, 2^26 ground truth, R = 5) on D 1000, 1001, 1002, 1007 and L 1000, 1004, 1006, 1007. These include the models round 1 flagged.
  - Every target reaches its p*, with delta inside [-400, 400]. The largest delta is 84.1, against d_max of up to 114.
  - No target is at the bracket and none is excluded. The largest relative standard error is 0.074, and the smallest number of samples above delta is 198.
  - Each estimator used exactly R × 2^14 calls (asserted).
  - Rare targets per model:
    - D: 1000: 3, 1001: 5, 1002: 2, 1007: 6;
    - L: 1000: 3, 1004: 2, 1006: 5, 1007: 6. In round 1, L 1006 and L 1007 had 0.
  - Mean score on rare targets:

    | Estimator | D (16 targets) | L (16 targets) |
    |---|---|---|
    | naive | 1.74 | 1.90 |
    | gld | 2.31 | 1.77 |
    | ce_is | 2.84 | 2.94 |
    | grad_is v2 | 0.29 | 0.02 |

  - On every unclipped target, the old delta equals the new one to the printed precision.
- **`q1/indep.py`** reruns the ground truth for L 1006 with an independent sample stream. At all 6 new deltas, the ratio to the original estimate is between 0.996 and 1.026, with |z| ≤ 0.81. At this budget the brute force is accurate even at the far-tail deltas that the wide bracket produces.
- **The new v2 test**, adapted with a symlinked repo layout in `q1/t` and `q1/mut`:
  - it passes on the packet code;
  - on a copy with `STEPS = 0` it fails ("steps=0: test fails as intended").
- **`q2smoke/`** runs Q2 on synthetic `q2.jsonl` with 40 models per type.
  - With ALPHA set to 0.025, `analysis_v2.py` reproduces the frozen `analysis.py` `mean_auroc` exactly (`True`). Only the quantile and the H3 resample count change, as the amendment says.
  - The output still carries `'H1': 'supported'` next to `reading.H1 = 'not applicable'`.
- **`q1smoke/`** runs Q1 `analysis_v2.py` on synthetic `results_v2`.
  - Both widths run.
  - All labels are emitted.
  - Seed 3, whose targets were all excluded, is missing from `per_model_rare`.
- **Closed form:** for log10 p* ~ U[-5.523, -3], the constant is -4.261, and its mean |error| on rare targets is (1.262² + 0.261²) / (2 × 1.523) = 0.545.

## Files opened
- /tmp/rs-dr5/packet/round1-review.md
- /tmp/rs-dr5/packet/q1/spec.md, amendment-2.md, design-review-amendment-2.md, harness.py, run_main.py, run_main_v2.py, rerun_grad_is.py, analysis.py, analysis_v2.py, test_q1_rare_output.py
- /tmp/rs-dr5/packet/q2/spec.md, amendment-1.md, harness.py, analysis.py, analysis_v2.py
- My own scratch files in /tmp/rs-dr5/scratch: copies of the packet code, pilot scripts and outputs.

## Verdict
**Run as is.** The revisions fix every round-1 major, and the Q1 run script and both `analysis_v2.py` files match their amendments. The remaining items (1 to 6) are reporting and labelling fixes that can be made in the analysis and write-up without changing the run.
