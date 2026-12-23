# Results audit

2026-12-22. One fresh subagent (claude-sonnet-5-6, the session's model at that time) with `agents/results-auditor.md` as its prompt. Packet: spec, design-review log, harness, prompts, tests, run log, `scored.json`, judge index and arm map, raw judge inputs and verdicts, raw reviews, paper texts. No write-up, chat or notes. Blinding is by instruction only. Same model family as reviewers and judges. The full audit quotes review text about named papers and is kept outside this public repository (`review-benchmark/audit.md` in the project files).

The auditor recomputed every number from the raw judge folders and got the same values. Verdict: **results stand after corrections**.

Counts: 1 critical, 3 major, 2 minor.

| id | severity | category | problem | response |
|---|---|---|---|---|
| 1 | critical | verdict logic / data | The only listed failure mode (citations) rests partly on detections that credit a concern the reviewer also raised about the unaltered paper; one disputed verdict removes the listing. | Fixed as a post hoc sensitivity analysis (`amendment-1.md`, rule fixed before the extra judges ran). The auditor looked only at errors where the arms differed, so the check was run on all 180 errors for both arms. It removes 2 plain detections and 0 framework ones, both citations; citations then reads -8.9 [-21.9, +4.1] and the list is empty. The frozen result is reported first, the corrected one next to it. |
| 2 | major | data / code vs spec | The frozen chance-match control covered only 60 of 180 errors. | Fixed by the same amendment: 30 more judges, all 180 errors covered. Clean-copy detections: plain 2 of 180, framework 0 of 180, below the spec's 10% threshold. |
| 3 | major | no-op | No clean-copy flag of 556 was judged false, so the flag comparison says nothing. | Accepted: reported as uninformative between the arms. Exploratory control: the same judge prompt called 22 of 23 clearly false flags false (`results/flag_judge_control.json`), so it can reject blatant errors. Subtle spurious flags were not tested. |
| 4 | major | verdict logic | Detection is near the ceiling, so mathematics and numerics barely discriminate and the simulation does not describe this run. | Accepted as a limit, stated beside the primary and per-type numbers. |
| 5 | minor | alternative explanation | The plain arm made about three times as many fetches (260 vs 91 log lines). | Accepted: listed under limits as a description, not a finding. |
| 6 | minor | code vs spec | Run log lacked judge version and waves 1-3 entries. | Fixed in `run-log.md`. Tokens per review were recorded only as ranges. |
