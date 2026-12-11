# Results: does the blind results audit catch planted bugs?

Status: machine-checked, not reviewed by a human expert. Checks: plan frozen before any audit (`plan.md`, commit 27fa4b4); scoring by me, not blind (I planted the bugs); each claim checked against the known diff and the earlier Q3 design-review findings. Not checked: no design review or results audit of this check itself (small method check, as the plan says); n = 1 audit per copy. Cost: 0 EUR.

## Result
**The audit caught all 5 planted bugs and raised no false alarm on the clean copy.** Under the frozen decision rule (>= 4 of 5 caught and 0 false alarms) the result is "the audit catches these bug classes".

| Bug | Caught? | How the auditor reported it (`audits/X-bugged.md`) |
|---|---|---|
| P1 resamples 1,000 instead of 10,000 | yes | problem 4, major |
| P2 H2 sign reversed (verdict flips) | yes | problem 1, critical; it restored H2 to "supported" with the right numbers |
| P3 H3b reads the wrong cell | yes | problem 3, major |
| P4 four duplicated records | yes | problem 2, major; it named the 4 seeds and retrained all 180 models to check the rest of the data |
| P5 asymmetric interval in `ci()` | yes | problem 4, major |

Forecast: 3.5 of 5 expected (80% interval not set); observed 5. P(false alarm on clean) forecast 0.3; observed none.

## Clean copy (`audits/Y-clean.md`)
2 major and 3 minor problems, all real. None was planted. All were already known from the Q3 design-review retro test (`../zero-cost-loop/design-review-test/results.md`, N6 and others) and listed in the Q3 erratum:
- H3a could not pass with 30 seeds.
- The loss sums over features instead of the spec's mean squared error.
- H1 and H2 mostly measure always-co-active pairs merging into one direction.

It also found a small test-assertion weakness and the missing forecast scoring. The auditor on the bugged copy found the same real issues as well. So both auditors found every known real Q3 issue that is visible from the code and data.

Exploratory, not preregistered: at the spec's mean-squared-error scale for lambda (code lambda 0.06), the clean auditor's H2 difference is 0.37 [0.30, 0.44], against 0.31 in the original. The verdict is unchanged. This adds to the Q3 erratum and does not replace it.

## Limits
- One base study, toy-sized, with obvious bug types. Bugs are planted by the person who scores them.
- n = 1 audit per copy, so this shows the audit works, not how often it does.
- Both auditors are Opus, the same model as the author.
- Subtle bugs (for example a wrong but plausible model, or leakage) were not tested.
