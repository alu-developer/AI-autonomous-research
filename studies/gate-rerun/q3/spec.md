# Q3 rerun spec: same question, with the pre-run go/no-go gate applied (frozen before the main run)

Written 2026-12-14 at the author's request: rerun the free studies that ended inconclusive, through the full current framework (`docs/rules.md` steps 2-11, including the go/no-go gate of step 3, PR 12), to see what the gate changes. Cost: 0 EUR (CPU only). Status of every result: machine-produced, not reviewed by a human expert.

## Question and decision sentence (unchanged from `../../zero-cost-loop/q3-superposition-correlation/spec.md`)
In a toy model with 6 features and 2 hidden dimensions (x_hat = ReLU(W^T W x + b)), are features that tend to be active together placed at a more similar direction than other features, and does weight decay change that? The control H3a asks whether the statistic D shows an artifact from the index structure when features are independent. Decision: if H3a is null, H1/H2/H3b can be read as effects of the correlation structure; if it shows an artifact, they cannot be read that way without a correction.

## What the original run left undecided
H3a ("D in `indep` at lambda 0 has its 97.5% interval inside [-0.15, 0.15]") came out "control not null" with 30 seeds: interval [-0.318, 0.140] (amendment 2). That label conflated "artifact" with "interval too wide". The retroactive design review and the discrimination check (LOG 2026-12-10) had already shown the bound was unreachable with 30 seeds (per-seed sd 0.57). H1, H2 and H3b were decisive.

## What changes (only what the gate demands; everything else as in the original spec)
1. **H3a gets three outcomes**, so the gate can tell "decided" from "undecided": `null` if the 97.5% interval lies inside [-0.15, 0.15]; `artifact` if it lies entirely outside (lower bound > 0.15 or upper bound < -0.15); otherwise `inconclusive`. The band is the original one.
2. **More data where the gate fails.** Gate (`gate_q3.py`, output `gate_results.json`, `gate_log.txt`): pilot = the original 30-seed main run (the rerun uses only new seeds). Expected world = pilot D records resampled with each cell's mean moved to its safeguard value (`discrimination.safeguard`, 60% interval, on the side that makes the verdict harder; for H3a that is away from 0, toward the nearer band edge: pilot mean -0.089, safeguard -0.178). 200 simulated runs per size, 1,000 bootstrap resamples each.

   | seeds in indep, lambda 0 | H3a decisive, expected world | H3a in point world (pilot as is) |
   |---|---|---|
   | 30 (original) | 6% | 1% |
   | 300 | 9% | 31% (null) |
   | 1,000 | 22% | 91% (null) |
   | 2,000 | 54% | 100% (null) |
   | 4,000 | 82% (artifact) | 100% (null) |
   | 6,000 | 96% (artifact) | 100% (null) |

   (Final run of `gate_q3.py`, `gate_results.json`; an earlier exploratory run of the same script gave the same picture within Monte Carlo noise.) H1, H2 and H3b are decisive in 100% of expected-world runs already at 30 seeds. Chosen size: **6,000 seeds for indep lambda 0** (4,000 is at the threshold within Monte Carlo noise); **100 seeds for each other cell** (gate passes at 30; 100 costs about a minute). New seeds 10000 onward (original 0-29, pilot check 900).
3. Intervals at the stated level: 1.25% / 98.75% quantiles (the original code used 95%, erratum N4). 10,000 resamples, bootstrap seed 20261214, vectorised (`analysis_q3_rerun.py`).
4. The run stores D, represented-feature count and loss per model, not W (6,500 models).

## Hypotheses and verdict rules (primary: H1, H2, H3a, H3b, as in the original; no correction, as in the original)
- H1: corr, lambda 0: D lower bound > 0 supported; upper bound < 0 opposite direction; else inconclusive.
- H2: corr, D(lambda 0.01) - D(lambda 0): same three-way rule.
- H3a: three-way rule above.
- H3b: anti, lambda 0: upper bound < 0 negative; lower bound > 0 positive; else inconclusive.
- Exploratory, no verdict: represented features, loss, other cells.

## Forecasts (before running)
- H1 supported 0.98, H2 supported 0.95, H3b negative 0.98.
- H3a: null 0.55, artifact 0.30, inconclusive 0.15. D(indep, lambda 0) 80% interval for the mean: [-0.16, 0.05].
- Note on the gate: the expected world (safeguard) predicts "artifact", the pilot point world predicts "null"; both are decisive at 6,000 seeds, so the gate passes whichever is true, unless the true mean sits within about 0.02 of the band edge.

## Known limits (stated before the run; not changed here because the gate does not demand it)
- Findings of the retroactive design review that remain: the loss is summed over features (not a mean), and in `corr` the pairs are always co-active, so H1/H2 largely measure merging of features that are effectively one feature, not "constructive interference" (`../../zero-cost-loop/q3-superposition-correlation/results.md`, erratum). The same toy setting, far from Prieto et al.'s text data.
- The band ±0.15 is the original, arbitrary choice. A null H3a says only that any index artifact is smaller than 0.15 in D, at 6 features and 2 dimensions.
- D is a mean over represented features only; the set varies by seed.
- Hindsight: I know the original results. The gate used them as a pilot, as the rule asks; the main run uses new seeds.

## v2: changes after blind design review round 1 (before any main-run data; log `design-review.md`)
The round-1 reviewer found one critical problem, which I checked and which holds: **E[D] = 0 exactly in `indep`**. The harness treats the six feature columns exchangeably in `indep` (iid activations and magnitudes, iid initialisation, element-wise Adam, permutation-equivariant norm threshold and cosines), and D averaged over all 15 ways to pair 6 features is identically 0 (checked: max |mean| 5.9e-17 on the 180 pilot models, 1.0e-16 on 2,000 random W; now a test, `test_symmetry_identity_on_real_models`). So no index artifact can exist in `indep`; "artifact" could only come from a bug or bootstrap noise, and the expected world of the v1 gate (mean -0.178) cannot exist. The v1 gate sized the study at 6,000 seeds for that impossible world.
Changes:
1. **H3a is no longer a verdict.** It becomes a symmetry/code check reported as an estimate with its interval (`H3a_check`, same three-way label, not a finding). The decision sentence is reworded: a null H3a_check shows only that the code has no index bug; it does **not** show that H1/H2/H3b are effects of correlation as opposed to merging of always-co-active pairs (round-1 problem 3; that limit stands).
2. **Size:** `indep`, lambda 0: 600 seeds (gate v2 `gate_results_v2.json`: in the exchangeability world, mean recentred to 0, the check is decisive "null" in 100% of 200 runs at 600 seeds, 9.5% at 100). Other cells 100 seeds, as before. The v1 gate output is kept as `gate_results_v1.json`.
3. **Primary hypotheses H1, H2, H3b** (all three decisive in 100% of expected-world runs at 30 seeds; the rerun adds little information on them, as the reviewer said, and they are not counted as outcomes the gate influenced). **Multiplicity:** Bonferroni over 3 tests, two-sided 99.17% intervals (tails 0.417%).
4. **Secondary, preregistered now:** mean co-pair cosine, mean other-pair cosine and the share of models with all co-pair cosines >= 0.999, per cell (the reviewer's pilot: corr lambda 0 0.58 / -0.37; lambda 0.01 0.92 / -0.34, 67% at >= 0.999), so H2 can be read as "weight decay pushes co-active pairs to merge" if that is what the components show. W is stored.
5. Code: run script refuses to overwrite an earlier attempt; errors and D = None counts are reported per cell; analysis drops error records explicitly. No maximum error count was set before; any error will be reported.
Forecasts v2: H1 supported 0.99, H2 supported 0.97, H3b negative 0.99, H3a_check null 0.97. Co-pair cosine corr lambda 0.01 80% interval [0.85, 0.97].
Not changed (accepted limits): D's discrete configurations (reported as is); the toy setting; the merging confound (no partial co-activation condition added: that would be a new question).

## v2.1: after blind design review round 2 (no critical problem; no round 3; log `design-review.md`)
- **v2 and v2.1 override v1** wherever they differ (6,000 seeds, 97.5% intervals, no correction, W not stored, H3a as a verdict are all superseded).
- **Decision sentence (replaces the original):** no decision about the toy model depends on this rerun; H1, H2 and H3b were decisive at 30 seeds, and H3a is settled by the symmetry argument. The rerun's purpose is to record how the full framework, including the gate, handled this study. **This replication is no evidence that the gate improves outcomes**: the gate's only effect on Q3 was the wrong 6,000-seed size in v1, which the design review, not the gate, caught.
- **H3a check, primary form:** pass if the 99.17% interval contains 0 (the true value is exactly 0); the ±0.15 label is kept alongside. Neither is a finding; a fail means a code bug to investigate.
- **H2 reading rule (preregistered now):** per-model co-pair and other-pair cosines in `corr`, difference lambda 0.01 minus 0, 99.17% intervals; "H2 is mainly merging" if the co-pair change has lower bound > 0 and the other-pair change's interval lies within [-0.1, 0.1]; otherwise "not mainly merging" (`analysis_q3_rerun.merging_rule`).
- **Sensitivity:** H1 and H2 on models with all 6 features represented (`sensitivity_6feature`).
- Crash rule: if the run stops early, the partial file is renamed `q3_rerun_attempt1_partial.jsonl`, kept and reported, and the run is started once more from scratch. Any error record is reported; there is no cap.
- Not changed: other-pair cosine is constrained by 2-D geometry (limit); `dsc.check` false-verdict rates are given by the round-2 reviewer's own simulation (1.1-1.2% against nominal 0.83%) rather than rerun by me.
