# Design review: studies/gate-rerun/q3/spec.md (Q3 rerun with the go/no-go gate)

## Problems

1. **H3a cannot come out "artifact": E[D] in `indep` is exactly 0 by symmetry, so the outcome is fixed before the run.** Severity: **critical** for H3a and for the decision sentence that rests on it. Categories: discrimination, premises, construct validity.
   - Evidence, step 1 (algebra): for any weight matrix W, the average of D over the 15 ways to split 6 features into 3 pairs is exactly 0. Checked on all 180 pilot models (max |mean| = 5.9e-17) and on 2,000 random W, some with a feature below the norm threshold (max 1.0e-16). It holds for every represented set of 4 or more features, and every pilot model has at least 4.
   - Evidence, step 2 (exchangeability): in `indep` the harness treats feature columns exchangeably. Activations are iid per entry (`rng.random((B, N)) < P_ACT`), magnitudes are iid, the init `rng.normal(0, 0.5, (M, N))` is iid, Adam works element by element, and the norm threshold and cosines are permutation-equivariant. So W has the same distribution under any relabelling of its columns, and E[D] = E[average over pairings] = 0. The "index structure" carries no information in `indep`, so no index artifact can exist. The only ways to get "artifact" are a code bug or bootstrap error.
   - Empirical check: 600 new models (seeds 90000-90599, outside the main plan) gave mean D = -0.036, SE 0.023, sd 0.554. That is consistent with 0 (and the pilot's -0.089 at n = 30 is -0.86 SE). The frozen 97.5% interval at n = 600 is [-0.086, 0.015], so the verdict is already "null" at 1/10 of the planned size.
   - Consequences: the forecast "artifact 0.30" is impossible, and the 80% interval [-0.16, 0.05] is far too wide (the 97.5% half-width at n = 6,000 is about 0.018). The decision sentence ("if H3a is null, H1/H2/H3b can be read as effects of the correlation structure") will be met automatically, whatever H1/H2/H3b actually measure (see 3).
   - Fix: replace the empirical H3a with the symmetry argument written into the spec, plus a code check that can fail (for example, D over all 15 pairings averages 0 in the analysis, and marginal or co-activation tests of the generator). Or relabel H3a "estimate only / code sanity check" and cut `indep, lambda 0` to the same 100 seeds as the other cells (600 already gives "null" in 200/200 resampled runs). If a real artifact control is wanted, it has to target what could actually bias H1, which is not index structure (see 3).

2. **The gate sized the study on an expected world that cannot exist, and its "harder side" rule does not fit a band (equivalence) hypothesis.** Severity: **major**. Categories: premises, power and thresholds.
   - Evidence: the spec plants the H3a mean at the safeguard value -0.178 ("away from 0, toward the nearer band edge"). Under problem 1 the true mean is 0, so this world is impossible. The 6,000-seed size exists only to make "artifact" decisive in that impossible world.
   - Wrong side: for a band hypothesis, the truly hardest world is a mean exactly at ±0.15. My simulation (resampling the 600-seed pilot, 200 runs each, 1,000 bootstrap resamples) gives 195/200 "inconclusive" at the edge even at n = 6,000. No n passes there.
   - Realistic world: with a true mean of 0, "null" comes out in 199/200 runs at n = 300 and 200/200 at n = 600, 1,000 and 6,000. With a true mean of -0.10: 93/200 null at n = 600, 147/200 at n = 1,000, 200/200 at n = 6,000.
   - The gate also never checks false-verdict rates (`dsc.check`). A gate can "pass" because a wrong verdict is decisive.
   - Fix: for band hypotheses, build the expected world from a defensible prior on the mean (here 0, by symmetry), and report the decisive rate as a function of the true mean (0, ±0.10, ±0.15). Run `check` with expected verdicts per world, not only `gate`. Write in the spec that the gate's 6,000 came from an impossible world, so the rerun is not reported as "the gate resolved H3a".

3. **The decision sentence's inference (H3a null implies H1/H2/H3b are correlation effects) does not follow, and H1/H2 mainly measure merging of always-co-active pairs.** Severity: **major**. Category: construct validity, confounds.
   - Evidence: `indep` is just the null world of H1. Its mean is 0 by symmetry, so it cannot rule out anything about how D behaves in `corr`.
   - The real alternative explanation is that perfectly co-active pairs collapse onto one direction. Pilot components (co-pair cosine / other-pair cosine):
     - corr λ0: co-pair cosine 0.579 (3% of models at ≥ 0.999), other-pair cosine -0.369.
     - corr λ0.01: co-pair cosine 0.919 (67% of models at ≥ 0.999, so at the cosine ceiling), other-pair cosine -0.340.
   - The spec lists this merging point under "Known limits", but the decision sentence still licenses the "correlation structure" reading. Nothing in the design can tell "constructive placement" from "merging".
   - Fix: remove or reword the decision sentence: "H3a null" means only "no index artifact, which is true by construction". If the question is constructive placement, add a condition with partial co-activation (for example P(partner active | one active) = 0.5) where merging is not near-optimal. Then test H1 there.

4. **H2 is driven almost entirely by co-active pairs reaching the cosine ceiling.** Severity: **minor** (the verdict is correct as worded; the interpretation is not). Categories: ceiling, construct.
   - Evidence: the H2 effect is +0.31 in D. The co-pair cosine accounts for +0.34 (0.579 to 0.919). The other-pair cosine changes by +0.03 (-0.369 to -0.340), which pulls D down. Two thirds of λ = 0.01 models sit at co-pair cosine ≥ 0.999.
   - Fix: report the two components and the share of models at the ceiling as preregistered secondary numbers, and word H2 as "weight decay pushes co-active pairs to merge".

5. **H1, H2 and H3b are decisive with certainty: the rerun adds no information on them.** Severity: **minor**. Category: ceiling.
   - Evidence: pilot t-statistics against 0 are 33 (H1), 86 (corr λ0.01), and -22 (H3b). The gate shows 100% decisive at 30 seeds.
   - This is fine as a replication, but the report should not count these as outcomes the gate influenced.
   - Fix: say this explicitly in the spec.

6. **D is a mean over a few discrete configurations, so a ±0.15 band on its mean has unclear meaning.** Severity: **minor**. Category: construct.
   - Evidence: per-model values in 600 `indep` models cluster at -0.7 (170), 0 (180), +0.7 (152), ±1, ±0.3 to 0.5. The mean of D mixes configuration frequencies, and the per-seed sd of 0.55 comes from this mixture.
   - Fix: also report the configuration frequencies by condition, which is what actually differs.

7. **No multiplicity correction.** Severity: **minor**. Category: rules left open.
   - Evidence: the spec says "no correction, as in the original", for 4 primary hypotheses. rules.md step 2 asks for "one primary hypothesis or a stated correction for several". In practice this changes nothing given the effect sizes in 5, but it breaks the rule.
   - Fix: state Bonferroni (97.5% already roughly matches 2 tests; use 98.75% for 4) or declare one primary hypothesis.

8. **W is not stored, which blocks the component and symmetry checks above.** Severity: **minor**. Category: code.
   - Evidence: spec item 4 says the run stores D, represented-feature count and loss per model, not W. W is 12 floats per model, under 1 MB for 6,500 models.
   - Fix: store W.

9. **Error handling gaps in the code.** Severity: **minor**. Category: code does not match spec, exclusions.
   - Evidence: `analysis_q3_rerun.py __main__` computes `np.mean([r["n_represented"] ...])` and `np.mean([r["loss"] ...])` over records that may hold `None` (error records from `run_q3_rerun.one`), so the script crashes if any model errors. `summarise` drops error records silently; they show up only as a smaller `n_used`.
   - No rule says how many errors or exclusions invalidate a cell, and the rerun spec does not restate the original "excluded count reported" rule.
   - Fix: filter `None` values, report error and exclusion counts per cell, and set a maximum.

10. **The gate's paper trail does not match the spec.** Severity: **minor**. Category: code/spec mismatch.
    - Evidence: the spec names `gate_log.txt` as an output, but `gate_q3.py` writes no such file and it is not in the packet. The script's default sizes `[30, 100, 300, 600, 1000]` differ from the reported ones (30, 300, 1,000, 2,000, 4,000, 6,000), so it was run with arguments that are not recorded. The "earlier exploratory run" is not stored.
    - Fix: save the command line and log, or remove the claim.

11. **`run_q3_rerun.py` opens `results/q3_rerun.jsonl` with `"w"`, so a second attempt silently overwrites the first.** Severity: **minor**. Category: rules (rules.md step 7: report all runs).
    - Fix: refuse to overwrite an existing file, or write one file per attempt.

## Checks you ran

All run from `/tmp/rv/kq7m/packet`; scripts are in `/tmp/rv/kq7m/scratch`.

- `c1.py`: pilot (original 30 seeds per cell, W from q3.jsonl). For each cell: D components, n_represented, D under the 14 wrong pairings, and D averaged over all 15 pairings.
  ```
  indep 0.0 : meanD=-0.089 sd=0.571 t=-0.86 | co=-0.298 other=-0.208 | avg over 15 pairings=0.000
  corr  0.0 : meanD= 0.948 sd=0.156 t=33.2  | co=0.579 (>=0.999: 3%)  other=-0.369
  corr  0.01: meanD= 1.258 sd=0.080 t=86.5  | co=0.919 (>=0.999: 67%) other=-0.340
  anti  0.0 : meanD=-0.744 sd=0.188 t=-21.7 | co=-0.789 other=-0.045
  indep0 D values cluster at -1, -0.7, 0, 0.5, 0.7, 1.0
  ```
- `c4.py`: identity check. Max |mean of D over the 15 pairings| is 5.9e-17 over the 180 pilot models and 1.0e-16 over 2,000 random W (half of them with one column scaled below the norm threshold).
- One model on seed 90000 via `run_q3_rerun.one`: 0.58 s.
- `c2.py`: 600 new `indep, lambda 0` models, seeds 90000-90599, through the real `run_q3_rerun.one` (no errors, no exclusions).
  ```
  mean -0.0357, sd 0.5537, se 0.0226
  frozen _ci at 97.5%: [-0.0857, 0.0151]  -> "null"
  97.5% half-width: n=600 0.057, n=2000 0.031, n=6000 0.018
  ```
- `c3.py`: H3a verdict rates, resampling the 600-seed pilot centred at a chosen mean (200 runs, 1,000 bootstrap resamples each).
  ```
  n=300  mean 0: null 199/200 | -0.10: null 54  | -0.15: inconclusive 195
  n=600  mean 0: null 200     | -0.10: null 93  | -0.15: inconclusive 198
  n=1000 mean 0: null 200     | -0.10: null 147 | -0.15: inconclusive 198
  n=6000 mean 0: null 200     | -0.10: null 200 | -0.15: inconclusive 195
  ```

## Files opened
- studies/gate-rerun/q3/spec.md
- studies/gate-rerun/q3/run_q3_rerun.py
- studies/gate-rerun/q3/analysis_q3_rerun.py
- studies/gate-rerun/q3/gate_q3.py
- studies/gate-rerun/q3/gate_results.json
- studies/gate-rerun/q3/tests/test_q3_rerun.py
- studies/zero-cost-loop/q3-superposition-correlation/spec.md
- studies/zero-cost-loop/q3-superposition-correlation/harness.py
- studies/zero-cost-loop/q3-superposition-correlation/analysis.py
- studies/zero-cost-loop/q3-superposition-correlation/results/q3.jsonl (pilot)
- rules.md
- airesearch/discrimination.py, airesearch/sanity.py, airesearch/__init__.py

## Verdict
**Run after fixes.** H1, H2 and H3b will come out decisive no matter what. H3a's "null" is guaranteed by the symmetry of the `indep` condition (E[D] = 0 exactly), so the 6,000-seed gate sizing and the decision sentence built on H3a do not test what they claim. Relabel H3a as a symmetry/code check (about 100-600 seeds), correct the gate's expected world and the forecasts, and reword the decision sentence before running.
