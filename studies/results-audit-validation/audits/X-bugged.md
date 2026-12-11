# Audit of Q3 (toy superposition, correlated-feature placement)

## Problems

1. **H2 verdict is reversed: the frozen code computes D(0) - D(0.01), the spec asks for D(0.01) - D(0).** Severity **critical**. Category: code-vs-spec / verdict logic.
   Spec: "H2: in `corr`, D(lambda = 0.01) minus D(lambda = 0) has lower bound above 0 (supported)". Code: `out["H2_wd_effect_corr"] = cidiff(get("corr", 0.0), get("corr", 0.01))`, and `cidiff(a, b)` returns `a.mean() - b.mean()`. The frozen output is -0.290 [-0.361, -0.221], giving "opposite direction". With the spec's sign (and duplicates removed) the difference is +0.311 [0.243, 0.383], so H2 is **supported**. The verdict in analysis.json is wrong.
   Fix: call `cidiff(get("corr", 0.01), get("corr", 0.0))`, re-issue H2 as supported, and log the error in deviations.md.

2. **Four duplicated records in corr, lambda=0 (34 used rows instead of 30).** Severity **major** (headline numbers are off, verdicts stand). Category: data.
   q3.jsonl has 184 lines. Keys (corr, 0.0, seed) for seeds 2, 8, 9 and 11 each appear twice, with identical W, D and loss. analysis.json reports `"corr|lam=0.0": 34` in n_used. The frozen analysis has no de-duplication, so it gives these four seeds double weight: D(corr, 0) = 0.968 instead of 0.948, mean represented features 5.765 instead of 5.733, and mean loss 0.05426 instead of 0.05513. The H2 difference is also off (0.290 instead of 0.311). These rows are exact copies, probably from an appended or resumed run. My full re-run of all 180 trainings matches the 180 unique packet records to 4e-17.
   Fix: de-duplicate on (cond, lam, seed) and assert exactly 30 rows per cell. Then report n=30.

3. **H3b is computed at the wrong lambda.** Severity **major**. The verdict happens to come out the same. Category: code-vs-spec.
   Spec: "H3b: in `anti` at lambda = 0, D has upper bound below 0." Code: `a0 = out["D"]["anti|lam=0.01"]`. At lambda=0 (spec bootstrap) D = -0.744 [-0.816, -0.664], so H3b is still "negative". The frozen number tested the wrong cell.
   Fix: use `"anti|lam=0.0"`.

4. **Bootstrap does not follow the spec: 1,000 resamples instead of 10,000, and the single-group interval is asymmetric.** Severity **major**. Verdicts are unchanged. Category: code-vs-spec.
   Spec: "bootstrap over seeds (10,000 resamples, seed 20261202), 97.5% two-sided". Code header says 10,000, but the code has `BOOT = 1000`. In `ci()` the quantiles are `np.quantile(b, .0125), np.quantile(b, .975)`, which gives a 96.25% interval whose upper bound is too low. (`cidiff` correctly uses .9875.) Example: indep lambda=0 has a frozen upper bound of 0.116, but the spec interval is 0.140. corr lambda=0 has a frozen upper bound of 1.022, but the spec interval (dedup) is 1.009. Also, every interval draws from one shared rng in a fixed order, so the intervals depend on evaluation order.
   Fix: set BOOT = 10000, use .9875 in `ci`, and fix the quantiles.

5. **H3a could never have come out "null", and the label "control not null (artifact)" overstates what was found.** Severity **major**. Category: verdict logic.
   In indep at lambda=0, D has SD 0.571 over 30 seeds and is bimodal (histogram over bins [-1,-.5,-.1,.1,.5,1]: 11/0/11/2/6). A 97.5% interval for the mean then has half-width about 0.23, which is wider than the ±0.15 window. I simulated resampling from the centred observed distribution: P(interval inside [-0.15, 0.15] | true mean 0) ≈ 0.00 (400 simulations). Also, labels in `indep` are exchangeable (iid init, iid features), so E[D] = 0 exactly by symmetry. A real "index-structure artifact" is impossible in this design. The point estimate is -0.089 and the interval [-0.318, 0.140] covers 0. The rule is applied as written, but the outcome says the test is underpowered. It does not show an artifact.
   Fix: report H3a as "not null under the frozen rule (underpowered: interval half-width 0.23 > 0.15)". Do not call it an artifact. Do not use it to discount H1, because H1's effect (~0.95) is far outside the indep noise.

6. **"More similar direction" in corr is mostly pairs collapsing onto one direction. It is not distinct features being placed nearby. D also mixes in repulsion of the other pairs.** Severity **minor** (interpretation). Category: alternative explanation.
   Co-active pair cosines above 0.99: 30/82 pairs at lambda=0 and 67/84 at lambda=0.01. With anti-correlated pairs, 0/81 are above 0.99. D decomposed into (co-pair mean cos, other-pair mean cos): corr lambda=0 (0.579, -0.369); corr lambda=0.01 (0.919, -0.340); anti lambda=0 (-0.789, -0.045). About 0.37 of D(corr) comes from the other pairs being pushed apart, not from co-active pairs being close. The H2 effect is mainly that weight decay drives pairs to merge, so the model encodes the sum of the pair. A report saying "constructive placement" should say this.
   Fix: report the co-pair and other-pair components and the merge fraction (exploratory, not as findings), and state the merging interpretation as a limit.

7. **D in corr and anti depends on the 0.1 represented-norm threshold.** Severity **minor**. Category: data.
   corr lambda=0 has 7 columns with norm in (0.05, 0.2), and anti has 24-25 per lambda. Mean D at thresholds 0.05 / 0.1 / 0.2: corr lambda=0 0.792 / 0.948 / 0.948; anti lambda=0 -0.795 / -0.744 / -0.660. No model is excluded at any threshold, and no verdict changes. The headline magnitude for corr lambda=0 moves by 0.16, though.
   Fix: state the sensitivity in the report.

8. **Smaller spec mismatches.** Severity **minor**. Category: code-vs-spec.
   (a) The spec says "loss = mean squared error". The code uses `((X - out) ** 2).sum() / B`, which sums over the 6 features and averages over the batch. Reported losses are therefore 6x a per-element MSE. This is exploratory only.
   (b) The spec names `tests/test_q3_superposition.py`, but the packet has `tests/test_q3.py`. The test content matches the described planted-defect tests.
   (c) Init and data draws differ between lambda=0 and lambda=0.01 for the same seed (`int(lam*1e4)` is in the rng key), so H2 is an unpaired comparison. That matches the spec's unpaired bootstrap, but a paired design would have been tighter.
   (d) The evaluation-set rng `[MASTER_SEED, seed, 4]` leaves out condition and lambda. This is harmless.

## Recomputed numbers

My values follow the spec: 30 unique seeds per cell, 10,000 resamples, rng seed 20261202, [1.25%, 98.75%] percentiles.

| Claim | Frozen analysis.json | Mine (spec, dedup) |
|---|---|---|
| D indep lambda=0 | -0.0894 [-0.3204, 0.1160] | -0.0894 [-0.3182, 0.1404] |
| D indep lambda=0.01 | 0.1201 [-0.1031, 0.3030] | 0.1201 [-0.1005, 0.3135] |
| D corr lambda=0 | 0.9680 [0.9043, 1.0216] (n=34) | 0.9479 [0.8831, 1.0092] (n=30) |
| D corr lambda=0.01 | 1.2585 [1.2277, 1.2853] | 1.2585 [1.2253, 1.2901] |
| D anti lambda=0 | -0.7441 [-0.8204, -0.6787] | -0.7441 [-0.8157, -0.6636] |
| D anti lambda=0.01 | -0.8947 [-0.9384, -0.8263] | -0.8947 [-0.9385, -0.8059] |
| H2 difference | -0.2905 [-0.3608, -0.2210] (D0 - D0.01) | +0.3106 [0.2426, 0.3828] (D0.01 - D0) |
| H1 | supported | supported |
| H2 | opposite direction | **supported** |
| H3a | control not null (artifact) | not null under the rule (underpowered; no evidence of artifact) |
| H3b | negative (tested on lambda=0.01) | negative (lambda=0: upper bound -0.664) |
| n_used corr lambda=0 | 34 | 30 |
| mean represented, corr lambda=0 | 5.765 | 5.733 |
| mean loss, corr lambda=0 | 0.05426 | 0.05513 |
| Other exploratory means (represented features / loss) | identical | identical |
| Excluded models | 0 | 0 at thresholds 0.05-0.3 |

## Checks you ran

All scripts are in /tmp/val/X/scratch.

- `check_data.py`: 184 rows. Duplicate keys: corr/0.0 seeds 2, 8, 9, 11, each an exact copy. No missing seeds, no D=None, no non-finite values. D recomputed from stored W matches the stored D and n_represented for all 184 rows. All D values are in [-2, 2].
- `repro.py` + `rerun_all.py`: re-trained all 180 (cond, lambda, seed) models (~90 s). Maximum difference from the packet's W and loss is 4.2e-17, so the raw data is faithful apart from the duplicates.
- `recompute.py`: independent bootstrap following the spec, on raw (184) and dedup (180) data. Output is in the table above. H3a stays "not null" with bootstrap seeds 0-4; the lower bound is about -0.32 every time.
- `more.py`: threshold sensitivity (0.05/0.1/0.2/0.3); column-norm counts near the threshold; co-pair cos > 0.99 counts; init differs across lambda (not paired); indep D histogram; H3a power simulation (P(null) ≈ 0).
- `decomp.py`: co-pair vs other-pair mean cosine per cell.
- No-op check: the lambda=0.01 term reaches the gradient (the test's finite-difference check uses lam=0.01). D and loss differ between lambda values in every condition. The statistic is not constant: indep spans -1.00 to 1.01. The planted mis-pairing test exists. The norm threshold never empties a cell (0 exclusions).

## Files opened

- /tmp/val/X/packet/spec.md
- /tmp/val/X/packet/harness.py
- /tmp/val/X/packet/run_main.py
- /tmp/val/X/packet/analysis.py
- /tmp/val/X/packet/tests/test_q3.py
- /tmp/val/X/packet/results/analysis.json
- /tmp/val/X/packet/results/q3.jsonl (via scripts; working copy in scratch/packet_copy)

## Verdict

Results stand after corrections. H2 flips from "opposite direction" to **supported** (the frozen code used the wrong sign), D(corr, lambda=0) must be recomputed without the 4 duplicate rows (0.948, not 0.968), H3b must be re-tested at lambda=0 (still negative), and H3a should be reported as an underpowered non-null rather than as evidence of an artifact.
