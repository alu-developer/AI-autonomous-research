# Audit of Q3 (toy superposition, correlated-feature placement)

## Problems

1. **H3a verdict label "control not null (artifact)" is misleading: the test could not pass at n=30**
   - Severity: **major**. Category: verdict logic.
   - Evidence: under the frozen rule the verdict is correct, because the indep|lam=0 interval is [-0.318, 0.140] and its lower bound is below -0.15. But in `indep` the features are exchangeable and the initialisation is i.i.d., so E[D] = 0 exactly. Averaged over the 15 possible pairings, D is 0 whenever 4 to 6 features are represented. The per-seed D takes discrete values with SD 0.57 (clusters near -0.7, 0, +0.5, +0.7 and +/-1.0). A 97.5% interval inside +/-0.15 would need about 72 seeds. I simulated the test with a true mean of 0 and the observed spread (symmetrised resampling, 1000 replicates): P(H3a passes) = 0.000. Running 120 extra indep seeds (30-149, diagnostic only, not preregistered) gives mean -0.076 and SD 0.586, consistent with 0. Recomputing D for the true pairing (-0.089) against the other 14 pairings of the same models gives a range of [-0.190, 0.127], so the true pairing is unremarkable. The spec forecast P(null) = 0.75, so the power problem was not foreseen.
   - Fix: report H3a as "rule not met (underpowered: interval half-width about 0.23 against a +/-0.15 band)", not as "artifact". Add the pairing-permutation control (below) as the artifact check, labelled as an addition that was not preregistered. Record the error in deviations.md.

2. **The loss is a sum over features, not the "mean squared error" the spec states, so the effective lambda is 6x weaker**
   - Severity: **major** (the H2 number is off; the verdict stands). Category: code-vs-spec.
   - Evidence: the spec says "loss = mean squared error + lambda * ||W||_F^2 with lambda in {0, 0.01}". harness.py has `loss = ((X - out) ** 2).sum() / B + lam * (W ** 2).sum()`, which sums over the 6 features and averages over the batch only. Relative to an MSE averaged over B*N elements, the penalty is 1/6 as strong. Adam is scale-invariant, so the spec's lambda = 0.01 equals code lambda = 0.06. I re-ran corr at code lambda = 0.06 (30 seeds, about 16 s): mean D = 1.316, and the difference from lambda = 0 is **0.368** with 97.5% CI [0.300, 0.436]. The frozen code gives 0.311 [0.241, 0.380]. H2 is still supported, but the headline number belongs to a different lambda than the one specified. The "mean_loss" values are also per-sample sums of squared error, 6x the MSE.
   - Fix: state the deviation, then either rerun with `.mean()` or relabel lambda as 0.06 in MSE units. Divide the reported losses by 6 or relabel them.

3. **The H2 effect is partly a change in which features count, and mostly weight decay merging perfectly co-active pairs**
   - Severity: **minor**. Category: alternative explanation.
   - Evidence: corr|lam=0 has 8 of 30 models with only 5 represented features. All 8 sit in the lowest D cluster (0.71-0.72); all 22 six-feature models have D of 0.97 or more. Restricted to six-feature models, the lambda effect is 1.033 -> 1.260 (+0.23), not +0.31. The mean co-pair cosine rises from 0.604 to 0.913, and many pairs reach cos = 1.000: the two columns collapse onto one direction. With "never alone" co-activation the pair is in effect one feature, so "constructive placement" here largely means merging two features into one under L2 pressure.
   - Fix: add this to the limits. Report the mean co-pair cosine and the fraction of pairs with cos > 0.99 as exploratory, and the six-feature-only D as a sensitivity check that was not preregistered.

4. **The interval statistic is a bootstrap over a few discrete basins**
   - Severity: **minor**. Category: data.
   - Evidence: the D values fall into 3-5 tight clusters per cell (for example corr|lam=0.01: 1.15 x10, 1.25 x6, 1.33 x14). The bootstrap mean CI then mostly reflects basin frequencies over 30 seeds. This is acceptable for H1, H2 and H3b, whose margins are large, but not for H3a.
   - Fix: also report the basin counts.

5. **Spec/test bookkeeping mismatches**
   - Severity: **minor**. Category: code-vs-spec.
   - Evidence: the spec cites `tests/test_q3_superposition.py`, but the packet has `tests/test_q3.py`. The spec says the mis-paired test "must flip the result", but the test asserts only `bad < D - 0.5`, not `bad < 0`. In practice the result does flip (D = 1.475, bad = -0.443), so it would pass a sign test. The preregistered forecast scoring (interval coverage and Brier) is not in analysis.json. My computation: coverage is 2/5 (corr lam0 0.948 is outside [-0.20, 0.70]; corr lam0.01 1.258 is outside [-0.10, 0.80]; indep mean represented 5.1 is outside [3, 5]; indep D and anti D are inside). Brier = (0.2025 + 0.3025 + 0.5625 + 0.16) / 4 = **0.307**.
   - Fix: correct the file name, tighten the assertion to `bad < 0`, and add the forecast scoring to the report.

No other problems found. The bootstrap level (quantiles 0.0125/0.9875 = 97.5% two-sided), the 10,000 resamples, the bootstrap seed 20261202, the 30 seeds per cell, the 0.1 norm threshold, the exclusion rule (0 models excluded in every cell; my count agrees), the Adam update and the analytic gradients are all correct.

## Recomputed numbers
My values use my own script and an independent RNG (seed 12345), 10,000 resamples, 97.5% percentile intervals.

| Claim | Frozen analysis | Mine |
|---|---|---|
| D indep, lam 0 | -0.089 [-0.318, 0.140] | -0.089 [-0.321, 0.144] |
| D indep, lam 0.01 | 0.120 [-0.100, 0.313] | 0.120 [-0.097, 0.320] |
| D corr, lam 0 (H1) | 0.948 [0.883, 1.009] | 0.948 [0.885, 1.010] |
| D corr, lam 0.01 | 1.258 [1.225, 1.290] | 1.258 [1.226, 1.289] |
| D anti, lam 0 (H3b) | -0.744 [-0.816, -0.664] | -0.744 [-0.814, -0.665] |
| D anti, lam 0.01 | -0.895 [-0.939, -0.806] | -0.895 [-0.939, -0.807] |
| H2 diff, corr | 0.311 [0.241, 0.380] | 0.311 [0.241, 0.380]; at the spec's MSE lambda (code 0.06): 0.368 [0.300, 0.436] |
| n used per cell | 30 (all cells) | 30 (all cells) |
| mean represented (indep / corr / anti, lam 0) | 5.10 / 5.73 / 5.70 | same |
| H1 | supported | supported |
| H2 | supported | supported |
| H3a | control not null (artifact) | rule not met; underpowered, no artifact (P(pass under true null) of about 0; permutation control clean) |
| H3b | negative | negative |
| Forecast coverage / Brier | not reported | 2/5 / 0.307 |

## Checks you ran
- `recompute.py`: 180 records, 30 per cell, no duplicate (cond, lam, seed) keys, no non-finite values. Recomputing D and n_represented from the stored W gives a maximum difference from the stored values of 0.0. There are 61 columns with norm in (0.05, 0.2) close to the threshold; these are exploratory only. Exclusions: 0. Number of co-pairs used per model: indep lam0 is mostly 2; indep lam0.01 has 13 models with only 1.
- I ran the frozen analysis.py on a copy: its output is byte-identical to results/analysis.json. pytest: 3 passed.
- `repro.py`: retrained 3 stored runs (corr/0/0, anti/0.01/7, indep/0/13). W matches exactly and the loss difference is 1e-17 or less. About 0.55 s per run.
- `extra.py`: D under all 14 alternative pairings of the same trained models. corr lam0: true 0.948 against alternatives in [-0.287, 0.197]. corr lam0.01: 1.258 against [-0.409, 0.252]. anti lam0: -0.744 against [-0.218, 0.248]. indep lam0: -0.089 against [-0.190, 0.127]. The H1 and H3b effects are specific to the true pairing.
- `extra2.py`: H3a power simulation, P(pass) = 0.000. 120 extra indep seeds: mean -0.076, SD 0.586. corr at code lambda 0.06: H2 diff 0.368 [0.300, 0.436], mean represented 5.9.
- Co-pair cosines: corr lam0 mean 0.604; corr lam0.01 mean 0.913 (max 1.000); anti lam0 -0.784; anti lam0.01 -0.905. The 8 corr lam0 models with 5 represented features are exactly the D of about 0.71 cluster.

## Files opened
/tmp/val/Y/packet/spec.md, harness.py, run_main.py, analysis.py, tests/test_q3.py, results/analysis.json, results/q3.jsonl (copied to /tmp/val/Y/scratch/pk). Scripts in /tmp/val/Y/scratch: recompute.py, dist.py, repro.py, extra.py, extra2.py.

## Verdict
**Results stand after corrections.** H1, H2 and H3b reproduce and survive a pairing-permutation control. The H2 number should be restated for the spec's MSE lambda (0.37, not 0.31). H3a should be relabelled as an underpowered test, not evidence of an index artifact.
