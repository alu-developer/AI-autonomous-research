# Review of the Q2 design (attribution ground truth on tiny boolean MLPs)

Pilot basis: I ran the packet's own `harness.py` unchanged on seeds 1000-1019 (20 models per type, 80 models in total). The main run uses seeds 0-39, so these seeds are outside the main data. The spec does not define a pilot seed range, so I picked one that does not overlap the main seeds. I did not run the main experiment.

## Problems

1. **`gxi_signed` is close to zero for every bit and every function, so its AUROC ranks floating-point noise.** Severity: **critical**. Categories: construct validity, discrimination, premises.
   - The spec calls it "|mean over inputs of grad x input| (the classic average first-order effect)". On a balanced +/-1 cube, the mean of x_i * df/dx_i is exactly 0 for any multilinear f, linear functions included: x_i * d(w x_i)/dx_i = w x_i, and that has mean 0. For multilinear MAJ, my finite-difference check gives mean x*grad = 0.0 for every relevant bit, while the mean gradient is 0.5.
   - In the trained nets, the |mean gxi| of the relevant bits is 0.0001-0.0007, against irrelevant maxima of 0.0002-0.0012. The same nets have a per-bit effect of about 7 (mean|gxi| on MAJ is 7.7) and a logit scale of about 15.
   - Pilot mean AUROC: MAJ **0.671** [95% boot 0.536, 0.800], XOR3 **0.898** [0.848, 0.943], MIX 0.979. So the method "fails" on the monotone function more than on XOR, which is the reverse of the mechanism H1 names. This is noise, not a finding about XOR.
   - Effect on the frozen verdicts: H1 becomes "not supported" (the upper bound is about 0.94, far above 0.75). H2 becomes "not supported" only because of this artifact. H3's spread is driven entirely by this artifact.
   - Fix: replace it with the actual average first-order effect, |mean_x df/dx_i| (no input multiplication), which matches the degree-1 Fourier coefficient. Analytically it is 0.5 for multilinear MAJ and 0 for XOR. Also add a pure-statistics baseline, |corr(x_i, y)|. That baseline is exactly 0 for every bit under XOR3 and 0.5 vs 0 under MAJ, so it is the arm that genuinely tests "averaging fails on XOR".

2. **Every other method is at the AUROC ceiling on every function type.** Severity: **critical**. Categories: ceiling, discrimination.
   - In the pilot, `gxi_abs`, `ig_abs`, `ablate0` and `permute` reached AUROC = 1.000 in 80/80 models across AND, MAJ, XOR3 and MIX (the per-type min is 1.000 and the fraction at 1.0 is 1.00).
   - For `permute`, the irrelevant bits give exactly 0.0 accuracy drop, because the margins are huge (|logit| is about 15). XOR3 relevant bits give about 0.5.
   - The question asks "by function type", but no between-type difference can appear for 4 of the 5 methods. H2's verdict reduces to "is gxi_signed artefactual", and H3's spread reduces to "the gxi_signed artifact on MAJ vs XOR3/MIX".
   - Fix: make the task hard enough to leave room for differences. Options:
     - more input bits with a finite training sample, so generalisation is needed;
     - correlated irrelevant bits (a proxy bit equal to a relevant bit with probability p);
     - label noise, or early stopping at moderate margins;
     - higher-order parities (k = 4-6);
     - graded metrics, for example the share of attribution mass on the relevant bits, or the min(relevant)/max(irrelevant) ratio.
   - Then pilot until at least one arm sits clearly below the ceiling before freezing.

3. **AUROC is scale-free, so a method that averages a signal down to near-zero still "recovers" the relevant bits.** Severity: **major**. Categories: construct validity, discrimination.
   - My added `|mean grad|` arm shows this. On XOR3 the mean gradient of the relevant bits is 0.11-0.94 vs about 7 on MAJ, a reduction of roughly 10x. The irrelevant bits are even smaller (at most 0.01-0.025), so the AUROC is still 0.969 (pilot, n=20). The "averaging fails on XOR" effect is visible in magnitude but not in rank.
   - Fix: pre-register a scale-aware metric, for example relevant mass / total mass, or relevant score / (function scale) against a stated noise floor. Alternatively, declare a method "failed" when its relevant scores are below a fixed fraction of the same method's score on MAJ.

4. **The premises behind the forecasts and verdict rules were not checked before freezing, and the two that matter are false.** Severity: **major**. Category: premises.

   | Premise | Checked before freezing? | Pilot result |
   |---|---|---|
   | "gxi_signed on MAJ in [0.90, 1.0]" | no | **false**, 0.671 |
   | "gxi_signed on XOR3 in [0.35, 0.80]" | no | **false**, 0.898 |
   | "other methods can differ across types" | no | **false**, all 1.000 |
   | XOR3/MIX train to 100% in 6000 steps | partly; the test only covers MAJ at 3000 steps | **true**, 0/80 excluded |
   | the exclusion rule matters | no | no models excluded; the rule is inert |

   - Fix: run a 10-20-seed pilot on a declared pilot seed range before freezing, and record the premise checks in the spec.

5. **The planted-defect tests do not test what they claim, and one passes only by rounding.** Severity: **major**. Category: code vs spec.
   - `test_hand_built_network_gives_perfect_auroc_for_all_methods` passes for `gxi_signed` only because bit 3 scores **2.17e-19** (floating-point residue) and every other bit scores exactly 0. A correct `gxi_signed` here is mathematically 0 for all bits. The test therefore certified the degenerate estimator in problem 1 instead of catching it.
   - `test_planted_bug_reversed_scores_is_caught` negates the scores by hand and checks `auroc`. It does not plant a bug in the pipeline, so it cannot fail for a pipeline bug.
   - The training test covers only MAJ at `steps=3000`, not the frozen 6000, and does not cover XOR3 or MIX.
   - The test's `sys.path` points at `studies/zero-cost-loop/q2-attribution-ground-truth`, a layout that is not in this packet. I ran it with the path patched, and all 4 tests pass.
   - Fix: add a test with a linear target where `gxi_signed` must have a non-zero mean (it would fail now and expose problem 1). Plant bugs inside `attributions`/`analysis`, not on their outputs. Test training for every type at the frozen step count.

6. **The interval level and the bootstrap count in the code do not match the spec.** Severity: **major**. Category: code vs spec.
   - The spec says "97.5% two-sided". `analysis.py` uses quantiles ALPHA=0.025 and 1-ALPHA, which gives a **95%** two-sided interval (equivalently, 97.5% one-sided bounds).
   - The spec says 10,000 resamples. H3 uses `BOOT // 10` = **1,000**.
   - Also, at a ceiling of all-1.0 values the bootstrap interval is degenerate [1, 1]. That makes ">0.9" trivially true and gives no real uncertainty.
   - Fix: state which level is intended and make the code match. Use 10,000 resamples for H3 as well.

7. **The question, spec and verdict rules disagree, and the decision sentence has no rule that implements it.** Severity: **major**. Categories: construct validity, rules left open.
   - `question.md` has "four attribution methods" and the types "AND-like, XOR-like, linear threshold". The spec has five methods and makes AND exploratory only. The spec cites `../loop-plan.md` and `../../open-questions-ai-fit/capability-map.md`, which are not in the packet.
   - The decision sentence's key branch ("if all methods succeed everywhere, the tiny-boolean setting cannot discriminate methods and should not be used") is, on pilot evidence, the likely true outcome. No verdict rule tests it. H3 "not supported" would be misread as "methods differ on MAJ more than on XOR".
   - Fix: add an explicit H0-style rule, for example "the setting is non-discriminating if every method's mean AUROC ≥ 0.98 on every type" with a bootstrap bound. Bring the question's method list and function types into line with the spec.

8. **The H3 spread statistic and its 0.2 threshold are fragile and unjustified.** Severity: **minor**. Categories: power and thresholds, construct validity.
   - Spread is max - min over 5 methods, so a single outlier method (here the artefactual one) determines it.
   - 0.2 has no stated rationale.
   - H1 and H2 are conjunctions (2 and 5 conditions), and there is no statement on multiplicity.
   - Power itself is not the issue. With n=20 the pilot CIs are already about ±0.07, and the H3 difference is -0.267 [-0.406, -0.136], so n=40 will be decisive, in the direction opposite to the hypothesis.
   - Fix: define discrimination per method pair against a named reference method, and justify the threshold.

9. **`ablate0` and `ig_abs` use the off-cube point 0 as a baseline, and `permute` uses the training accuracy.** Severity: **minor**. Categories: fair comparison, construct validity.
   - Setting a bit to 0 queries a network that was trained only on ±1 inputs, so `ablate0` and `ig_abs` read out-of-distribution behaviour.
   - `permute` scores a 0/1 accuracy change with very large margins, so irrelevant bits always tie at exactly 0. This makes it a near-oracle on full-cube training rather than a typical attribution method.
   - Fix: add a ±1 flip ablation and a logit-based permutation score. Report the score distributions, not only AUROC.

10. **`top_k_exact` breaks ties by index order.** Severity: **minor**. Category: code vs spec.
    - `sorted(range(N), key=-score)` is stable, so ties resolve to lower indices. This matters for `gxi_signed`, whose irrelevant scores can be exactly 0.
    - Fix: count ties as a failure, or use random tie-breaking with a fixed seed.

## Checks you ran

- **Pilot** (`scratch/pilot.py`, the packet's harness unchanged, seeds 1000-1019 × 4 types, plus an extra `|mean grad|` arm). Mean AUROC (min):
  ```
  AND : all 6 arms 1.000 (1.000)
  MAJ : gxi_abs/ig_abs/ablate0/permute/meangrad 1.000; gxi_signed 0.671 (min 0.143)
  XOR3: gxi_abs/ig_abs/ablate0/permute 1.000; gxi_signed 0.898 (0.667); meangrad 0.969 (0.762)
  MIX : gxi_abs/ig_abs/ablate0/permute 1.000; gxi_signed 0.979 (0.875); meangrad 0.990 (0.875)
  excluded (acc<1): 0/80
  ```
- **Frozen-rule verdicts on the pilot** (n=20/type, 95% boot):
  - MAJ gxi_signed [0.536, 0.800], so H2 is not supported.
  - XOR3 gxi_signed upper bound 0.943, so H1 is not supported.
  - H3 diff -0.267 [-0.406, -0.136], so H3 is not supported.
- **Raw scores.** MAJ |mean gxi| for the relevant bits is 0.0002-0.0005, with irrelevant maxima of 0.0002-0.0012. On MAJ, |mean grad| for the relevant bits is about 7.7 vs 0.015 for irrelevant bits. On XOR3 it is 0.11-0.94 vs at most 0.025. The logit scale is about 15.
- **Multilinear identity.** For multilinear MAJ, the finite-difference mean of x_i * df/dx_i is 0.0 for all 3 relevant bits, while the mean gradient is 0.5.
- **Tests** (`scratch/t_q2.py`, the path patched to the packet): 4/4 pass. In the hand-built net, the gxi_signed scores are `[0,0,0,2.17e-19,0,...]`.

## Files opened

- /tmp/rv_d9rdes/instructions.txt
- /tmp/rv_d9rdes/xlcnj/question.md
- /tmp/rv_d9rdes/xlcnj/spec.md
- /tmp/rv_d9rdes/xlcnj/harness.py
- /tmp/rv_d9rdes/xlcnj/analysis.py
- /tmp/rv_d9rdes/xlcnj/run_main.py
- /tmp/rv_d9rdes/xlcnj/test_q2_attribution.py

I also wrote and ran my own scripts in /tmp/rv_d9rdes/scratch/: pilot.py, t_q2.py and pilot_*.json.

## Verdict

**Redesign.** As frozen, all three verdicts are set by two things the pilot already shows: an estimator that is about 0 by construction (`gxi_signed`), and a ceiling of 1.0 for every other method on every function. So the study cannot show whether attribution quality depends on function type.
