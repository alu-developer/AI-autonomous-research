# Review of Q1 amendment 2 and Q2 amendment 1 (recomputation after the retro review)

## Problems

### Q1 (rare output probabilities)

1. **The N2 fix (reuse targets, drop |delta| = 60 as a sensitivity) leaves out the real damage: whole models drop out of the rare set, and others repeat one target several times.**
   Severity **major**. Category: confounds / rules left open (8), construct validity (4).
   Evidence: when `delta_for_p` hits +60, every drawn p* below p(delta = 60) becomes the *same* target (same delta, same p). If p(60) >= 1e-4, the model has no rare targets at all. If p(60) < 1e-4, it adds several identical rare targets. Pilot on seeds 1000-1007, 2^26 ground truth:
   - L 1006: p(60) = 2.6e-4, so 5 of 6 targets collapse to p = 2.6e-4 and the model has 0 rare targets.
   - L 1007: p(60) = 1.4e-4, so all 6 collapse and the model has 0 rare targets.
   - D 1007: p(60) = 4.5e-5, so 5 of 6 collapse to one rare target counted 5 times.
   - D 1002: one target clipped (6.9e-6 recorded as 7.1e-6).

   As a result, the rare-target analysis leaves out the models with the heaviest upper tail of d, which are the models the question is about, and gives more weight to models with duplicated targets. The `--no-clipped` sensitivity removes only the clipped targets that are still rare (3 in D and 8 in L by the amendment's own count). It cannot bring back the models that dropped out, so primary and sensitivity will agree by construction. The amendment's sentence "they are just not the drawn p*" understates this.
   Fix: recompute delta with a bracket wide enough for the histogram range (for example ±400, or widen until p(hi) < p* < p(lo)) and rerun all estimators on the new targets. This is cheap: ground truth takes about 90 s per model here, so about 1.2 h for 48 models, and the estimators take minutes. If you keep the stored targets, at least report rare targets and distinct rare targets per model, the number of models with 0 rare targets, and an analysis that counts each distinct target once.

2. **H1 is already decided by `ce_is`, and the H1 forecast (0.15) does not reflect that.**
   Severity **major**. Categories: construct validity (4), fair comparison (5), power (6).
   Evidence: H1 needs all three lower bounds above 0. H1c (naive - ce_is) uses stored data only, and the amendment says it "was strongly negative". The wider 97.5% interval can only move the lower bound further down, so H1 = "not supported" is certain before anything runs. The recomputation of H1 is therefore not a test.
   The pilot also shows that H1c fails because of how ce_is is implemented, not because importance sampling fails:
   - naive - ce_is, 97.5% CI over 8 models: D [-1.84, -0.14], L [-1.22, -0.21]. ce_is loses to naive even in the near-linear family L, where a single mean shift is almost exact (grad_is scores 0.014 there).
   - ce_is's median log10(p_hat / p) is -1.60 in D and -1.49 in L, so it underestimates by about 1.5 decades as a rule. In 4-5% of repeats it returns the floor.
   - A trace on L 1001 shows why. The CE update uses all samples weighted by f·w, with no elite quantile. The effective sample size of each update is 1.5 to 10. The proposal sd shrinks to about 0.55, which is narrower than the target, so the weights become heavy-tailed. Only the last quarter of the budget (4096 samples) enters the estimate.

   Fix: state in the amendment that H1 is "not supported" by construction. Report H1a and H1b (naive - grad_is_v2, gld - grad_is_v2) as the informative part: in the pilot both are clearly positive in D, [0.44, 1.03] and [1.63, 2.52]. Label H1c as a result about this CE implementation, not about IS methods. Drop the H1 probability from the calibration score, or set it to about 0.

3. **H2's label stays misleading: GLD is far *worse* than the constant, and the rule reports "not clearly better".**
   Severity **major**. Category: construct validity (4).
   Evidence: pilot const - gld on rare targets is D -1.97, CI [-2.36, -1.54], and L -1.26. GLD is about 2 decades worse than a constant that knows the target range. The spec's question was "barely better than a constant". The amendment recomputes H2 unchanged even though the retro review had already raised this point.
   Fix: report the point estimate and interval with the verdict, and add the label "GLD worse than constant" whenever the upper bound is below 0. Also note that the constant is built from the drawn target range, and that range is distorted by clipping (item 1).

4. **The interval width was chosen after the results were known.**
   Severity **minor**. Category: rules left open (8).
   Evidence: the spec says "97.5% two-sided (2.5% tails)", which contradicts itself. The original code used 2.5% tails. The amendment picks 1.25% tails. For H1c and H2 every input number is already known to the author, so the author can see whether the choice flips a verdict. In the pilot it does not flip H2 (the bound is far from the margin), so the practical risk is low.
   Fix: report both widths for every test, and state that the verdict does or does not depend on the choice.

5. **The new test passes even when Adam does not move, so it would not catch a return of N1.**
   Severity **minor**. Category: code vs spec (8).
   Evidence: `test_grad_is_v2_moves_in_family_D` only checks that |x_start| > 0.5, that |x_end| > 0.5 and that the gradient at x_end is nonzero. A random N(0, I_16) start has norm about 4. With `steps=0` (Adam disabled), all three conditions still hold: `|xs|>0.5 True |xe|>0.5 True grad(xe)!=0 True`. Also, `est_grad_is_v2` is not in `h.ESTIMATORS`, so the analytic correctness test never runs it. I ran it myself: median log10 error 0.002 at p = 1.2e-2, 8e-4 and 3e-5, the same as v1, so it is correct.
   Fix: assert that |x_end - x_start| > 0.5 and that the objective improves (in my pilot it rose from -19.6 to -0.8). Add v2 to the analytic test.

6. **`--no-clipped` also changes the constant baseline for every target.**
   Severity **minor**. Category: confounds (7).
   Evidence: in `analysis_v2.py`, `load()` drops clipped records before `scores()` computes the leave-one-model-out mean of log10 p over *all* remaining targets. That pool includes non-rare clipped targets (56 in D). A change in H2 between primary and no-clip could therefore come from the shifted baseline rather than from dropping the clipped targets.
   Fix: compute `const` from the same pool in both analyses, or report const - gld separately.

7. **H3 still produces a verdict word.**
   Severity **minor**. Category: construct validity (4).
   Evidence: the amendment calls H3 "not a test of Gaussianity", but `analysis_v2.py` still prints "supported", "opposite direction" or "inconclusive". The families differ in activation, gain (30 vs 8) and the tail of d all at once. In the pilot, grad_is v2 in L equals v1 (difference 0.001, CI [-0.001, 0.004]), so any change in H3 comes only from the D fix.
   Fix: report H3 as a descriptive interaction with no verdict. Report v1 vs v2 in L as a check that the fix leaves a working estimator unchanged.

8. **The forecasts are not blind.**
   Severity **minor**. Category: rules left open (8).
   Evidence: the author knows the stored naive, gld, ce_is and const scores and the old grad_is in L, which is unchanged by v2. Some forecasts are therefore near-certain: L grad_is, H1. The pilot suggests "grad_is v2 beats naive in D" is also near-certain, not 0.6: D naive - v2 = 0.72, CI [0.44, 1.03], with only 8 models.
   Fix: leave these forecasts out of the AI-strength calibration score, or score only the D grad_is v2 interval.

### Q2 (attribution on boolean functions)

9. **The ceiling means the recomputed Q2 still cannot answer its question; every verdict comes down to `gxi_signed` on odd functions.**
   Severity **critical** (known and acknowledged, but the amendment still recomputes and labels verdicts as if they were informative). Category: ceiling (2), discrimination (1).
   Evidence: in the pilot (12 models per type, seeds 1000+), gxi_abs, ig_abs, ablate0 and permute have AUROC 1.0 in *all* 48 models, minimum 1.0. So H1's second condition, H2's four other methods and the spread in H3 are all fixed. The only free quantity is gxi_signed, and on MAJ and XOR3 that is undefined by symmetry (N3).
   Fix: say plainly that Q2 as run gives no verdict on its question. The recomputed verdicts are bookkeeping only. A real answer needs new data: interaction functions that are not odd (for example {0,1} input coding, XOR with an added bias term, or AND of XOR), and tasks that keep methods off the ceiling (label noise, more bits, partial training data).

10. **The N3 sensitivity rule sets the result to 0.5 and turns H1 into "supported" by construction.**
    Severity **major**. Category: construct validity (4).
    Evidence: at threshold 1e-3 × max gxi_abs, every gxi_signed score on MAJ and XOR3 in the pilot becomes 0. AUROC is then exactly 0.5 in every model, and the bootstrap interval is [0.5, 0.5]. Applying the frozen H1 rule to the pilot:
    - original data: XOR3 gxi_signed 0.905, CI [0.825, 0.968], permute 1.0, so **not supported**;
    - sensitivity data: gxi_signed [0.5, 0.5, 0.5], permute 1.0, so **supported**.

    The amendment's forecast of [0.45, 0.6] does not anticipate a degenerate point at 0.5, and it does not predict that H1 flips. Item 4 of the amendment labels this as symmetry, but the analysis still prints "H1 supported".
    Fix: do not evaluate H1 or H2 under the sensitivity rule. Report them as "not applicable: gxi_signed is zero by symmetry on odd functions" instead of a verdict.

11. **The premise "numerically indistinguishable from the symmetric zero" is false, and the result depends on the post-hoc threshold.**
    Severity **major**. Category: premises (3).
    Evidence:
    - The trained MAJ and XOR3 nets are not odd to rounding precision: max |b1| is up to 0.047 (MAJ) and 0.059 (XOR3), and max |f(x) + f(-x)| is up to 0.025.
    - Per model, max(gxi_signed) / max(gxi_abs) ranges from 4e-5 to 4.1e-4 (MAJ) and from 5e-5 to 7.3e-4 (XOR3). That is 10^11 times machine epsilon, and the largest XOR3 value sits within 1.4× of the 1e-3 threshold.
    - The asymmetry is rounding noise amplified by training. Changing only the row order of the training set (summation order) moves gxi_signed AUROC on MAJ 1002 from 0.905 to 0.381 and on XOR3 1002 from 0.905 to 0.762. On AND, the same change leaves the weights equal to within 1.6e-15.
    - The residues are not random in rank: relevant bits rank above irrelevant ones 90% of the time on XOR3 and 67% on MAJ.
    - The result depends on the threshold. Mean AUROC at 1e-4 is XOR3 0.726 and MAJ 0.591; at 1e-3 and 1e-2 it is 0.5. With 40 main models per type, I estimate a probability of about 0.7 that at least one XOR3 model exceeds the 1e-3 threshold, from a log-normal fit to 12 values; I am not very sure of that number.

    Fix: correct the premise in the amendment. Report how the result changes with the threshold, or better, drop the threshold analysis and use item 10's "not applicable". The finding worth reporting is that the original gxi_signed AUROCs on odd functions depend on floating-point summation order.

12. **H3 is not relabelled, and the code evaluates it under the sensitivity rule even though the amendment says only H1 and H2 are re-evaluated.**
    Severity **major**. Categories: construct validity (4), code vs spec (8).
    Evidence: because the other four methods are at 1.0, H3 = 0.5·((1 - a_XOR3) + spread_MIX) - (1 - a_MAJ), where a is the mean gxi_signed AUROC. That is a function of the N3 artefact and MIX only. Pilot point values: original -0.264 and sensitivity -0.233, both "not supported" by construction. `analysis_v2.py --sensitivity` still writes an H3 verdict.
    Fix: give H3 the same N3 label as H1 and H2, and drop the H3 output in sensitivity mode or label it.

13. **The exact-reproduction check in `rerun_scores.py` may stop the run on another machine, and the amendment has no fallback.**
    Severity **minor** (major if the rerun runs on a different CPU, OpenBLAS kernel or numpy version than the main run). Category: rules left open (8).
    Evidence: the check is `assert abs(auroc - stored) < 1e-12`. Item 11 shows that gxi_signed AUROC on odd functions follows the floating-point summation order. OpenBLAS here is built with DYNAMIC_ARCH, so it picks its kernels per CPU. On this machine, 1 vs 4 threads gave identical results, so a rerun on the same machine probably passes; I am about 60% sure of that. The amendment says that if any AUROC differs, "nothing from it is used".
    Fix: write the fallback now. For example: if only gxi_signed on MAJ or XOR3 differs, record that as evidence for N3 and continue; any other mismatch stops the run.

14. **Smaller code gaps in the sensitivity path.**
    Severity **minor**. Category: code vs spec (8).
    Evidence: `top_k_exact` is not recomputed for gxi_signed. On MIX the smallest relevant-bit gxi_signed ratio in the pilot is 0.0013, just above the threshold, so a few main MIX models could have relevant bits zeroed. No new test checks N3, for example that an exactly odd network gives gxi_signed = 0. The Q2 forecast "verdicts unchanged 0.85" covers a recomputation that only widens intervals of known numbers, so it is close to trivial and not blind.
    Fix: recompute top_k_exact in the sensitivity path, add the odd-network test, and leave this forecast out of the calibration score.

## Checks you ran
All scripts are in /tmp/rs-dr2/scratch (copies of the packet harnesses). They used pilot seeds 1000+ only and never touched the main data.

- `q2/pilot_odd.py 12` trains 12 models per type and records attributions, oddness and thresholds. Mean AUROC:

  | Type | gxi_abs, ig_abs, ablate0, permute | gxi_signed |
  |---|---|---|
  | AND | 1.0 | 1.0 |
  | MAJ | 1.0 | 0.671 |
  | XOR3 | 1.0 | 0.905 |
  | MIX | 1.0 | 0.965 |

  Sensitivity at 1e-3: MAJ and XOR3 exactly 0.5 in every model. At 1e-4: MAJ 0.591, XOR3 0.726. Max |b1|: MAJ 0.047, XOR3 0.059. Max residue ratio: MAJ 4.1e-4, XOR3 7.3e-4.
- `q2/repro.py` with 1 and 4 OpenBLAS threads gives identical b1 and AUROC.
- `q2/fragile.py` trains on row-permuted data. gxi_signed AUROC: MAJ 1002 0.905 → 0.381, XOR3 1002 0.905 → 0.762, MAJ 1001 0.810 → 0.857. AND weights differ by at most 1.6e-15.
- Frozen H1 and H3 rules applied to the pilot data:
  - original: H1 not supported (XOR3 gxi_signed CI [0.825, 0.968]), H3 point -0.264;
  - sensitivity: H1 supported (CI [0.5, 0.5]), H3 point -0.233.
- `q1/pilot_gt.py` computes ground truth with 2^26 samples, D and L seeds 1000-1007 (about 90 s per model). Clipped at +60:
  - D 1002: one target;
  - D 1007: 5 targets, all becoming p = 4.5e-5;
  - L 1004: 2 targets, both becoming 6.7e-5;
  - L 1006: 5 targets, all becoming 2.6e-4 (non-rare);
  - L 1007: all 6 targets, becoming 1.4e-4 (non-rare).

  L 1006 and L 1007 have no rare targets left.
- `q1/v2_analytic.py`:
  - On the analytic linear-Gaussian case, v1 and v2 both have median log10 error 0.002.
  - In D, Adam moves |x_end - x_start| by 2.0 to 5.2 and raises the objective, for example from -19.6 to -0.8.
  - With `steps=0`, the packet's v2 test still passes.
- `q1/pilot_est.py` and `q1/summ.py` run all estimators with R = 10 on the pilot targets. Mean score on rare targets:

  | Estimator | D (32 targets, 8 models) | L (21 targets, 6 models) |
  |---|---|---|
  | naive | 1.05 | 1.03 |
  | gld | 2.42 | 1.90 |
  | ce_is | 1.99 | 1.69 |
  | grad_is v1 | 1.09 | 0.016 |
  | grad_is v2 | 0.33 | 0.014 |
  | const | 0.46 | 0.65 |

  Paired differences in D, with 97.5% cluster-bootstrap intervals:

  | Difference | Mean | 97.5% interval |
  |---|---|---|
  | naive - v2 | 0.72 | [0.44, 1.03] |
  | gld - v2 | 2.10 | [1.63, 2.52] |
  | naive - ce_is | -0.94 | [-1.84, -0.14] |
  | const - gld | -1.97 | [-2.36, -1.54] |

  In L, v1 - v2 = 0.001.
- Trace of ce_is (L 1001, one rare target): the effective sample size per round is 1.5, 4.4, 9.6 and 3.0, and the proposal sd falls to about 0.55. The median log10(p_hat / p) of ce_is is -1.60 in D and -1.49 in L.

## Files opened
- /tmp/rs-dr2/packet/retro-review-findings.md
- /tmp/rs-dr2/packet/q1/spec.md, amendment-2.md, harness.py, rerun_grad_is.py, run_main.py, analysis.py, analysis_v2.py, test_q1_rare_output.py
- /tmp/rs-dr2/packet/q2/spec.md, amendment-1.md, harness.py, run_main.py, rerun_scores.py, analysis.py, analysis_v2.py, test_q2_attribution.py
- My own scratch files in /tmp/rs-dr2/scratch: copies of both harnesses and rerun_grad_is.py, my pilot scripts and their outputs.

## Verdict
**Run after fixes.** The Q1 grad_is fix works (D: 1.09 → 0.33, with L unchanged), but the recomputation needs these fixes to be read honestly:
- recompute the Q1 targets with a wide bracket, or report how many models dropped out and how many targets are duplicates;
- report H1 as decided by ce_is;
- for Q2, report H1, H2 and H3 as "not applicable / no verdict" instead of running the threshold sensitivity, because the threshold reverses H1 by construction.
