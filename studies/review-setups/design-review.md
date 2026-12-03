# Design review log (process: `docs/design-review.md`)

## Round 1 (2026-12-03, spec v1, commit ddbd4bb)
- Reviewer: fresh subagent, model Opus, prompt `agents/design-reviewer.md` unchanged. Packet: a copy of `studies/review-setups/` at v1 (spec, analysis, test, materials incl. key and verification, harness) plus the reviewer prompt, the retro-test plan and the Q1-Q3 packets as context; nothing else. It opened only packet files and its scratch folder (its "Files opened" list). It ran pilots of every base and a power simulation.
- Full review: `design-review/round1/review.md`; its scripts: `design-review/round1/checks/`.
- Verdict: **redesign**. Counts: 2 critical, 9 major, 6 minor (17). By category (main one): ceiling/discrimination 1, construct validity 4, fair comparison/confound 3, power/thresholds 3, rules/code 5, premise 1.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | ceiling | Planted flaws map one-to-one onto checklist items and pilots reveal them; every arm will catch all 6 | **Partly fixed, rest accepted as limit.** Added 4 code defects that no checklist item names (N1-N4), 10 planted flaws in all; texts neutralised (see 11). Not done: calibration on throwaway reviewers (would tune materials on the arms). F-type and N-type recall reported separately; ceiling on F-types expected and stated. |
| 2 | major | construct | Reviewer prompt was written with the Q1-Q3 flaws known | **Accepted as limit** (added to spec). The study measures the deployed prompt; real-flaw recall is labelled as inflated. |
| 3 | major | fair comparison | Reusing r1/r2 for FRESH on Q1-Q3 breaks scorer blinding | **Fixed.** FRESH re-run on Q1-Q3; primary scorer is a fresh subagent that never saw r1/r2; reviews reduced to Problems + Verdict before scoring. |
| 4 | critical | construct | SELF notes point at the flawed elements; SELF is not a self-review | **Fixed in part, rest accepted.** Notes rewritten: neutral, identical for clean and flawed. D2 downgraded to exploratory; SELF labelled a proxy. |
| 5 | major | power | Low power; false-positive rate 0.1-0.16 for D2 | **Accepted as limit**, operating characteristics now pre-registered in the spec; exact McNemar reported; instances raised from 11 to 15. |
| 6 | major | confound | D1's middle branch recommends an unmeasured Sonnet pair | **Fixed.** D1 recommends only measured setups; single-review recall reported per model. No second Sonnet arm (cost in time). |
| 7 | major | code | D1 trade-off case falls into the wrong branch | **Fixed** (explicit trade-off branch) and tested (`test_d1_tradeoff_branch`). |
| 8 | major | construct | "Redesign" is the wrong target for one-line flaws | **Fixed.** Discrimination uses "not run as is"; expected verdicts in `key.md`. |
| 9 | major | rules | Adjudicator is the materials' author, results known, single rater | **Fixed.** Primary adjudicator is a fresh subagent without `verification.json`, checks on fresh seeds; I am second adjudicator. |
| 10 | major | rules | All packets sit in one folder; a reviewer could diff versions | **Fixed.** One packet per review in its own folder, created right before and deleted after the review. |
| 11 | major | confound | Clean texts pre-answer the checklist; flawed texts justify the flaw | **Fixed.** Versions differ only in the flawed parameters/lines. |
| 12 | minor | rules | Only criticals count as false alarms | **Fixed.** Criticals and majors adjudicated. |
| 13 | minor | power | D3/D4 coarse, D4 has no action for the other outcome | **Fixed.** D3 uses discrimination; D4 states both outcomes. |
| 14 | minor | premise | B1 clean pilot (2,000 reps) fails its own sanity check | **Fixed.** Pilot raised to 10,000 datasets. |
| 15 | minor | rules | Exclusion analysis compares counts over different denominators | **Fixed.** Pairs compared as proportions on shared instances. |
| 16 | minor | power | Kappa unstable at the ceiling | **Fixed.** Gwet's AC1 and confusion table added. |
| 17 | minor | construct | Other genuine problems in Q1-Q3 reviews are not scored | **Accepted as limit.** |

Since critical and major problems were fixed, a round 2 with a new fresh reviewer follows (`docs/design-review.md` step 6).
