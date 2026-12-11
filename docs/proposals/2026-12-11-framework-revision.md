# Framework revision: does it work, what is too much, what is missing (proposals only)

Status: machine-checked, not reviewed by a human expert. Desk review of framework v1 (`docs/rules.md`, merged 2026-12-10) using the evidence from the review-setups study, the design-review retro test, amendment 2 and the branch sweep. Nothing in the framework was changed; each item below is a proposal for the author to accept or reject. Cost: 0 EUR.

## Author's decisions (2026-12-11)
Approved and applied: 1, 2, 3, 4, 6, 7 (run: 5 of 5 planted bugs caught), 8, 10, 11 (name an outlet, no drafted message), the known-limits update. Rejected: 12. Open: 5, 9, and dropping the second scorer/adjudicator for internal method studies.

## Short answer
- **Does it work?** Mostly yes, for catching design and code errors. Blind design review caught every planted and every known real flaw in 60 of 60 reviews, and fewer than 1% of the problems reviewers raised were false. The review step found the bugs that reversed Q1. In its first real use, the results audit found a real bug (the verdict parser) that tests had missed.
- **What it cannot yet show** is where it stops working. Every reviewer setup was at 100% on my test material, so we do not know how subtle a flaw must be to slip through. Everything is also checked by Anthropic models only.
- **Is it doing too much?** In places, yes. The overhead is in process and duplication more than in the checks themselves. The cleanest savings: one fresh reviewer instead of two, stopping review rounds early, and checking for parallel work before starting.
- **Is it missing things?** Five gaps: a gate based on verified problems instead of the reviewer's verdict, validated controls, loud failure on missing inputs, tests for parsing and glue code, and a path for results to reach anyone.
- **Is it aligned with science?** Yes on the core practices: preregistration, blind review, verdicts computed by script, reporting all runs, and claim ceilings. It falls short on independence: there is no outside human reviewer and no other model family, both by the author's choice or for budget reasons. The status line says so honestly.

## Evidence used
| Source | What it showed |
|---|---|
| Review-setups study (`studies/review-setups/results.md`) | 15/15 flaws caught by every setup (SELF proxy, 2 fresh Opus reviewers, Sonnet). 1 of 60 reviews had a false major or critical claim. The verdict line said "change something" on 23 of 24 clean packets. The verified-critical gate blocked all flawed designs and no truly clean one. 5 of 6 of my "clean" controls had real defects. |
| Design-review retro test (`studies/zero-cost-loop/design-review-test/`) | Both reviewers caught all known Q1-Q3 flaws and found new bugs. |
| Amendment 2 plus the independent cross-check | Bugs found in review changed Q1's conclusion. Two threads recomputed Q1 and Q2 in parallel and got identical numbers, so the work was done twice. |
| Results audit of the review-setups study | It found a parser bug that 51 passing tests missed, plus a silent skip of missing inputs in `analysis.py`. |
| Branch sweep (PRs 7, 9) | Stacked PRs were merged into their bases after those bases had already reached main, so finished work was missing from main. |
| Outcome log | No study has gone anywhere outside the project yet. |

## Proposals (priority order)
| # | Change | Why (evidence) | Effort |
|---|---|---|---|
| 1 | **Gate on verified critical problems, not on the reviewer's verdict.** Step 6 currently stops when "no critical problem" remains. Change it so a study is blocked only by a critical claim that holds when checked by script or by a second blind instance. The reviewer's "redesign / run after fixes" line becomes advice. | The verdict line did not separate clean from flawed designs (23 of 24 clean reviews asked for changes). The verified-critical gate did separate them (0/16 truly clean blocked, 24/24 flawed blocked). | Small: an edit to `docs/design-review.md` |
| 2 | **One fresh reviewer per round by default.** Add a second reviewer (Sonnet is fine) only for studies whose results will leave the project. | 1 fresh reviewer already caught 15/15. Sonnet caught 15/15 in about half the time. Caveat: this was a ceiling, so it is weak evidence. | Small |
| 3 | **Step 0: check for parallel work.** Before starting, read `main`, open PRs and project memory for the same study. | Q1 and Q2 were recomputed twice in parallel. | Small |
| 4 | **Fail loudly on missing preregistered inputs.** Analysis code must raise an error, not skip, when a planned input file is absent. Add this to `airesearch/sanity.py`. | `analysis.py` silently skipped the second scorer's file. | Small |
| 5 | **Test the glue code too.** Step 4 tests should include parsers and extractors, with fixtures of awkward real text such as hedged verdicts. | The verdict parser misread 3 of 60 verdicts, and no test covered it. | Small |
| 6 | **Validate controls before use.** Any "clean" or null control design must itself pass step 3 (discrimination) and step 4 (sanity) before it is used to measure false alarms. | 2 of my 6 "clean" designs had verdict-changing defects. That made the false-alarm question unanswerable. | Small, in rules |
| 7 | **Validate the results audit on planted bugs.** Plant 3-5 bugs of known types in a copy of a finished study, run the auditor blind, and count what it catches. | The audit is the last check before release, and its catch rate is unknown. It found 1 real bug in 1 use. | About 1 session, 0 EUR |
| 8 | **Harder test material for review studies.** Before running arms, calibrate planted flaws with throwaway reviewers until recall is around 50-70%. Write this into the method for any future test of a framework step. | The ceiling made D1, D2 and D5 uninformative. | Medium |
| 9 | **Rounds follow verified problems.** A further design-review round is needed only if a critical claim held in the previous round (with #1), still at most 3. | Reviewers ask for changes even on sound designs (3 of 4 on clean B5), so "repeat until the reviewer is satisfied" can loop on advice. This study needed 3 rounds; rounds 1-2 did find real problems, so rounds are not wasted when something holds. | Small |
| 10 | **Merge to main bottom-up.** Retarget stacked PRs to main before merging, or avoid stacking. | Finished work was missing from main after the stacked merges. | Small |
| 11 | **Make step 11 a decision, not a log.** For each finished study, name the one outlet and audience and draft the message, then let the author decide yes or no. | The outcome log reads "nowhere" for every study. The project's goal is real-world benefit. | Small |
| 12 | **Other-family check for results that leave the project** (budget, author's call). One non-Anthropic reviewer or auditor, at about 4-8 USD per study. | All reviewers and judges are Anthropic models, so shared blind spots are untested. The author declined this for the current study (2026-12-10). | Needs money |

## What to drop or keep
- **Keep:** preregistration and freeze, blind design review, verdicts by script, results audit, claim ceilings, the status line, forecasts. The forecasts are cheap and showed that I underestimated reviewers by about 6 of 15 flaws.
- **Drop or simplify:** the second scorer and adjudicator for internal method studies (kappa is undefined at a ceiling, and the three adjudicators agreed); extra review rounds when no critical claim held (proposal 9); a second fresh reviewer by default (proposal 2).
- **Update "Known limits" in `rules.md`** (proposal text, not applied): "The design reviewer's false-alarm rate was measured on 1 truly sound design only (4 reviews; 0 verified critical problems, but 3 of 4 asked for changes). On this material every reviewer setup caught every planted flaw, so the miss rate on subtler flaws is unknown. The results audit found 1 real bug in its first use and is not yet tested on planted bugs."

## Alignment with scientific practice (short)
- **In line with good practice:** registered-report-style freezing before data, blind review, separate analysis by script, reporting every run, the surprise log, and refusing to call exploratory numbers findings.
- **Below standard:** no independent human expert (the author's choice, disclosed); single-family AI checks; pilot-scale samples (the specs say so); and no outside timestamp on preregistrations. Commits in a private repository are a weaker timestamp than OSF. Publishing preregistrations publicly is the author's call.
