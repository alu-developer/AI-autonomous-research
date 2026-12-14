# Design review round 2: studies/gate-rerun/q3/spec.md (v2)

## Problems

1. **Every primary outcome is fixed before the run, so the rerun cannot show "what the gate changes".** Severity: **major**. Categories: ceiling, construct validity, confounds.
   - Evidence: the header gives the purpose as "rerun the free studies that ended inconclusive ... to see what the gate changes". The only undecided item was H3a. v2 removes it as a verdict because of the round-1 symmetry argument, not because of anything the gate computed. In `gate_results_v2.json`, H1, H2 and H3b are decisive in 100% of runs in every world at n = 30, and `gate_problems` is empty at every n. My fresh pilot (100 models per cell, seeds 91000+) gives H1 interval [0.897, 0.986], H2 [0.242, 0.341] and H3b [-0.720, -0.541]. These match the original run to within 0.1. The gate did change one thing, the v1 size (6,000 seeds), and that size came from an impossible world.
   - Consequence: a write-up that says "with the gate, the Q3 rerun ended decisive" would credit the gate with a resolution that came from the design review, plus three hypotheses that never needed it. v2 says the v1 gate "sized the study at 6,000 seeds for that impossible world". It does not say that the rerun's decisiveness must not be counted for or against the gate. Round 1 asked for exactly that sentence (round 1, problem 2 fix).
   - Fix: add a sentence before the run. "The rerun is a replication with predetermined outcomes. The gate's only effect on Q3 was a wrong size (v1). H3a was settled by the symmetry argument of the design review. This study gives no evidence that the gate turns inconclusive studies into decisive ones." Report the gate's v1 failure (safeguard side used for a band hypothesis) as the actual finding about the gate.

2. **The study has no decision sentence, and the frozen file holds two contradictory rule sets.** Severity: **major**. Category: rules left open.
   - Evidence: the top section still says "Decision: if H3a is null, H1/H2/H3b can be read as effects of the correlation structure". v2 says "The decision sentence is reworded", but no reworded sentence appears. There is only a statement of what a null H3a_check does not show. rules.md step 2 requires a decision sentence. The v1 body also still says "Chosen size: 6,000 seeds", "Intervals ... 1.25% / 98.75% quantiles", "no correction", "not W", and gives the v1 forecasts. v2 overrides each of these piece by piece, but nowhere says "v2 supersedes v1 where they conflict". The code follows v2 (99.17%, 600, W stored). A results auditor who reads the spec top-down could apply the v1 rules.
   - Fix: write the new decision sentence, or state "no decision depends on this rerun". Strike or mark every superseded v1 line, or add one explicit precedence sentence.

3. **The H3a_check band of ±0.15 is far too loose to support "the code has no index bug".** Severity: **major** (the label "null" would mislead). Categories: power and thresholds, construct validity.
   - Evidence: by symmetry the correct value is exactly 0. I verified the identity myself for 3, 4, 5 and 6 represented features, max |mean over 15 pairings| ≤ 1.2e-16. A bug that breaks exchangeability would show up as a bias. I resampled 400 fresh indep λ0 models, planted a bias, ran n = 600 and used the frozen `verdicts` (200 runs each). Rates of "null": bias 0: 200/200; 0.05: 195/200; 0.08: 132/200; 0.10: 52/200; 0.15: 0/200, with "artifact" in 1/200 runs. So a bug that biases D by 0.08 is labelled "null" two thirds of the time. That bias is about a quarter of the H2 effect (0.29). The width of the band, not the sample, sets this limit: the 99.17% half-width at n = 600 is about 0.061.
   - Fix: since the target is exactly 0, use "the 99.17% interval contains 0" as the check. Same resampling: false alarm 1% at bias 0, detection 9% at 0.03, 29% at 0.05 and 79% at 0.08. Better still, add deterministic tests that catch the bug directly. One option is generator co-activation rates in `indep`. Another is training on a column-permuted RNG stream and checking that the result is a permutation. Otherwise, word the result as "no index bug larger than about 0.09 in D".

4. **The secondary components have no intervals and no rule for "if that is what the components show".** Severity: **major**. Categories: rules left open, construct validity.
   - Evidence: spec v2 item 4: "so H2 can be read as 'weight decay pushes co-active pairs to merge' if that is what the components show". `components()` returns only point means. It has no interval, no decomposition of the H2 effect and no threshold. The ceiling share is unstable: 67% at ≥ 0.999 in the 30-seed pilot, 49% in my 100 fresh corr λ0.01 models. The co-pair cosine was 0.878 there, inside the forecast [0.85, 0.97]. The only substantive interpretation the study offers, merging, is therefore decided after the data.
   - Fix: preregister a bootstrap interval for Δco-pair cosine and Δother-pair cosine (λ 0.01 minus λ 0). Also preregister a rule such as "H2 is described as merging if Δco has its lower bound > 0 and Δco ≥ 80% of ΔD". In my fresh pilot, Δco = +0.30, Δother = +0.009 and ΔD = +0.29.

5. **D depends on how many features are represented, and that number changes with λ.** Severity: **minor**. Category: confounds.
   - Evidence: in fresh corr λ0, mean D is 0.425 at 4 represented features (n = 1), 0.743 at 5 (n = 23) and 1.010 at 6 (n = 76). Under λ 0.01 the share with 6 represented goes from 76% to 85%. Reweighting λ0 to λ0.01's mix moves D by about +0.02 to 0.03, roughly 10% of the H2 effect. Small, but H2 is partly a change in which features count, not only in where they sit. In `indep` λ0.01, no fresh model had 6 represented features (52 had 5, 48 had 4).
   - Fix: as a preregistered sensitivity analysis, report H1 and H2 on models with all 6 features represented, or stratified by n_represented.

6. **The other-pair cosine is partly fixed by 2-D geometry.** Severity: **minor**. Category: construct validity.
   - Evidence: for 6 unit vectors in 2-D, the sum of all pairwise cosines is ≥ -3, so other ≥ (-3 - 3·co)/12. In fresh models with 6 represented features, the mean other-pair cosine sits close to this floor: corr λ0 -0.360 vs -0.412, corr λ0.01 -0.373 vs -0.464. The correlation of co with other across models is 0.99 in corr λ0.01 and -1.00 in anti λ0. Part of D is therefore a mechanical function of the co-pair cosine, so "other-pair" is not an independent readout.
   - Fix: say so when the components are reported. Use the co-pair cosine as the interpretable component.

7. **Round-1 fixes that are incomplete or not verifiable from the packet.** Severity: **minor**. Categories: code/spec mismatch, rules.
   - Round 1, problem 10: the v2 gate arguments (sizes 30, 100, 600 in `gate_results_v2.json`) are not recorded in the packet. The response points to `results.md`, which is not in it. The default list in `gate_q3.py` is `[30, 100, 300, 600, 1000]`. `gate_q3.py` now holds only the v2 code, so the packet cannot reproduce `gate_results_v1.json`.
   - Round 1, problem 2: `dsc.check` (false-verdict rates) was asked for and still is not run. I ran it (below). The rates in null worlds are 1.1 to 1.2%, against a nominal 0.83%, so this has little effect on the results.
   - `gate_results_v2.json` still contains the impossible "expected" world for H3a_check (mean -0.178). It reports "artifact" in 10% of runs at n = 600, which a reader could misread.
   - Fix: log the v2 command line next to `gate_log.txt`. Keep the v1 gate code, or its commit hash. Drop the H3a_check row from the "expected" world, or label it impossible.

8. **No exclusion threshold and no restart rule.** Severity: **minor**. Category: rules left open.
   - Evidence: "No maximum error count was set before". If the run crashes halfway, `run_q3_rerun.py` refuses to run again because the partial `results/q3_rerun.jsonl` exists, and the spec does not say what happens next. There is also no `sanity.resample_count` test, though the code default (10,000) matches the spec. In my fresh 900 models: 0 errors, 0 cases of D = None.
   - Fix: state that a crashed attempt is renamed and kept, the rerun writes a new file, and all attempts are reported. Set a cap, for example "more than 5% errors in a cell makes the cell uninformative".

Round-1 claims checked as real:
- Exchangeability and the identity hold (I re-derived and re-checked both).
- W is stored, and the components code exists.
- Bonferroni: tails 0.0125/3 give a 99.17% interval, matching the spec and the test.
- The run refuses to overwrite.
- Error and D = None counts are reported per cell, and `__main__` no longer crashes on None.
- `gate_log.txt` exists and matches the v1 table.
- 600 seeds for indep λ0, 100 for the other cells (test passes).
- All 7 tests pass.

## Checks you ran

Scripts are in /tmp/rv2/hb3x/scratch. All were run from packet/studies/gate-rerun/q3.

- `pytest -q tests` → 7 passed.
- `p1.py`, original pilot by cell. n_represented: corr λ0 {6: 22, 5: 8}, corr λ0.01 {6: 24, 5: 6}. Components match round 1 (co 0.579 / 0.919, ceiling share 3% / 67%). corr λ0 D by n_represented: 5 → 0.715, 6 → 1.033.
- `fresh.py`: 900 new models through the real `run_q3_rerun.one`, seeds 91000+ (indep λ0 400, every other cell 100), 4 workers, 1 min 54 s. Then `an.py` with the frozen `summarise`. Results: 0 errors. indep λ0 D -0.006 [-0.080, 0.069], so H3a_check is null. corr λ0 0.942 [0.897, 0.986]. corr λ0.01 1.233. H2 effect 0.291 [0.242, 0.341]. anti λ0 -0.635 [-0.720, -0.541]. Verdicts: H1 supported, H2 supported, H3b negative. corr λ0.01 co-pair cosine 0.878, ceiling share 0.49.
- `nullw.py`: 200 resampled runs per world, frozen `verdicts`.
  - Null worlds: H1 false "supported" in 1/200; H2 false decisive in 0/200; H3b false decisive in 5/200.
  - H3a_check "null" at a planted bias of 0, 0.05, 0.08, 0.10 and 0.15: 200, 195, 132, 52 and 0 of 200.
- `nullw2.py`: 1,000 null runs. False-decisive rate 1.1% for anti0 and 1.2% for corr0 (nominal 0.83%; skew 1.66 and -1.07). Rule "interval excludes 0" at n = 600: rate 0.01 at bias 0, 0.09 at 0.03, 0.29 at 0.05, 0.79 at 0.08. indep λ0 sd 0.568.
- `ident.py`: mean D over all 15 pairings on 3,000 random W with 0 to 3 columns shrunk. Max |mean| by represented count: 3 → 1.2e-16, 4 → 8.9e-17, 5 → 5.9e-17, 6 → 9.6e-17.
- `geom.py`: other-pair cosine against its 2-D floor (figures in problem 6).

## Files opened
- studies/gate-rerun/q3/spec.md
- studies/gate-rerun/q3/run_q3_rerun.py
- studies/gate-rerun/q3/analysis_q3_rerun.py
- studies/gate-rerun/q3/gate_q3.py
- studies/gate-rerun/q3/gate_log.txt
- studies/gate-rerun/q3/gate_results_v2.json
- studies/gate-rerun/q3/gate_results_v1.json (keys only)
- studies/gate-rerun/q3/tests/test_q3_rerun.py
- studies/zero-cost-loop/q3-superposition-correlation/spec.md
- studies/zero-cost-loop/q3-superposition-correlation/harness.py
- studies/zero-cost-loop/q3-superposition-correlation/analysis.py
- studies/zero-cost-loop/q3-superposition-correlation/results/q3.jsonl (pilot)
- previous-review/round1.md
- previous-review/design-review.md
- rules.md
- airesearch/discrimination.py
- airesearch/sanity.py
- airesearch/__init__.py

## Verdict
**Run after fixes.** I found nothing critical. Round 1's critical problem is truly fixed. Still, before the run: H3a_check needs an "interval contains 0" rule (or honest wording) to work as a code check; the spec needs a decision sentence and a precedence rule over its v1 text; the merging reading of H2 needs a preregistered rule; and the spec must say that this replication, whose outcomes are fixed in advance, is no evidence about what the gate changes.
