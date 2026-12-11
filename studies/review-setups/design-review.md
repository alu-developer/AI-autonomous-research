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

## Round 2 (2026-12-03, spec v2, commit dcddb27)
- Reviewer: new fresh subagent (Opus), same prompt; packet = v2 folder (without the per-review prompt map) plus the reviewer prompt, the retro-test plan and Q1-Q3 packets; it could read the round-1 log. It opened only packet files and its scratch folder. Ran pilots of all single-flaw versions and simulations of D1, D2, D3, D4.
- Full review: `design-review/round2/review.md`; scripts: `design-review/round2/checks/`.
- Verdict: **redesign**. Counts: 1 critical, 8 major, 9 minor (grouped in item 10). By main category: ceiling 1, power/operating characteristics 2, construct 3, confound 1, rules/code 2 (+ minors).

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | ceiling | Recall still likely at the ceiling: pilots reveal 3 of 4 new defects; FRESH-pair 14-15/15 in about half of simulated runs | **Accepted as limit, with a pre-registered ceiling rule** (D1, D2, D5 reported as "uninformative" if every arm is within 1 of its maximum). Calibration on throwaway reviewers not done. Reason: a third set of materials would again be judged by the same kind of reviewer, and the false-alarm part of the study (the open question from the retro test) does not depend on recall. |
| 2 | major | power | D1 one-sided; pre-registered operating characteristics wrong | **Fixed**: spec now quotes the round-2 simulation (null firing 12-33%, "two Opus" branch under 6%) and states the asymmetry; miss correlation reported. |
| 3 | major | construct | False-alarm outcome saturates ("cannot change a verdict" counts as false alarm) | **Fixed**: new categories (holds / real-low-impact / false / unclear); a false alarm is a factually false claim; precision and false claims per review reported. |
| 4 | major | construct | D3's discrimination clause is always true; verified-problem gate unmeasured | **Fixed**: D3 simplified to the clean-packet rate, reported per arm and not used to rank setups; the unmeasured gate is no longer recommended by the rule. |
| 5 | major | construct | Some defects change no verdict in combined packets, yet catching required major severity | **Fixed**: catching now ignores severity (recorded separately); key states which flaws are masked in combined packets. |
| 6 | major | rules | No rule for one vs two fresh reviewers | **Fixed**: D5 added. |
| 7 | major | confound | Severity habits and Opus judges confound Opus vs Sonnet | **Partly fixed** (catch ignores severity), rest **accepted as limit**. |
| 8 | major | confound | SELF also differs by its forecasting step; D2 null rates understated | **Accepted as limit** (stated; D2 exploratory; corrected rates quoted). |
| 9 | major | rules | Blinding steps not in the code | **Fixed**: `cleanup()` deletes each review's folder after copying its outputs; batches of at most 8; run order fixed in `harness/run_order.json`. |
| 10 | minor | rules | Denominators, missing reviews, verdict strings, adjudicator agreement, seed tag, CP independence, SELF cost, model versions, B1a status | **Fixed**: denominators from counts, missing reviews skipped, verdicts normalised, adjudicator agreement computed, adjudicator uses its own scripts with seeds ending in 3, CP independence and SELF cost stated as limits, models recorded as served. B1a kept (verified: C1 rate 0.0012, the conclusion "Student is robust" would be wrong). |

Critical and major problems were fixed again, so round 3 follows. Per `docs/design-review.md` step 6 it is the last round; problems it raises are fixed if cheap, otherwise they become stated limits.

## Round 3 (2026-12-03, spec v3, commit a3d38b2) — last round under `docs/design-review.md` step 6
- Reviewer: new fresh subagent (Opus), same prompt and packet layout as round 2 (v3 folder, rounds 1-2 logs readable). It opened only packet files and its scratch folder; checks reproduced the run order and simulated the ceiling, D4 and D5 rules.
- Full review: `design-review/round3/review.md`; scripts: `design-review/round3/checks/`.
- Verdict: **run after fixes**. Counts: 0 critical, 6 major, 5 minor.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | major | ceiling | Ceiling rule checks single arms, D1/D5 compare pairs | **Fixed**: ceiling rule per decision on the compared quantities; room left reported. |
| 2 | major | power | False claims measured on only 6 clean toy packets; real packets not adjudicated | **Fixed**: all critical/major claims in all 60 reviews adjudicated; primary false-claim outcome over all 15 packets, split by packet kind; D4 on pooled FRESH reviews. |
| 3 | major | confound | Adjudicator told the designs are clean | **Fixed**: neutral rules text; three adjudicators with mixed, unlabelled packets, never both versions of a base. |
| 4 | major | blinding | Parallel batches put twin packets on disk together | **Fixed**: run order constrained so no batch holds two reviews of the same base or Q packet (`run_order.json`). |
| 5 | major | construct | Recall ignores severity and verbosity | **Fixed**: co-primary severity-aware recall over the 12 unmasked flaws; critical/major problems per review reported. |
| 6 | major | construct | Verified-problem gate unmeasured; clean "run after fixes" always penalised | **Fixed**: verified-problem gate computed; a clean "run after fixes" is penalised only if none of its critical/major claims holds. |
| 7 | minor | construct | F vs N labels | **Fixed** (relabelled in `key.md`: N-types fall under item 8 too; flaw type confounded with base). |
| 8 | minor | construct | B1a's status debatable | **Fixed**: recall also reported without B1a. |
| 9 | minor | power | D5 ignores cost/false claims and is set by same-model correlation | **Fixed**: false-claim condition added; operating characteristics quoted; miss correlation reported. |
| 10 | minor | power | D4 triggered by any arm with a high threshold | **Fixed**: D4 on pooled FRESH reviews, 20% threshold. |
| 11 | minor | rules | verdicts.csv writers, map conversion, version labels, failed reviews | **Fixed**: `harness/extract.py` builds the map and extracts verdicts mechanically; failed reviews re-run once, then missing; proportions throughout. |

No round 4 (limit of 3 rounds). Remaining accepted limits are listed in `spec.md`.
