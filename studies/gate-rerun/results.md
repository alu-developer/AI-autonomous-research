# Rerun of the free, inconclusive studies with the go/no-go gate (2026-12-14)

Status: machine-checked, not reviewed by a human expert. Checks: per study, see each folder (Q3: gate, tests, 2 design-review rounds, script verdicts, results audit; Q2: gate, tests, 1 design-review round, 2 calibration pilots, no main run; review-setups: gate only). Not checked: n = 3 studies, all chosen because they had ended inconclusive; one author-AI; all reviewers are Claude Opus subagents. Cost: 0 EUR.

## Question
The earlier gate test (`studies/pre-run-gate-retest/`) only simulated the gate on two studies' pilot data, in hindsight. Here the full current framework (rules.md steps 2-11 with the step 3 gate of PR 12) was run on the free studies that had ended inconclusive, changing only what the framework demanded. Did the gate fire, what did it change, and did the results become conclusive?

## Per study
| Study | Gate fired? | What it demanded | What actually happened | Conclusive now? |
|---|---|---|---|---|
| **Q3** superposition (H3a was "not met") | Yes, on H3a | 6,000 seeds instead of 30 | Design review: E[D] = 0 by symmetry, so H3a could never be "artifact"; the gate had sized the study for an impossible world. H3a became a code check; main run 1,100 models; audit: results stand | Yes, but not thanks to the gate: H1, H2, H3b were already decisive; H3a was settled by a proof the reviewer found |
| **Q2** attribution (ceiling) | Yes, all three (ceiling) | Harder material, then 160 models per type | Calibrated harder material broke the ground truth (nets no longer compute the target; review, verified). Repaired calibration: no setting is both valid and off the ceiling. Not run | The decision question is answered more firmly (benchmark cannot rank methods, now shown for 5 training sizes), as pilot evidence; the hypotheses stay unanswered |
| **Review setups** (ceiling) | Yes, D1 and D5 (0% decisive on its own data) | Harder, calibrated flaws | Gate passes once flaws are calibrated, but D1 would then recommend adding Sonnet in 32% of worlds where it adds nothing. Not run (needs about 250-300 subagent reviews; author's call) | No |

## What this says about the gate (reliability labels from this evidence)
1. **It fires on the right studies: strong here.** All three inconclusive studies failed it before any new data, for the right underlying reason (ceiling, or an unreachable bound).
2. **Its remedies were wrong or harmful in 2 of 3 cases: moderate evidence (n = 3).** Q3: the safeguard rule moved a null-band hypothesis's expected world toward the band edge and asked for 200 times the data, for a world excluded by symmetry. Q2: "harder material" silently changed what the benchmark measures. In both cases the blind design review, not the gate, caught the problem, before any main data.
3. **"Decisive" is not "right": strong (exact simulation of frozen rules).** Review-setups D1 passes the gate after calibration while giving a false recommendation 32% of the time. The gate needs the false-verdict check next to it.
4. **No result became conclusive because of the gate.** Q3's decisive results were decisive before; Q2 and review-setups stopped. What the framework did deliver: it prevented two runs that would have produced misleading verdicts (Q2 v1: decisive but construct-invalid; review-setups: coin-flip D1), at 0 EUR.

## Proposed framework changes (not applied; for the author)
- P1. Gate on band/equivalence hypotheses: the expected world is the pilot mean (or a value fixed by theory), and the decisive rate is reported across true values up to the band edge; the "harder side" safeguard does not apply. Before sizing a control, check whether its value is fixed by symmetry.
- P2. Any remedy "harder material" comes with a validity check that the material still measures the construct (Q2: the net must compute the target), committed with the calibration rule.
- P3. `discrimination.gate` also reports the false-verdict rate from `check` in a no-difference world and fails above 10%.
- P4. The gate should not count a hypothesis as decisive when its outcome is fixed in advance (decisive in 100% of every world, including the null), and should say so instead.
