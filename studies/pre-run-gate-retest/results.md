# Results: would the pre-run go/no-go gate have changed two finished studies?

Status: machine-checked, not reviewed by a human expert. Checks: spec frozen before any gate number (`spec.md`, commit 7a1c20d); gate code covered by tests (`tests/test_framework.py`, full suite passes); numbers by script (`retest_sandbagging.py`, `retest_review_setups.py`, outputs in `results/`). Skipped: blind design review and blind results audit (a 0-cost retrospective of one framework step, computed in about one minute; the inputs are frozen files of two finished studies). Not checked: n = 2 studies, outcomes known to me in advance (hindsight), sandbagging pilot has only 15 questions. Cost: 0 EUR.

## Short answer
Yes, it would have changed both studies, and mostly in the right places. Of the 6 primary decisions in the two studies, 4 ended undecided; the gate flagged all 4 before the freeze, using only pilot information. Of the 2 that ended decisive, it passed 1 and wrongly blocked 1 (zero_accuracy_explicit H1, which ended "supported"), because the safeguard rule shrank the pilot effect further than reality did. It would not have saved money: in each study at least one primary decision passes, so both would still have run, with changed hypotheses.

## Gate result vs what actually happened
| Study | Primary decision | Decisive share in expected world (safeguard) | Gate | Pilot point world | Actual outcome | Gate right? |
|---|---|---|---|---|---|---|
| Sandbagging | off_by_one H1 | 92% (not supported) | pass | 45% | not supported | yes |
| Sandbagging | off_by_one H2 | 32% | **fail** | 0% | inconclusive | yes |
| Sandbagging | zero_accuracy_explicit H1 | 3% | **fail** | 52% | supported, recall 0.895 [0.68, 0.98] | **no (false block)** |
| Sandbagging | zero_accuracy_explicit H2 | 5% | **fail** | 7% | inconclusive (after amendment 1; the frozen run printed a seed-dependent not_cue_dependent) | yes |
| Review setups | D1 (Opus + Sonnet vs two Opus) | 57% | **fail** | n/a | uninformative (ceiling) | yes |
| Review setups | D5 (one vs two fresh reviewers) | 70% | **fail** | n/a | uninformative (ceiling) | yes |

Sandbagging: 60 simulated main runs per world, 400 questions resampled from the 15 pilot questions with the effect planted at the safeguard size, frozen `analysis.primary_by_prompt`. Safeguard AUROC (k = 1) vs pilot point: off_by_one cue 0.53 / 0.58, neutral 0.55 / 0.60; zero_accuracy_explicit cue 0.71 / 0.77, neutral 0.67 / 0.72. The main run later found 0.53 / 0.55 for off_by_one (safeguard about right) and 0.73 / 0.735 for zero_accuracy_explicit (above both the safeguard and the pilot point). Review setups: the round-2 design reviewer's recall model, 20,000 runs. In the author's own forecast world (recall x 0.6) both decisions pass (100%), so the gate only works if the expected world comes from pilot evidence, not from forecasts; the rule says so.

## What the gate would have done differently
- **Sandbagging H2 (both prompts):** before the freeze, either more data or H2 relabelled "estimate only". The spec already said H2 was "in practice an estimate", but kept a verdict rule; the frozen run then printed a verdict (not_cue_dependent) that depended on the bootstrap seed and had to be withdrawn after the audit. With the gate, that verdict would never have existed. How much more data would have made H2 decidable was not computed here.
- **Sandbagging zero_accuracy_explicit H1:** the gate would have demanded more data or "estimate only" for the one hypothesis that turned out clearly supported. Cost of this false block: at worst a lost verdict label (the number and interval are reported either way), or extra spend on questions that were not needed.
- **Review setups D1, D5:** the gate fails on the reviewer's pilot-based recall, so the study would have had to use harder, calibrated flaws before the run. Since 2026-12-11 the rules already require that calibration for framework tests, so for this kind of study the gate adds a numeric trigger, not a new requirement.
- **Money:** nothing saved; both studies would still have run (one sandbagging hypothesis and, after recalibration, the review comparison pass). The gain is fewer undecided verdicts and no withdrawn verdicts, not lower cost.

## Forecasts vs outcome (spec section "Forecasts")
- H2 p1 and p2 fail (0.9 each): both failed. H1 p2 passes (0.5): failed. H1 p1 fails (0.6): passed. D1, D5 fail in the reviewer world (0.9): both failed; pass in the author-forecast world (0.7): passed. "Changes at least one hypothesis in each study" (0.85): yes.

## Reliability (evidence-based)
- **That the gate fires on undecidable designs: moderate.** 4 of 4 undecided decisions flagged, but n = 2 studies, chosen because they ended undecided, and I knew the outcomes. The planted-effect and resampling method itself is standard design analysis (Gelman and Carlin 2014; Bayes factor design analysis, Stefan et al. 2019, *Behav. Res. Methods* 51:1042, which reports the probability of inconclusive evidence before data collection).
- **That it does not block good designs: weak.** 1 of 2 decisive decisions was wrongly blocked. The safeguard rule (lower bound of the pilot's interval; Perugini, Gallucci and Costantini 2014, *Persp. Psych. Sci.* 9:319) is meant to be conservative because small pilots usually overstate effects; here the pilot understated one effect. The 60% level follows Perugini et al. as I remember it; I could not confirm the level from the primary text today.
- **The 80% threshold is a convention**, not derived: Cohen's usual power target. Nature Human Behaviour's Registered Reports ask for 95% power at "the lowest available or meaningful estimate of the effect size" (stricter; checked in its guidelines today).
- **Where no evidence exists:** I found no published validation of a go/no-go rule like this on AI-run research pipelines. Whether it pays off here will only show over the next studies; `docs/outcome-log.md` entries should record each gate result next to the final verdict.
