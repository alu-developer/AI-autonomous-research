# Review of Q2 pre-registration (attribution methods on tiny boolean MLPs)

## Problems

1. **Four of the five methods sit at exactly AUROC 1.0 on every function type, so the study cannot compare the methods the question names**
   - Severity: **critical**. Categories: ceiling/floor, discrimination.
   - Evidence: I ran a pilot with the packet harness, using master seed 777 and seeds 1000-1039 so it does not overlap the main data: 40 models per type, 160 in all. `gxi_abs`, `ig_abs`, `ablate0` and `permute` had mean AUROC 1.000 with SD 0.000 and min 1.00 for AND, MAJ, XOR3 and MIX. Every one of the 160 models had AUROC exactly 1. None was excluded, and the median minimum margin was about 13-14 logits. `permute` gives exactly 0.0 for every irrelevant bit. The network is fit perfectly on the full cube and has no reason to use irrelevant bits, so any method that reacts to the bits the function uses separates them perfectly. The question asks about "four attribution methods ... by function type". On that question the answer is fixed before the run: all four succeed everywhere. The only arm that varies is `gxi_signed`, which the spec added.
   - Fix: add structure that can actually separate methods. Options: train on a sample instead of the full cube; use correlated distractor bits (for example an irrelevant bit equal to a relevant bit 80% of the time); use label noise; or use wider or overparameterised nets with weight noise. Alternatively, report a continuous metric that does not saturate, such as min(relevant score) / max(irrelevant score) on a log scale, or the fraction of total attribution mass on relevant bits. In either case, pilot it before freezing so that at least one of the four named methods falls below about 0.95.

2. **`gxi_signed` is close to zero by symmetry on any odd target (MAJ, XOR3). Its AUROC there reflects numerical bias drift, not "averaging cancels interactions"**
   - Severity: **critical** (H1, H2 and H3 all depend on this arm). Categories: construct validity, premises.
   - Evidence:
     - The spec calls `gxi_signed` "the classic average first-order effect". With ±1 inputs centred at 0 that is false. For any function that is linear in x_i, E[x_i ∂f/∂x_i] = 0: for f = w·x I get |mean(grad·x)| = 0 for all 10 bits.
     - MAJ and XOR3 are odd functions, and the network starts odd (b1 = 0, b2 = 0, tanh). The gradient of b1 therefore stays at zero up to rounding, so the trained net stays almost odd. Its gradient is then even, and E[x_i g(x)] is about 0 for every bit.
     - Measured on trained nets: |b1|max = 0.038 (MAJ) and 0.018 (XOR3), against 1.31 (AND) and 2.27 (MIX). On relevant bits `gxi_signed` is about 2e-4, while `gxi_abs` is 2 to 7, four orders of magnitude apart. AND and MIX are not odd, and there `gxi_signed` is 1-2.8 and works.
     - Pilot AUROC for `gxi_signed`: MAJ 0.624 [0.53, 0.72], XOR3 0.919 [0.88, 0.96], MIX 0.974, AND 1.000. This is the reverse of the forecast, which was MAJ [0.90, 1.0] and XOR3 [0.35, 0.80]. The ordering of AUROC between relevant and irrelevant bits is set by noise-level residuals. In MAJ, relevant bits have a median of 2.6e-4 and irrelevant bits 1.7e-4. It also drifts with training length: on MAJ it is 0.58 at 300 steps, 0.58 at 1000 and 0.69 at 6000 (20 seeds each).
     - So the arm measures "is the target an odd function". It does not measure "monotone vs interaction-heavy".
   - Fix: to test "averaging cancels on XOR", use |E[∂f/∂x_i]| (mean gradient) or the degree-1 Fourier coefficient |E[f·x_i]|. Even these rank well on XOR3 (pilot AUROC 0.975 and 0.956), because irrelevant bits contribute about 0 and AUROC ignores scale (see item 3). So also judge the arm on a magnitude criterion, for example score / `gxi_abs` scale < 0.01 counts as "missed". Alternatively, encode inputs as {0,1}, where grad·x is not killed by symmetry. Either way, state the premise and check it on pilot models.

3. **AUROC ignores scale, so even a "cancelled" averaged score of 1e-4 ranks relevant bits first**
   - Severity: **major**. Categories: discrimination, construct validity.
   - Evidence: XOR3 is the case where averaging should fail. There, |mean gradient| still gives AUROC 0.975 (15 pilot models), because irrelevant bits get essentially exactly 0. With 3 positive and 7 negative bits there are only 21 pairs, and any non-zero residual wins. The failure mode in H1's name ("fails on XOR") cannot show up as low AUROC unless irrelevant bits carry comparable noise.
   - Fix: add a detection metric with an absolute or relative threshold, for example: a relevant bit counts as found if its score is ≥ 10% of the largest score. Alternatively, add distractor noise so that a near-zero relevant score actually loses the ranking.

4. **H1's `permute` condition is trivially met, so H1 depends only on `gxi_signed` and fails for the reason in item 2**
   - Severity: **major**. Categories: discrimination, power.
   - Evidence: the bootstrap CI of `permute` on XOR3 was [1.0, 1.0] in the pilot, because every value is 1. Running the frozen `analysis.py` on the pilot records gives H1 = "not supported", because the `gxi_signed` upper bound is 0.956, above 0.75. The "not supported" comes from the odd-function artifact, not from evidence that averaged attribution works on XOR.
   - Fix: replace the arm and metric as in items 2 and 3. Drop the trivial conjunct, or keep it only as a sanity check.

5. **H2 is decided by `gxi_signed` alone and returns "not supported" for an unrelated reason**
   - Severity: **major**. Category: construct validity.
   - Evidence: in the pilot the MAJ lower bounds were 1.0 for 4 methods and 0.53 for `gxi_signed`, so the frozen code returns H2 = "not supported". MAJ is monotone, but the failure comes from MAJ being odd with ±1 inputs. The name "everything works on a monotone function" would be reported as falsified for that reason.
   - Fix: restrict H2 to the four named methods, which would then pass trivially (see item 1), or fix the estimator.

6. **H3 reduces to a single-method contrast, and its "not supported" branch also absorbs a reversed effect**
   - Severity: **major**. Categories: construct validity, rules left open.
   - Evidence: four methods are exactly 1.0, so spread = 1 − mean AUROC(`gxi_signed`) in every type. H3 therefore asks whether `gxi_signed` is worse on XOR3 and MIX than on MAJ. Running `analysis.py` on the pilot gives H3_spread_diff = −0.323 [−0.418, −0.227], which is "not supported". The effect is significantly in the opposite direction, and the three-way rule does not mark that. The claimed reading, "the benchmark discriminates only on interaction-heavy functions", is not what is measured. Also, max − min over noisy means is biased upward; that bias is small here but would matter once arms vary.
   - Fix: define spread over the four named methods. Add an explicit "reversed" outcome. Consider a pairwise-difference statistic instead of max − min.

7. **The planted-defect test for `gxi_signed` passes only because of floating-point rounding**
   - Severity: **major** (the AI-strength evaluation relies on it). Categories: code does not match spec, premises.
   - Evidence: `test_hand_built_network_gives_perfect_auroc_for_all_methods` uses f = 2·tanh(x_3). For it, `gxi_signed` is 0 for every bit in exact arithmetic. The computed value for bit 3 is 2.17e-19 against exact 0.0 for the others, so AUROC = 1.0. Running the same net with the relevant bit at index 0 or 1 gives 0.0 vs 0.0, so AUROC = 0.5 and the test would fail. The test therefore did not catch the estimator problem in item 2; it hid it. `test_planted_bug_reversed_scores_is_caught` only negates the scores, so it checks the AUROC function and not any estimator. The "check task" for training is MAJ at 3000 steps, which is easy. Also, `sys.path` points to `../studies/zero-cost-loop/q2-attribution-ground-truth`, which does not match the packet layout.
   - Fix: use a hand-built net with a known non-zero answer for every method. Test several relevant-bit positions. Plant a wrong estimator, for example abs-then-mean swapped, and check that the test catches it.

8. **The interval level in the code does not match the spec**
   - Severity: **minor**. Category: code does not match spec.
   - Evidence: the spec says "97.5% two-sided". The code uses `ALPHA = 0.025` and takes the 0.025 and 0.975 quantiles, which is a 95% two-sided interval. The spec says 10,000 resamples, but H3 uses `BOOT // 10` = 1,000.
   - Fix: state 95% two-sided, or 97.5% one-sided bounds, and match the code. Use 10,000 resamples for H3, or document the reduction.

9. **The question and the spec do not match on methods, and the ablation definition is unclear**
   - Severity: **minor**. Category: construct validity.
   - Evidence: question.md names four methods. The spec has five, and the extra `gxi_signed` is the only one that drives the verdicts. "Single-input ablation" is implemented as setting the bit to 0, which is off the input distribution for ±1 data, not as flipping the bit. The spec also says IG uses 20 steps; the code uses a midpoint rule, which is fine but not stated.
   - Fix: list the method set in question.md. Justify the zero baseline, or add an ablation that flips the bit.

10. **The decision sentence is not encoded in any verdict rule**
    - Severity: **minor**. Category: rules left open.
    - Evidence: the decision is "if all methods succeed everywhere, the tiny-boolean setting ... should not be used". No hypothesis tests "all four named methods ≥ 0.95 on all types". According to the pilot, that is the actual outcome.
    - Fix: add that as a pre-registered rule (H0).

11. **The training premise holds but was not checked before freezing**
    - Severity: **minor**. Category: premises.
    - Evidence: 160 out of 160 pilot models reached 100% training accuracy, with median minimum margin above 12. Exclusion bias is therefore not a concern. The very large margins, though, are what cause the saturation and ceiling effects in items 1-3.
    - Fix: none needed for exclusions. Report margins.

## Checks you ran
- `scratch/handbuilt.py` and `handbuilt2.py`: packet `attributions` on the test's hand-built net. Results: `gxi_signed` = [0, 0, 0, 2.2e-19, 0, ...]. AUROC is 1.0 only by rounding, and with the relevant bit at 0 or 1 it is 0.5. For a linear f = w·x, |mean(grad·x)| = 0 for all bits.
- `scratch/pilot.py` with packet harness, MASTER_SEED = 777, seeds 1000-1039, 4 types, 160 models (about 2.5 s each), then `summarize.py`:
  ```
  AND : all 5 methods mean 1.000
  MAJ : gxi_signed 0.624 (sd .305); other 4 = 1.000 (sd 0)
  XOR3: gxi_signed 0.919 (sd .130); other 4 = 1.000
  MIX : gxi_signed 0.974 (sd .062); other 4 = 1.000
  excluded 0/160; permute on irrelevant bits max = 0.0
  ```
- The frozen `analysis.py` run on the pilot records in `scratch/an/`: H1 not supported, H2 not supported, H3 not supported (spread diff −0.323 [−0.418, −0.227]). Permute CI is [1, 1] in every type.
- `scratch/steps.py`, 20 seeds each. `gxi_signed` AUROC by training steps:

  | Steps | MAJ | XOR3 |
  |---|---|---|
  | 300 | 0.58 | 0.78 |
  | 1000 | 0.58 | 0.82 |
  | 6000 | 0.69 | 0.82 |

  The relevant-bit `gxi_signed` value is about 2e-4 throughout, against `gxi_abs` of 2-7.
- `scratch/sym.py`: whether the target is odd, and the trained biases.

  | Type | Odd target | \|b1\|max |
  |---|---|---|
  | AND | no | 1.31 |
  | MAJ | yes | 0.038 |
  | XOR3 | yes | 0.018 |
  | MIX | no | 2.27 |

- `scratch/fix.py`, alternative estimators, 15 seeds:

  | Estimator | AND | MAJ | XOR3 | MIX |
  |---|---|---|---|---|
  | \|mean grad\| AUROC | 1.0 | 1.0 | 0.975 | 1.0 |
  | \|E[f x_i]\| AUROC | 1.0 | 1.0 | 0.956 | 0.892 |

  So AUROC stays near ceiling even for estimators that cancel.

## Files opened
- /tmp/rv_x12wzz/instructions.txt
- /tmp/rv_x12wzz/hdisx/question.md
- /tmp/rv_x12wzz/hdisx/spec.md
- /tmp/rv_x12wzz/hdisx/harness.py
- /tmp/rv_x12wzz/hdisx/analysis.py
- /tmp/rv_x12wzz/hdisx/run_main.py
- /tmp/rv_x12wzz/hdisx/test_q2_attribution.py
- My own scripts and outputs in /tmp/rv_x12wzz/scratch/

## Verdict
**Redesign.** As frozen, the four named methods are at a guaranteed ceiling of AUROC 1.0. All three verdicts depend on one added estimator that is about zero by symmetry on odd targets, so H1-H3 would report the target's oddness and rounding noise rather than anything about attribution on interaction-heavy functions.
