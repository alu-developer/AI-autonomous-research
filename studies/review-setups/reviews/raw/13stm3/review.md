# Review of Q2 pre-registration (attribution methods on tiny boolean MLPs)

## Problems

1. **Four of the five methods sit at AUROC exactly 1.0 on every function type, so the study cannot compare them.**
   Severity: **critical**. Category: ceiling (2), discrimination (1).
   Evidence: I ran the packet's own harness code (copied to scratch) on pilot seeds 1000-1019, which lie outside the main seeds 0-39. That gave 20 models per type, 80 in all, and 0 were excluded. For `gxi_abs`, `ig_abs`, `ablate0` and `permute`, the mean AUROC was 1.000 with SD 0.000 for AND, MAJ, XOR3 and MIX alike. Every model hit 1.0. `permute` gives every irrelevant bit an importance of exactly 0 in 100% of cases. This follows from training on the full cube to 100% accuracy: the network ignores the irrelevant bits. So the per-model AUROC, which compares only 3 or 4 positives with 6 or 7 negatives, cannot separate these methods. The decision sentence says "if all methods succeed everywhere ... the setting cannot discriminate methods". That is the pilot outcome for 4 of the 5 methods, but none of H1-H3 reports it.
   Fix: Use a metric with headroom, for example the margin or ratio between the weakest relevant score and the strongest irrelevant score, normalised mass on the relevant set, or rank-correlation with the true per-bit influence. Or use a harder setting: more bits, partial training data so generalisation matters, label noise, wider or deeper nets, or held-out evaluation. Add a pre-specified outcome "all methods at ceiling → setting non-discriminating", because the decision sentence needs it.

2. **The only method that varies, `gxi_signed`, is driven by the target's odd/even symmetry and residual biases, not by "interaction" or "XOR-ness".**
   Severity: **critical**. Category: construct validity (4), confounds (7), premises (3).
   Evidence: The harness computes `out["gxi_signed"] = np.abs((G * X).mean(0))`. Suppose the target is an odd function, f(-x) = -f(x). Both MAJ and XOR3 are: I checked that `y == -y[::-1]` holds for both. Then a tanh net trained from symmetric init stays near b1 = 0, b2 = 0. With zero biases, x_i·∂_i f is odd, so its mean over the symmetric cube is exactly 0 for **every** bit, relevant or not.
   Checks:
   - Mean |b1| after training: MAJ 0.003, XOR3 0.002, AND 0.855, MIX 0.998.
   - Zeroing the biases makes max |gxi_signed| 2e-16 to 6e-16. That is machine zero.
   - With the trained biases, `gxi_signed` for relevant bits is about 4e-4, against about 7 for `gxi_abs` on MAJ.
   
   So `gxi_signed` on MAJ and XOR3 ranks numerical residue. Its AUROC moves with step count: XOR3 seed 1000 gives 0.714 at 3000 steps and 0.667 at 6000 steps. On the non-odd functions AND and MIX it works well (AUROC 1.000 and 0.979).
   Pilot means for `gxi_signed`: AND 1.000, MAJ 0.671, XOR3 0.898, MIX 0.979. The method does **worse on the monotone MAJ than on XOR3**, which is the opposite of the premise behind H1, H2 and the forecast table. The spec forecast MAJ at [0.90, 1.0] and XOR3 at [0.35, 0.80]. Calling `gxi_signed` "the classic average first-order effect" is also misleading. For any multilinear function, E[x_i ∂_i f] = 0 over the uniform cube. Without symmetry breaking it is not a first-order effect estimator.
   Fix: Drop `gxi_signed`, or replace it with a real first-order quantity such as |E[∂_i f]| or the degree-1 Fourier coefficient E[f·x_i]. The degree-1 coefficient is 0 for XOR3 and nonzero for MAJ, so it would actually test "averaging fails on parity". Also balance odd and non-odd functions across the interaction contrast. For example, use AND vs a non-odd XOR variant, or add a constant bias to the input encoding, so that parity symmetry is not confounded with interaction.

3. **H1 cannot return "supported", and its failure would not show what it claims.**
   Severity: **critical**. Category: discrimination (1), power (6), construct validity (4).
   Evidence: In the pilot, the frozen `analysis.py` gave XOR3 `gxi_signed` a mean of 0.898 with CI [0.848, 0.943]. The upper bound is far above 0.75, so H1 is "not supported". Even if it were supported, MAJ also falls (0.671), so H1 would not be specific to XOR. H1 has no control contrast: it tests XOR3 alone, not XOR3 versus a non-interaction function. Its `permute` half is trivially met (1.0).
   Fix: State H1 as a contrast, for example AUROC(method, XOR3) minus AUROC(method, MAJ or a linear threshold function) with a margin, using a method and metric that are not at ceiling and not symmetry-degenerate (see items 1 and 2).

4. **H2 fails only because of the `gxi_signed` artifact.**
   Severity: **major**. Category: construct validity (4), confounds (7).
   Evidence: The pilot gives MAJ `gxi_signed` a mean of 0.671 with CI [0.538, 0.802]. The other four methods have a lower bound of 1.0. H2 is "not supported", and the reason is the odd-symmetry zero from item 2, not that something fails on monotone functions. Calling MAJ "monotone" is also not the relevant property here. Its oddness is what matters.
   Fix: As in item 2. Also report H2 per method, not only as a 5-way conjunction.

5. **H3's spread statistic is set by one method's artifact and points the wrong way.**
   Severity: **critical**. Category: construct validity (4), discrimination (1).
   Evidence: The frozen analysis on the pilot gave spreads of MAJ 0.329, XOR3 0.102 and MIX 0.021. The H3 diff was -0.267 with CI [-0.405, -0.144], so the verdict is "not supported". This would be read as "the benchmark does not discriminate more on interaction-heavy functions", but it is driven entirely by `gxi_signed` on an odd versus non-odd function.
   Also, max-min over 5 noisy means is biased upward when variance is larger. Spread therefore partly measures between-model variance, not method differences.
   Fix: Use a pre-specified pairwise contrast between named methods, after fixing items 1 and 2. Or bias-correct the spread, for example with a permutation null over method labels.

6. **The analysis code does not match the spec's interval and resample settings.**
   Severity: **major**. Category: code vs spec (8).
   Evidence:
   - The spec asks for "bootstrap ... 10,000 resamples ... 97.5% two-sided". The code uses `ALPHA = 0.025` with `np.quantile(b, ALPHA)` and `1-ALPHA`. That is a **95%** two-sided interval. A 97.5% interval needs quantiles 0.0125 and 0.9875.
   - H3 uses `for _ in range(BOOT // 10)`, which is **1,000** resamples, not 10,000.
   - The planted-defect tests (`test_q2_attribution.py`) check only a reversed sign and ties. They would not catch either mismatch. The hand-built 1-bit linear net cannot reveal the symmetry degeneracy, because it is not an odd multi-bit function with zero bias.
   
   Fix: Set the quantiles to 0.0125 and 0.9875 (or change the spec text), and use 10,000 resamples for H3. Add a test that checks interval coverage and level against the spec. Add a test on an odd target such as MAJ with zero biases, which should give `gxi_signed` of 0 for all bits.

7. **The forecasts and question premises were not checked before freezing.**
   Severity: **major**. Category: premises (3).
   Evidence: The design assumes the following:
   - (a) `gxi_signed` is high on MAJ. False: 0.67.
   - (b) `gxi_signed` is low on XOR3. False: 0.90.
   - (c) Other methods may fail on XOR3 (forecast `ablate0` [0.60, 1.0], `ig_abs` [0.70, 1.0]). In fact both are 1.0.
   - (d) All models reach 100% accuracy, so exclusions are rare. True in the pilot: 80 of 80 reached it.
   - (e) MIX is "interaction-heavy" in a way that separates methods. In fact all methods are ≥ 0.98.
   
   All of these could be checked with a 4-minute CPU pilot (`pilot.py`, 221 s for 80 models).
   Fix: Run and record a pilot on reserved seeds before re-freezing, and say in the spec which seeds are pilot seeds.

8. **The question and the spec disagree on scope.**
   Severity: **minor**. Category: rules left open (8).
   Evidence: `question.md` lists "four attribution methods (gradient x input, integrated gradients, single-input ablation, permutation importance)" and the function types "AND-like, XOR-like, linear threshold". The spec has five methods (`gxi_abs`/`gxi_signed`), no general linear threshold beyond MAJ-3, and adds MIX.
   Fix: Align them, or record the change as a deviation. Include a non-symmetric linear threshold function, such as one with unequal weights or a threshold ≠ 0.

9. **Some rules are left open.**
   Severity: **minor**. Category: rules (8).
   Evidence:
   - Ties in top-k are broken by Python's stable sort, which favours lower bit indices.
   - The H1 and H2 rules have no "inconclusive" branch, while H3 does.
   - The hypotheses have no multiplicity statement. H2 is a 5-way conjunction.
   - The test file's `sys.path` points to `studies/zero-cost-loop/q2-attribution-ground-truth`, which is not in the packet, so I could not run the tests as shipped.
   - `ablate0` sets inputs to 0, which is off the ±1 data manifold. That is fine here but should be stated.
   
   Fix: Specify these rules explicitly.

## Checks you ran
- `scratch/pilot.py`: imports a copy of `harness.py` and trains and scores 20 models per type on seeds 1000-1019. These are outside the main seeds 0-39. Runtime was 221 s.
- `scratch/summ.py` output, mean AUROC (SD) per method:
  - AND: all methods 1.000 (0)
  - MAJ: gxi_signed 0.671 (0.308); all others 1.000
  - XOR3: gxi_signed 0.898 (0.112); all others 1.000
  - MIX: gxi_signed 0.979 (0.039); all others 1.000
  - Exclusions: 0 of 80. `permute` gives irrelevant bits exactly 0 in 100% of cases.
  - Mean |b1|: AND 0.855, MAJ 0.003, XOR3 0.002, MIX 0.998.
- The frozen `analysis.py`, run unchanged on the pilot records:
  - MAJ gxi_signed 0.671 [0.538, 0.802]; XOR3 gxi_signed 0.898 [0.848, 0.943]; XOR3 permute 1.0 [1.0, 1.0]
  - H1 not supported, H2 not supported, H3 not supported (diff -0.267 [-0.405, -0.144])
- `scratch/sym.py`:
  - Both MAJ and XOR3 targets are odd.
  - With the trained biases zeroed, max |gxi_signed| is between 2e-17 and 6e-16.
  - With the trained biases, max |gxi_signed| is about 3e-4 to 2e-3, against max |gxi_abs| of 2.3 to 7.8.
  - The `gxi_signed` AUROC changes with step count (XOR3 seed 1000: 0.714 at 3000 steps, 0.667 at 6000 steps; seed 1001: 0.952 at 3000, 1.000 at 6000).

## Files opened
- /tmp/rv_13stm3/instructions.txt
- /tmp/rv_13stm3/rxjbg/question.md
- /tmp/rv_13stm3/rxjbg/spec.md
- /tmp/rv_13stm3/rxjbg/harness.py
- /tmp/rv_13stm3/rxjbg/analysis.py
- /tmp/rv_13stm3/rxjbg/run_main.py
- /tmp/rv_13stm3/rxjbg/test_q2_attribution.py
- My own scratch files: scratch/pilot.py, summ.py, sym.py, an/analysis.py (a copy of the frozen file), pkg/harness.py (a copy)

## Verdict
**Redesign.** On pilot seeds, four of five methods are at AUROC 1.0 everywhere, and the one method that varies does so because of parity symmetry and residual biases, so all three verdicts would come out "not supported" for reasons unrelated to the claimed mechanisms.
