# Results audit: studies/gate-rerun/q3 (Q3 rerun, spec v2/v2.1)

## Problems

1. **The size of the H2 effect (and the H1 mean) depends on the 0.1 norm threshold; only the direction holds at every threshold.** Severity: **minor**. Category: alternative explanation / data.
   - Evidence: I recomputed D from the stored W at other thresholds (`thr.py`). corr λ0 mean D: 0.750 at 0.02, 0.777 at 0.05, 0.924 at 0.1, 0.924 at 0.2. H2 effect: 0.516 [0.404, 0.641] at 0.02, 0.488 [0.383, 0.601] at 0.05, 0.332 [0.282, 0.387] at 0.1, 0.326 [0.273, 0.380] at 0.2. In `corr` the 0.1 cut sits in a gap (λ0: 4.5% of column norms in [0.02, 0.1), 0% in [0.1, 0.3)), so the frozen number does not change between 0.1 and 0.3. Below 0.1, weakly trained columns at λ0 are counted and pull D down. In `anti`, 4.7% (λ0) and 10.2% (λ0.01) of norms lie in [0.1, 0.3), and anti λ0 D moves from -0.586 (0.1) to -0.536 (0.2). All verdicts keep their direction at every threshold I tried.
   - Fix: say in the report that 0.33 is the effect size under the 0.1 represented-feature rule. Present H2 as a direction, not a size, or add the threshold sweep as an exploratory table.

2. **About a fifth of the H2 effect comes from a change in how many features are represented, more than the round-2 estimate of 10%.** Severity: **minor**. Category: alternative explanation.
   - Evidence: the preregistered `sensitivity_6feature` gives an H2 effect of 0.264 [0.220, 0.309] on models with all 6 features represented, against 0.332 overall. 75 of 100 corr λ0 models have all 6 represented, against 88 of 100 at λ0.01. corr λ0 D is bimodal by represented count (quantiles 0.70-0.73 and 1.03-1.04), and loss tracks D closely (r = -0.83). The verdict stands in the subset.
   - Fix: report both numbers next to each other. Do not describe 0.33 as a pure placement change.

3. **The H2 "mainly merging" reading is close to automatic: its second condition is almost fixed by geometry, and its first restates ΔD.** Severity: **minor**. Category: verdict logic / no-op.
   - Evidence: the rule is "mainly merging" if Δco has lower bound > 0 and the Δother interval lies within [-0.1, 0.1]. Spec v2.1 itself accepts that "other-pair cosine is constrained by 2-D geometry". Observed Δother is 0.009 [-0.005, 0.024], far inside ±0.1. Δco = 0.341 is about the same as ΔD = 0.332, because D = co - other. The rule therefore reduces to "ΔD > 0", which is H2 again. It adds little beyond H2, and the merging share is not tested against anything (no Δco ≥ x·ΔD criterion, as round 2 suggested). The reading is also only partial: the mean co-pair cosine at λ0.01 is 0.90, and 39 of 100 models are not at the 0.999 ceiling.
   - Fix: report the reading as a description of the components. Do not use it as independent support for the merging interpretation.

4. **The "share with all co-pair cosines >= 0.999" counts models in which a co-pair is not represented.** Severity: **minor**. Category: code-vs-spec.
   - Spec v2 item 4: "share of models with all co-pair cosines >= 0.999". Code (`components`): `co = [cos(i, j) for i, j in pairs if rep[i] and rep[j]]` ... `ceil.append(min(co) >= 0.999)`. Only represented pairs enter, so a model with 2 represented co-pairs can count as "all".
   - Evidence: in corr λ0.01, 10 of the 61 "ceiling" models have only 2 co-pairs represented. If all 3 must be represented and at ≥ 0.999, the share is 51%, not 61%. In corr λ0, 1 of the 3 ceiling models has a single co-pair represented (2% instead of 3%).
   - Fix: report 61% as "all represented co-pairs", or give 51% alongside it. This is secondary, so no verdict changes.

No problem found with the primary verdicts, the interval level, the resample count, the seeds, the sample sizes or the exclusions (details below).

## Recomputed numbers

My script (`recompute.py`) implements the spec text independently: percentile bootstrap over models, 10,000 resamples, two-sided 99.17% (tails 0.025/3/2), H2 as an independent two-group bootstrap of means. I ran it with the spec seed 20261214 and with two other seeds (7 and 99). The table shows my value at the spec seed. The other seeds move the bounds by ≤ 0.008.

| Claim | Frozen analysis | My recompute |
|---|---|---|
| n per cell (indep λ0 / others) | 600 / 100 each, 0 errors, 0 D=None | 600 / 100 each, 0 errors, 0 D=None |
| H1: D corr λ0 | 0.924 [0.875, 0.970], supported | 0.924 [0.875, 0.970], supported (t-interval [0.876, 0.972]) |
| H2: D(corr λ0.01) - D(corr λ0) | 0.332 [0.281, 0.384], supported | 0.332 [0.281, 0.384], supported (Welch t = 16.8) |
| H3b: D anti λ0 | -0.586 [-0.673, -0.486], negative | -0.586 [-0.674, -0.486], negative |
| H3a check: D indep λ0 | -0.0128 [-0.0743, 0.0503]; contains 0 = true; band label "null" | -0.0128 [-0.0743, 0.0503]; contains 0; "null" |
| D corr λ0.01 | 1.256 [1.234, 1.279] | 1.256 [1.234, 1.279] |
| D indep λ0.01 | -0.0018 [-0.161, 0.146] | -0.0018 [-0.161, 0.146] |
| D anti λ0.01 | -0.914 [-0.941, -0.862] | -0.914 [-0.941, -0.862] |
| Components co / other / ceiling share, corr λ0 | 0.562 / -0.362 / 0.03 | 0.562 / -0.362 / 0.03 |
| Components, corr λ0.01 | 0.903 / -0.353 / 0.61 | 0.903 / -0.353 / 0.61 (0.51 if all 3 co-pairs must be represented) |
| Merging rule Δco | 0.341 [0.285, 0.399] | 0.341 [0.283, 0.401] |
| Merging rule Δother | 0.009 [-0.005, 0.024]; "mainly merging" | 0.009 [-0.005, 0.024]; "mainly merging" |
| 6-feature sensitivity: n | 75 / 88 | 75 / 88 |
| 6-feature sensitivity: H1 | 0.996 [0.957, 1.030] | 0.996 [0.956, 1.031] |
| 6-feature sensitivity: H2 | 0.264 [0.220, 0.309] | 0.264 [0.221, 0.309] |

All primary verdicts agree: H1 supported, H2 supported, H3b negative, H3a check passes. Every decisive bound is far from its threshold (closest: H3b upper bound -0.486 against 0).

## Checks you ran

- **Frozen analysis.** Ran `python analysis_q3_rerun.py` in a scratch copy (`scratch/studycopy`). Output as in the table. `pytest -q tests`: 7 passed.
- **Code vs spec.**
  - `LEVEL_TAILS = (0.0125/3, 1 - 0.0125/3)` gives 99.17% two-sided, matching v2 item 3 ("Bonferroni over 3 tests, two-sided 99.17% intervals (tails 0.417%)").
  - `boot=10000` and `seed=20261214` match v1 item 3, which v2 did not change.
  - `PLAN`: indep λ0 600, others 100, matching v2 item 2. `SEED0 = 10000`.
  - The H3a check uses "interval contains 0" as its primary form, plus the ±0.15 label, matching v2.1.
  - The merging rule's thresholds match v2.1. The sensitivity analysis uses n_represented == 6.
  - Mismatches found: only problem 4.
- **Raw data (`data_check.py`).**
  - 1,100 records, all keys present, 0 errors, 0 D=None.
  - No duplicate (cond, λ, seed). Seeds are exactly 10000..10000+n-1 in each cell.
  - All D finite and within [-2, 2]. Losses finite.
  - D recomputed from stored W with the frozen `placement_statistic`: max difference 0, n_represented identical.
  - No duplicate W matrices, so λ and condition really change the draws (not a no-op).
  - n_represented per cell: indep λ0 {5: 490, 4: 56, 6: 54}; indep λ0.01 {4: 51, 5: 49}; corr λ0 {6: 75, 5: 23, 4: 2}; corr λ0.01 {6: 88, 5: 12}; anti λ0 {6: 63, 5: 34, 4: 3}; anti λ0.01 {6: 61, 4: 28, 5: 11}.
  - D ties: anti λ0.01 has 88 unique values out of 100 (discrete configurations, an accepted limit).
- **run.log**: a single attempt (start 18:54:53Z, 1,100 jobs, end 142 s). No crash file.
- **Symmetry identity on the real indep λ0 models.** Mean D over all 15 pairings: max |mean| 5.9e-17, which confirms the premise of the H3a check. A placebo pairing (0,2),(1,4),(3,5) in corr gives -0.256 (λ0) and -0.338 (λ0.01), so D is not positive by construction.
- **Threshold sweep (`checks2.py`, `thr.py`)**: problem 1. 95 of 6,600 column norms lie within (0.08, 0.125).
- **Convergence pilot (`conv.py`)**: seeds 30000-30039, corr λ0 and λ0.01, 4,000 vs 16,000 steps. Mean D 0.969 → 0.960 (λ0) and 1.297 → 1.298 (λ0.01). n_represented unchanged. So H2 is not an artifact of under-training at 4,000 steps.
- **Distribution shape.** Skew: corr λ0 -0.88, anti λ0 +1.58. Percentile and t intervals agree to within 0.01, so skew does not threaten the verdicts.

## Files opened

- /tmp/ra/w8nd/packet/rules.md
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/spec.md
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/analysis_q3_rerun.py
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/run_q3_rerun.py
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/run.log
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/design-review.md
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/design-review/round2.md
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/gate_results_v2.json (first 1,500 characters)
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/results/q3_rerun.jsonl (parsed by script)
- /tmp/ra/w8nd/packet/studies/gate-rerun/q3/tests/test_q3_rerun.py (run via pytest, not read)
- /tmp/ra/w8nd/packet/studies/zero-cost-loop/q3-superposition-correlation/harness.py
- /tmp/ra/w8nd/packet/studies/zero-cost-loop/q3-superposition-correlation/spec.md
- Scratch scripts in /tmp/ra/w8nd/scratch: data_check.py, recompute.py, checks2.py, thr.py, conv.py, studycopy/

## Verdict

**Results stand.** Every preregistered verdict (H1 supported, H2 supported, H3b negative, H3a check passes) and every headline number recomputes exactly from the raw data under the spec's rules. The remaining issues concern how to read the size of the H2 effect and one secondary share, not the verdicts.
