> **Note (2026-12-11):** this is an independent cross-check, written in a parallel thread at the same time as the canonical recomputation in `amendment-2/`. Cite `amendment-2/results.md`, not this file. The cross-check reproduces the canonical numbers exactly: `../independent-recompute-check.md`.

# Q2 Amendment 1 (2026-12-03): recomputation after the blind design review (written before any recomputed number exists)

Requested by the author ("recompute q1 and q2"). Status: machine-produced, not human-reviewed. Original results stay in `results.md` and `results/analysis.json`; the recomputation is reported next to them.

## What the retro design review found (`../design-review-test/results.md`)
- N3: MAJ and XOR3 are odd functions (f(-x) = -f(x)). For an odd function, grad x input is odd, so its mean over the symmetric input set is 0 for every bit: `gxi_signed` = |mean grad x input| carries no information there. The trained networks are only approximately odd (they have biases), so the scores are tiny residues (at most 5e-4 against up to 8 for `gxi_abs`, main model seed 0) and their AUROC ranks those residues.
- N4: `analysis.py` uses 2.5% tails (95% intervals); the spec says 97.5%.
- N5: the H3 bootstrap uses 1,000 resamples (`range(BOOT // 10)`); the spec says 10,000.
- P2 (known): ceiling; 4 of 5 methods at AUROC 1.0. Not fixable by recomputation.

## Changes (fixed now)
1. **Intervals and resamples (N4, N5):** `analysis_v2.py` = frozen `analysis.py` with quantiles 0.0125 / 0.9875 and 10,000 resamples for H3. Same seed. This is the primary recomputation; verdict rules unchanged.
2. **Raw scores (for N3):** `rerun_scores.py` retrains the 160 models with the frozen code and seeds and stores the raw attribution scores per bit (`results/q2_scores.jsonl`). It checks that every AUROC equals the stored one; if any differs, the run stops and nothing from it is used.
3. **Sensitivity for N3 (decided now, after N3 was known, so labelled post hoc):** a `gxi_signed` score below 1e-3 times the model's largest `gxi_abs` score is set to exactly 0 (numerically indistinguishable from the symmetric zero), then AUROC is recomputed (ties count 1/2) and H1 and H2 are re-evaluated by their frozen rules. Reported as a sensitivity analysis, not as the primary result.
4. **Reading of H1 and H2 under N3 (stated now):** on odd functions, `gxi_signed` is uninformative by construction, so H1's first condition (gxi_signed fails on XOR3) and H2's failure on MAJ are consequences of symmetry, not of averaging cancelling interactions in a trained network. The recomputed verdicts will be reported with that label.

## Forecasts (before running; 80% intervals)
- `gxi_signed` mean AUROC under the sensitivity rule: XOR3 [0.45, 0.6], MAJ [0.45, 0.6], MIX [0.95, 1.0], AND [0.99, 1.0].
- Primary recomputation: verdicts unchanged (H1, H2, H3 all "not supported"): 0.85.

## Design review of this amendment
Required before the rerun: `../q1-rare-output/design-review-amendment-2.md` covers both amendments (one reviewer, one packet with both).

## Revision after the amendment's design review (2026-12-03, before any recomputed number; review in `../q1-rare-output/design-review-amendment/round1-review.md`)
1. (critical, known) The ceiling means the recomputation cannot answer the question. **Accepted:** the recomputed verdicts are reported with the reading "not applicable" for H1, H2 and H3; a real answer needs a redesign (interaction functions that are not odd, settings that keep methods off the ceiling).
2. (major) The threshold sensitivity flips H1 to "supported" by construction. (major) Its premise is false: the residues are training noise (reordering the training rows moved one MAJ AUROC from 0.905 to 0.381), not exact zeros. (major) H3 is still evaluated in sensitivity mode. **Fixed:** the sensitivity analysis (change 3) and `rerun_scores.py` (change 2) are withdrawn; nothing is retrained. The only recomputation is change 1 (97.5% intervals, 10,000 H3 resamples) on the stored AUROCs, with "not applicable" labels.
3. (minor) Reproduction check could stop the run; top_k not recomputed; no odd-function test. **Moot** (withdrawn) or **accepted** (no new test; the symmetry argument is stated).
The forecasts above are not scored (the sensitivity they refer to is withdrawn).
