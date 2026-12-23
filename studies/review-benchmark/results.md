# Does a paper-review prompt built from the framework's checklists find planted errors? (Skepthical benchmark, ML)

**Status: machine-checked, not reviewed by a human expert.** Checks run: two blind design reviews, frozen spec and code, 27 tests, discrimination simulation, frozen analysis script, one blind results audit, one post hoc clean-copy check. Not checked: any verdict by a person; scoring by another model family; the official benchmark scoring (needs paid APIs); files the reviewers opened are self-reported.

**Scope: this tests one paper-review prompt adapted from the framework's review and audit checklists (rules.md steps 6 and 9) on finished papers. It does not test the framework as a whole: not choosing questions, designing, running or reporting studies, and not the two role prompts as they are really used.**

## Result
Over 180 planted errors the framework prompt found 153 and the benchmark's plain prompt 156: a difference of -1.7 points (95% interval -6.0 to +2.7), and without citation errors (135) 123 against 120, +2.2 points (-1.2 to +5.7). A difference of 10 points or more is unlikely **for these errors**, which both prompts mostly found (87% and 85%), so there was little room to differ.

One error type met the frozen rule for the failure-mode list: **citations**. It does not survive the post hoc check below, so treat it as a weak lead, not an established weakness.

| Error type (45 each) | Plain found | Framework found | Difference, points (95% interval) | After clean-copy check (post hoc) |
|---|---|---|---|---|
| Citations | 36 | 30 | -13.3 (-25.0 to -1.7) | -8.9 (-21.9 to +4.1) |
| Mathematics | 44 | 44 | 0 (zero width: at the ceiling) | 0 |
| Numerics | 43 | 44 | +2.2 (-2.5 to +7.0) | +2.2 (-2.5 to +7.0) |
| General | 33 | 35 | +4.4 (-5.1 to +14.0), not settled | +4.4 (-5.1 to +14.0) |
| All (180) | 156 | 153 | -1.7 (-6.0 to +2.7) | -0.6 (-5.3 to +4.2) |

No type was found by both prompts less than half the time.

## Why the citation gap is weak
- Some detections credited a concern the reviewer also had about the unaltered paper. Scoring every clean-copy report against all 180 errors removed 2 plain detections and no framework ones (`amendment-1.md`). The interval then includes zero. This check can also be too strict.
- The spec expected citations to be the weak type in advance, because the framework has no instruction to check citations. It cannot say which missing instruction would fix it, and the prompts differ in many ways.
- The plain prompt's reviewers also looked up sources more often (260 against 91 logged fetches; not preregistered).

## Checks on the scoring
- Two independent scorers agreed on 72 of 72 verdicts (same model, same rules, so this is repeatability only).
- Clean-copy reports matched planted errors in 0 of 60 per prompt (frozen control) and, over all 180 errors, in 2 (plain) and 0 (framework). Both thresholds in the spec for calling the detection rates unreliable are met.
- **Flags on clean papers** (descriptive): plain 295 (252 confirmed, 43 ambiguous), framework 261 (246, 15). None was judged false, so this does not compare the prompts. In an exploratory control the same scorer called 22 of 23 clearly false flags false; subtle false flags were not tested.
- Issues per review: plain 25.7, framework 21.8.

## Forecast against result
| | Forecast | Result |
|---|---|---|
| Overall difference | -8 (-20 to +4) | -1.7 |
| Citations / mathematics / numerics / general | -25 / 0 / -5 / 0 | -13 / 0 / +2 / +4 |
| Plain detection rate | 75% | 87% |

## What follows for the framework
- Nothing in the rules or role prompts is changed. By the spec, a citation check is a *candidate* for `agents/design-reviewer.md` and `agents/results-auditor.md`, to be added only after a test on a study packet with planted citation errors.
- This study gives no sign of a large failure in finding planted mathematics, numeric or general errors. It could not have shown a small one, and says nothing about errors harder than these.

## Limits
- One review per paper copy and prompt, 15 ML papers from July 2026, LaTeX text without figures. The model may have seen the unaltered papers.
- Reviewers (claude-opus-5-6), scorers and auditor (claude-sonnet-5-6) are all Claude. Errors shared by scorers shrink a real gap.
- The plain prompt names exactly the four planted error types, which favours it.
- One scorer per altered copy, not the benchmark's three-model panel, so the rates are not comparable with published ones.

## Where things are
Spec `spec.md`, amendment `amendment-1.md`, design review `design-review.md`, audit `results-audit.md`, log `run-log.md`, numbers `results/`. Full reviews and scorer notes discuss named papers and are not in this public repository.
