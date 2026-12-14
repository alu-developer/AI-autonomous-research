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
