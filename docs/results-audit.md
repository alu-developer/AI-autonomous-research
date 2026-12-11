# Blind results audit (after the main run, before release)

Added 2026-12-10. Applies to every study with an experiment or analysis (step 9 in `rules.md`).

## Why
In the zero-cost loop every result-changing error was in the code or the analysis, not in the idea: Q1 gradient importance sampling was exactly naive sampling in family D, Q1's target search stopped at its bracket for 59 of 144 targets, Q2's signed score was zero by symmetry, all three studies used 95% intervals where the spec said 97.5%, Q2 used 1,000 bootstrap resamples instead of 10,000, and a histogram range clipped Q1's ground truth. The author-AI found only the last one, by luck. Blind reviewers who could run the code found the others (`studies/zero-cost-loop/design-review-test/results.md`). Independent re-analysis without the author's reasoning is standard practice for the same reason (blind analysis, MacCoun and Perlmutter 2015).

## The step
1. **Build the audit packet**: frozen spec (and amendments), frozen code, raw results files, and the design-review log. Not included: the results write-up, the author's chat or notes, deviation explanations beyond what the spec records.
2. **Run one fresh auditor** with `agents/results-auditor.md` as its prompt (new session or subagent; a different model family if one is free). It may run any code on the raw data and small new simulations, but it does not re-run the main experiment unless that takes minutes.
3. **Log** in `results-audit.md` next to the spec: date, auditor (model, how blinded), packet files, the audit text or a link, and a table `id | severity | category | one-line summary | response`. Counts by severity, also when zero.
4. **Respond to every problem**: *fixed* (a dated amendment; the original numbers stay, the corrected ones are reported next to them), *accepted as a stated limit*, or *rejected* with a check a third party can repeat. A critical problem may not be rejected without such a check.
5. Only then write the report (step 10).

## What it does not do
- It is AI checking AI; it lowers, not removes, the chance of a wrong result.
- Validated once on planted bugs (2026-12-11, `studies/results-audit-validation/`): 5 of 5 caught (sign error, wrong cell, resample count, asymmetric interval, duplicated records), 0 false alarms on the clean copy, which also found every known real issue of that study. n = 1 audit per copy on a toy study; subtle bugs are untested.
