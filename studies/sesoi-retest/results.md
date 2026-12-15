# Results: does a blind "smallest effect that matters" (SESOI) rule make past verdicts conclusive?

Status: machine-checked, not reviewed by a human expert. Checks: spec and blind packet frozen before any SESOI was set (`spec.md`, `packet.md`, commit 865fb72); two fresh Opus 5.5 subagents set SESOIs from the packet alone (`agents/`, verbatim); all numbers by `analyse.py` (`results/analysis.json`). Skipped: blind design review and results audit (a 0-EUR retro test of one framework step on frozen intervals, about 1 s to compute). Not checked: the packet was written by me, who knew every result (possible leakage); both agents are the same model, so their agreement may reflect shared priors rather than an objective SESOI; the safety simulation reuses each frozen interval's spread under a normal (and t, 3 df) approximation instead of resampling raw records. Cost: 0 EUR.

## Short answer
**The rule fails its pre-set test, so it is not applied.** Agreement and safety pass, but usefulness fails: of the 8 past hypotheses that ended inconclusive, **0** become decisive under the blind SESOIs (95% interval for the share 0 to 0.32), and 1 that was decisive (sandbagging off_by_one H1, "not supported") becomes inconclusive. The reason is simple: the framework already sets pre-set bands for most of these hypotheses, and the blind agents chose the **same** bands (0.05 for alignment-faking H1/H3 and sandbagging H2). The remaining inconclusive results are inconclusive because their intervals are 1 to 4.6 times wider than the band: they need more data or a different design, not a different way of reading the interval.

## Pass criteria (fixed in `spec.md` before the agents ran)
| Criterion | Needed | Result | Pass? |
|---|---|---|---|
| Agreement: SESOIs within a factor of 2 | >= 16 of 19 | 19 of 19 (17 identical; sandbagging H1 0.20 vs 0.25) | yes |
| Usefulness: an inconclusive verdict becomes decisive | >= 1 | 0 of 8 | **no** |
| Safety: "no meaningful effect" when a true effect of 1.5 x SESOI is planted | <= 5% for every hypothesis | worst 0.8% (t, 3 df); 0.01% under the normal model | yes |

## Per hypothesis (SESOI = geometric mean of the two agents; four-outcome reading)
| Hypothesis | Frozen interval | Study's own band | Blind SESOI | Original verdict | SESOI verdict | Half-width / SESOI |
|---|---|---|---|---|---|---|
| AF H1 Gemini | 0.037 [-0.046, 0.120] | 0.05 | 0.05 | inconclusive | inconclusive | 1.66 |
| AF H1 Qwen | -0.047 [-0.189, 0.093] | 0.05 | 0.05 | inconclusive | inconclusive | 2.82 |
| AF H3 Gemini | 0.786 [0.632, 0.922] | 0.05 | 0.05 | supported | effect that matters | 2.90 |
| AF H3 Qwen | 0.482 [0.298, 0.668] | 0.05 | 0.05 | supported | effect that matters | 3.70 |
| SB H1 zero_accuracy_explicit | 0.895 [0.676, 0.983] | bar 0.50 | 0.22 above 0.05 | supported | effect that matters | 0.69 |
| SB H1 off_by_one | 0.157 [0.018, 0.421] | bar 0.50 | 0.22 above 0.05 | not supported | **inconclusive** (lost) | 0.90 |
| SB H2 zero_accuracy_explicit | -0.002 [-0.052, 0.046] | 0.05 | 0.05 | inconclusive | inconclusive (misses "no meaningful effect" by 0.002) | 0.98 |
| SB H2 off_by_one | -0.017 [-0.071, 0.038] | 0.05 | 0.05 | inconclusive | inconclusive | 1.09 |
| Q1 H1a | 1.88 [1.29, 2.65] | none (0) | 0.30 | decisive | effect that matters | 2.27 |
| Q1 H1b | 1.61 [1.21, 1.99] | none | 0.30 | decisive | effect that matters | 1.30 |
| Q1 H1c | -1.24 [-1.70, -0.83] | none | 0.30 | decisive | effect that matters | 1.45 |
| Q1 H2 | -1.41 [-1.79, -0.97] | 0.25 | 0.30 | decisive | effect that matters | 1.37 |
| Q1 H3 | -0.13 [-0.56, 0.27] | none | 0.30 | inconclusive | inconclusive | 1.38 |
| Q3 H1 | 0.924 [0.875, 0.970] | none | 0.10 | supported | effect that matters | 0.47 |
| Q3 H2 | 0.332 [0.281, 0.384] | none | 0.10 | supported | effect that matters | 0.51 |
| Q3 H3b | -0.586 [-0.673, -0.486] | none | 0.10 | negative | effect that matters | 0.94 |
| Q3 H3a (original, 30 seeds) | -0.089 [-0.318, 0.140] | 0.15 | 0.05 | not null (inconclusive) | inconclusive | 4.58 |
| RS D1 | 0 [-3.1, 3.1] flaws | 2 | 1 | ceiling | inconclusive | 3.06 |
| RS D5 | 0 [-3.1, 3.1] flaws | 2 | 2 | ceiling | inconclusive | 1.53 |

Levels: AF and Q1 97.5%, SB 98.75%, Q3 rerun 99.17%, Q3 H3a 97.5%. RS intervals: Newcombe paired interval on 15/15 vs 15/15 (computed here; the study reported none). With each agent's own SESOI instead of the mean, no verdict changes.

## Effect scale: how many past hypotheses end conclusive (author's second question)
| Rule | Decisive of 19 | Share (95% Wilson) | Change vs original rules |
|---|---|---|---|
| Original frozen rules | 11 | 0.58 [0.36, 0.77] | - |
| PR 12 go/no-go gate (retro evidence) | 11 (0 gained; it would also have wrongly blocked SB H1 zero_accuracy_explicit, so 10 at worst) | 0.53-0.58 | 0 to -1 hypotheses; 0 of 5 in-scope inconclusive ones it was applied to became decisive (0 to 0.43) |
| SESOI rule, same data | 10 | 0.53 [0.32, 0.73] | -0.05 [-0.14, +0.04] (Newcombe paired); 0 of 8 inconclusive became decisive (0 to 0.32) |
| SESOI rule plus width-based sample size (projected) | up to 17 if each study had collected the extra data below | - | projection, not a result |

Projected data needed for a half-width below SESOI (the proposal's planning rule), for the 8 inconclusive ones: SB H2 1.0x and 1.2x, Q1 H3 1.9x, AF H1 Gemini 2.8x, AF H1 Qwen 8x, Q3 H3a 21x (since settled by a symmetry proof), RS D1 9x and D5 2.3x (but these sit at a ceiling: more of the same material cannot help). If the true value equals the estimate, being decisive needs more: AF H1 Gemini about 41x, because 0.037 sits close to the 0.05 band edge. The same planning rule would also have asked for 5-14x more data for AF H3 and Q1 H1a, which were already decisive: planning on "half-width below SESOI" alone over-spends when the effect is far from the band.

**Reading:** neither gate changes the conclusive share by a measurable amount on these 19 hypotheses. What would have changed it is precision (more data where 1-3x suffices) and better material (ceiling studies). Neither rule creates information that the data do not contain.

## What else this showed
1. **The framework already uses SESOIs.** 12 of 19 hypotheses had a pre-set band or bar (alignment faking's 0.05 margin, sandbagging's 0.05 band and 0.50 bar, Q1 H2's 0.25, Q3 H3a's 0.15, review setups' 2 flaws). The proposal's gain was estimated against the literature's typical study, not against this framework.
2. **A blind SESOI can be weaker than the study's own decision bar.** For sandbagging H1 the decision sentence names recall 0.50; the agents chose 0.25-0.30 as "useful". With the lower band, "not supported" (recall < 0.50) turns into "inconclusive", although the study's actual decision is answered. A SESOI must come from the decision sentence, not from a generic sense of usefulness.
3. **Ceiling guard needed.** The review-setups result has no spread; a bootstrap interval would be [0, 0] and the rule would wrongly print "no meaningful effect". It printed "inconclusive" only because I used a Newcombe interval. Any band rule must run after a ceiling check, as `discrimination.gate` already does.
4. **Agreement is not evidence of objectivity.** 17 of 19 SESOIs were identical across two same-model agents, consistent with shared priors (factor of 2 = 0.3 log10, 0.05 for proportions and AUROC, 0.1 for cosines). A different-model setter was not used (the author declined paid other-provider reviewers).

## Forecasts vs outcome
Agreement passes 0.45 (passed, 19/19; surprise: near-identical). At least one inconclusive becomes decisive 0.8 (did not happen; surprise). Safety passes 0.95 (passed).

## Decision
By the frozen criteria the rule is **not applied** to `docs/rules.md`; the PR 12 gate with fixes P1-P4 stays. Proposals (not applied): (a) step 2 text: a band or bar must be derived from the decision sentence (it already is in most specs; make it explicit); (b) report the half-width / band ratio next to every inconclusive verdict, so "needs about N x more data" is visible. Neither has been tested.
