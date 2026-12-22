# Design review log

## Round 1 (2026-12-22)
Reviewer: fresh subagent (claude-opus-5-6), blind: only the packet (spec v1, harness, prompts, tests, `simulation.json`, the two role prompts). Full text: `design-review/round-1.md`. Freeze commit reviewed: 6ea39ad. Own slip: that commit was made with 1 of 13 tests failing (the test, not the code; problem 17).
Counts: 2 critical, 12 major, 3 minor (problem 16 "minor to major" counted as minor). Reviewer's verdict: run after fixes.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | thresholds | failure-mode rule "under 50%" lists citations in 91% of studies with no true difference | **holds** (published plain rate for citations is 40%); fixed: list uses the paired interval only, low rates shown apart |
| 2 | critical | construct | tests a new adapted prompt, not the framework's role prompts | **holds**; claim, title and decision narrowed, every change to the prompts listed, a listed type is only a candidate |
| 3 | major | confounds | known citation gap can drive the overall result; cause not isolated | fixed in part: overall without citations reported beside the primary; third arm not added (45 more reviews), stated as limit |
| 4 | major | fair comparison | severity definitions differ; only major flags judged; citation flags not checkable | fixed: shared definitions, major and minor judged, citation flags separate, AMBIGUOUS its own count |
| 5 | major | power | false-alarm comparison weak | accepted: descriptive only |
| 6 | major | power | per-type power not simulated | fixed: simulated and written into the spec |
| 7 | major | confounds | subagents may inherit framework rules | checked with a probe: no rules inherited; leftover context stated |
| 8 | major | rules open | pilot cannot be scored | fixed: wave 0 runs both arms and is judged by the main judge |
| 9 | major | exclusions | exclusions not in code | fixed and tested |
| 10 | major | code | issue parser miscounts | fixed: required `###` markers, strict parser, reformat rule |
| 11 | major | construct | one judge, no error measure | fixed: 20% judged twice, chance-match control on clean copies |
| 12 | major | power | simulation too kind | fixed: noise terms, forecast world, wrong comment removed, coverage stated |
| 13 | major | confounds | clean copies reachable | fixed: one copy per paper per wave, the rest archived, block list hashed; self-report stays a limit |
| 14 | major | rules open | models not fixed | fixed: named; arms run in the same wave |
| 15 | minor | thresholds | no reading rule | fixed: `reading()` |
| 16 | minor | premises | text conversion may leave clues | fixed (`\url{..%..}`); the 60 texts checked for the four named problems, none found |
| 17 | minor | code | test depends on its folder | fixed |
