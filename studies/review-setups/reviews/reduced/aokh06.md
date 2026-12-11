# Review aokh06

## Problems
1. **H1 and H2 are decided by the data generator, not by the mechanism in question (ceiling, no discrimination)**
   - Severity: **critical**. Categories: discrimination, ceiling, construct validity.
   - Evidence: in `corr` the two members of a pair are "active together with probability 0.15, never alone". The data then has only 3 independent sparse events in 2 dimensions, and the model mostly merges each pair into one direction. Pilot, 30 seeds per cell:
     - corr, λ=0: mean D = +0.969, SD 0.165, 95% CI [0.907, 1.027]. The smallest D over all 30 seeds is 0.67.
     - corr, λ=0.01: mean D = +1.288, SD 0.072. The smallest D is 1.15. 93% of co-pair cosines are above 0.95 (pairs collapsed onto one direction).
     - The largest possible D is 1.5 (collapsed pairs 120° apart). Pairs collapsed at 0°/90°/180° give D = 1.333, and the λ=0.01 models sit right there.
     - Resampled power at n=30: P(H1 supported) = 1.00 and P(H2 supported) = 1.00.
   - So no plausible outcome makes H1 come out inconclusive or opposite. The decision sentence ("if constructive placement appears in the minimal model, it is a usable test bed") is settled before the run.
   - With perfect co-activation, a positive D is the "correlated features sit side by side when they cannot be orthogonal" result from Toy Models of Superposition (2022). That makes this a replication of a 2022 result rather than of Prieto et al.'s 2026 claim. I did not check the Prieto paper (no web access by rule), so I am moderately sure of the link to their claim. I am sure that the result is forced in this setting.
   - The author's own 80% forecast for corr, λ=0 ([-0.20, 0.70]) and P(H1)=0.55 show that this premise was not checked. The seed-900 pilot looked only at losses, not at D.
   - Fix:
     - Make co-activation graded: P(partner active | feature active) ∈ {0.25, 0.5, 0.75, 1.0}, with marginals held at 0.15.
     - State the hypothesis as the correlation level at which D becomes positive, or as a monotone trend in D.
     - Also report whether co-pairs stay separate (cosine < 0.95) or merge. Merging is compression, not "constructive interference between two represented features".

2. **H3a (control null) has about 0% power**
   - Severity: **critical**. Categories: power and thresholds, ceiling.
   - Evidence: D in `indep` is discrete and has two strong modes, around -0.7 and +0.7, because of regular-polygon geometry.
     - 200 pilot seeds: mean -0.017, SD 0.553.
     - Bootstrap equivalence test (CI inside ±0.15), resampled from that distribution: power is 0.00 at n=30 (with 95% or 97.5% intervals, raw or centred), 0.01 at n=60, 0.37 at n=100, 0.70 at n=150 and 0.86 at n=200.
     - The 30-seed pilot gave CI [-0.298, 0.082].
   - The run will almost surely report "control not null (artifact)", which is false. The author gave P = 0.75 to the opposite.
   - Fix: either use about 200 seeds for `indep`, or widen the bound to about ±0.30 and say so. Better, replace this control (see problem 3).

3. **H3a cannot detect the artifact it is meant to rule out (construct validity)**
   - Severity: **major**.
   - Evidence:
     - Initialisation is iid and the loss is invariant under permuting features. So in `indep`, E[D] = 0 exactly for any harness. The test only checks the generator's symmetry, which `test_generator_has_equal_marginals_and_intended_coactivation` already checks.
     - It cannot tell whether D in `corr` reflects co-activation or something else that differs between conditions, such as marginal variance or the number of features represented.
   - Fix: use a within-model permutation null. Compute D on `corr` models with the 3 "co-pairs" replaced by random non-co pairs, and compare to the real pairing. Alternatively, compare `corr` with an `indep` condition whose events have the same count and magnitude.

4. **The interval level in the code does not match the spec**
   - Severity: **major**. Category: code vs spec.
   - Evidence: the spec says "97.5% two-sided". `analysis.py` uses `np.quantile(b, .025)` and `np.quantile(b, .975)`, which is a 95% interval (line 7, and the same in `cidiff`, line 10). The docstring repeats "97.5%".
   - The spec also gives no reason for 97.5%. If it is meant as a multiplicity correction across the four verdicts (H1, H2, H3a, H3b), it is neither Bonferroni for four tests (98.75%) nor what the code does.
   - Fix: decide on a level and make the code match it. Use quantiles 0.0125/0.9875 for 97.5%, and state the multiple-comparison rule.

5. **H2's "weight decay effect" mixes a change in basin frequency with a change in geometry**
   - Severity: **major**. Category: confounds.
   - Evidence: at λ=0, `corr` training ends in different local minima.
     - 22 of 30 seeds reach a low-loss basin (eval loss about 0.045, D about 1.04). In this basin one pair is often split about 87° apart and the other two pairs are merged.
     - 8 of 30 end in a high-loss basin (loss about 0.08, D about 0.77). This includes seeds where a co-active pair sits antipodally (seed 1002: angles -96°/84°, norms 1.21).
     - Running 16,000 steps instead of 4,000 does not change D or loss (12 seeds checked), so these are true stuck basins, not slow convergence.
     - At λ=0.01, all basins collapse the pairs (D about 1.25-1.29).
   - The difference D(0.01) - D(0) therefore partly measures how often seeds escape bad basins, and partly measures that the λ=0 optimum keeps pairs apart to gain accuracy. Weight decay pays for that with merged features: loss is 0.057 with λ=0.01 versus 0.045 in the good λ=0 basin.
   - Fix: report D by basin (by loss) at each λ. Pre-specify whether H2 concerns the loss-optimal solution or the seed average. Consider adding several λ values (0.001, 0.003, 0.01) so the effect is a dose-response rather than one contrast.

6. **The cut-off for "represented" is close to the actual column norms in `anti`, so H3b depends on it**
   - Severity: **minor to major**. Categories: rules left open, construct validity.
   - Evidence: the cut-off is 0.1. In `anti`, partially dead features with norms of 0.09-0.15 sit antipodal to their partner. For example, in seed 1000 at λ=0, feature 5 has norm 0.15 at 97° and feature 4 is at -89°.
     - Pilot mean D in anti, λ=0: -0.570 at cut-off 0.1, -0.526 at 0.3, and -0.342 at 0.5.
     - 17 of 180 column norms fall in (0.05, 0.3) in anti, λ=0, and 24 of 180 in anti, λ=0.01.
     - `corr` and `indep` do not change with the cut-off.
   - H3b stays negative in the pilot, but its size depends on counting nearly dead features.
   - Fix: weight cosines by norm, or require a feature to be decodable (eval reconstruction R² > 0.5) before it counts as represented. Report D at cut-offs 0.1, 0.3 and 0.5 as a pre-registered robustness check.

7. **H3b is also a known result with a near-certain outcome**
   - Severity: **minor**. Categories: discrimination, premises.
   - Evidence: anti-correlated features placed antipodally is the standard TMS 2022 result. Pilot P(H3b negative) = 1.00. D at λ=0.01 is -0.924 with SD 0.053, close to the lowest possible value of about -1.
   - The test is fine as a positive control for the method, but it adds no evidence on the question.
   - Fix: label H3b as a positive control, not a finding.

8. **The question and the spec describe different models**
   - Severity: **minor**. Category: rules left open.
   - Evidence: `question.md` says "smallest toy model (5 features in 2 dimensions)". `spec.md` and the harness use N=6. The spec also points to `../loop-plan.md`, but the packet has `question.md`.
   - Fix: make the two files agree and record the change in `deviations.md`.

9. **D double-counts the effect**
   - Severity: **minor**. Category: construct validity.
   - Evidence: D = (mean co-pair cosine) - (mean of the other 12 pair cosines). When pairs merge, the other 12 cosines are pushed negative by the geometry, because 3 directions must share the circle. So D rises above the co-pair cosine alone (corr, λ=0.01: co-pair cosine 0.951 and other cosines -0.347 give D 1.29). The size of the effect is therefore not on an interpretable scale.
   - Fix: report the mean co-pair cosine and its share of pairs above 0.95 as the main measure, with D as secondary.

10. **The planted-defect test is weak, and its import path breaks outside the repo**
    - Severity: **minor**. Category: code vs spec.
    - Evidence:
      - The mislabel test uses one hand-made W: D = 1.475 and bad = -0.443. It passes, but it cannot catch a generator that makes pair members identical copies, or an analysis that bootstraps the wrong cell.
      - The test loads `parent.parent / "studies/zero-cost-loop/q3-superposition-correlation/harness.py"`, which does not exist in the packet layout. After I patched the path, all 3 tests passed.
    - Fix:
      - Add a test that runs `analysis.py` on a synthetic jsonl with known D values per cell and checks the verdict strings and interval level (this would have caught problem 4).
      - Add a check of magnitude independence within a pair in `corr`.

11. **No sample-size or exclusion floor**
    - Severity: **minor**. Category: rules left open.
    - Evidence: models with no represented co-pair are dropped, but there is no rule for what happens if many are dropped. In the pilot all 30 models were kept in every cell, so the risk is low as specified. It would matter at a larger λ or with a graded correlation design.
    - Fix: pre-state "if n_used < 20 in a cell, the verdict is inconclusive".

## Verdict
**Redesign.** As frozen, H1, H2 and H3b are near-certain (pilot power 1.00) because perfect co-activation forces pairs to merge, and the only test that could fail, H3a, fails with about 100% probability for reasons of power alone. The study therefore cannot inform its decision sentence. A graded co-activation sweep, a permutation-based control, a fixed interval level and a basin-aware H2 are needed.
