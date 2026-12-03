# Zero-cost research loop (2026-12-02)

Task from the author: loop over the ranked pool from `studies/open-questions-ai-fit/`, run up to 5 studies with the framework, use no money, and evaluate how strong the AI is at this kind of work. Selection rule and stop rule: `loop-plan.md` (frozen in commit 771e80d before any study ran).

**Status: machine-produced, not human-reviewed. Nothing here is a finding until the author has reviewed it.**

## Outcome
3 studies were run (limit was 5). The loop stopped because no further zero-cost candidate was left in the pool (S4-19 dropped as already answered). All three are toy-scale CPU experiments (numpy only, no API, no GPU, 0 EUR).

| Study | Question | Result (preregistered tests) |
|---|---|---|
| `q1-rare-output/` | Can cheap estimators find the probability of a rare output of a small net? | H1, H2, H3 not supported. A constant baseline beat the Gaussian-logit estimator. Gradient importance sampling was no better than naive sampling in family D and near perfect in family L. The family L premise (Gaussian logits) turned out false, found after the run. |
| `q2-attribution-ground-truth/` | Which attribution methods recover the true inputs of small boolean nets? | H1, H2, H3 not supported. Four of five methods reach AUROC 1.0 on AND, XOR3, MIX: the benchmark cannot tell them apart (ceiling effect). Only signed gradient x input is worse (0.73 on MAJ). |
| `q3-superposition-correlation/` | Does feature correlation plus weight decay change toy superposition? | H1, H2, H3b supported; H3a not met under the frozen rule. Weight decay effect +0.31 [0.25, 0.37]. Does not separate "constructive interference" from "shared direction". |

Each folder has `spec.md` (frozen before running), `deviations.md` (every departure, including mistakes), `results.md`, raw `results/`.

## Retroactive design review (2026-12-03)
A blind design review (`design-review-test/`) of the three frozen specs, with 2 fresh reviewer instances per study, caught all known design flaws and found new defects that invalidate parts of Q1 and Q2 (grad_is was naive sampling in family D; gxi_signed is zero by symmetry on MAJ and XOR3). Errata are at the top of each `results.md`. Machine-produced, not human-reviewed.

**Amendment 2 (2026-12-03):** Q1 and Q2 recomputed with these bugs fixed, Q3 re-analysed at the stated interval level (`*/amendment-2/results.md`, review log `amendment-2-review/`). Q1 reverses: gradient IS now clearly beats naive sampling in family D. Q2's verdicts follow from a symmetry proof plus the ceiling. Q3 unchanged. The table above describes the first runs.

## How strong was the AI? (four evidence sources)
1. **Literature label** (from the meta-study): task type T6, small-scale ML experiments, level "near expert".
2. **Forecasts scored afterwards** (`score_forecasts.py`, `forecast_scores.json`): my 80% interval forecasts covered the result in 12 of 24 cases (nominal 80%). Verdict-probability Brier score about 0.30, worse than the 0.25 of always saying 50%. Overconfident.
3. **Planted-defect tests**: tests caught every defect I thought of in advance (importance sampling without weights, sign flip, mislabelled pairing).
4. **Own error log**: a real unplanted bug (histogram range clipped the tail of the ground truth) was found only because one raw number looked wrong; design flaws (family L premise, a handicapped CE-IS arm, a ceiling-limited Q2 benchmark) were noticed only after results. The Q1 buggy run is kept in `scratch-invalid/` and was used for nothing.

Reading: engineering and execution were reliable; judging whether the experiment design could actually discriminate was not, and my calibration was poor.

## Limits
Toy settings, one AI author and rater, small samples, modest importance, and G5 "partly answered" for all three. The AI-strength evidence is weak (n = 3 studies, single author).

## Money
`needs-money.md` lists the 10 API-based items (about 40-110 USD in total) plus GPU items. None was run.
