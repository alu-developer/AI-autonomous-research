# Design review log: Q3 rerun

## Round 1 (2026-12-14)
- Reviewer: fresh subagent (Opus, Claude Code Agent tool, general-purpose), prompt = `agents/design-reviewer.md` verbatim with packet path. Blind: packet folder `/tmp/rv/kq7m/packet` outside the repository with the v1 spec, code, tests, gate output, the original Q3 spec/harness/analysis and its results (the pilot), `rules.md`, `airesearch/discrimination.py` and `sanity.py`; told not to open anything else. Its file list shows only packet files.
- Packet commit: 651169d. Full review: `design-review/round1.md`; its scripts: `design-review/round1-scratch/`.
- Verdict line: "run after fixes" (advice only).

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | discrimination / premises | E[D] = 0 in indep by exchangeability; H3a cannot be "artifact" | **Holds** (identity re-run by me: max 5.9e-17 / 1.0e-16; exchangeability argument checked against the harness). Fixed in v2: H3a is a symmetry/code check, not a verdict; size 600 |
| 2 | major | power / premises | gate's safeguard side is wrong for a band hypothesis; sized on an impossible world | Holds. v2 gate recentres to mean 0; framework proposal (results.md) |
| 3 | major | construct / confounds | decision sentence overreaches; H1/H2 measure merging | Holds. Decision sentence reworded; merging stays a limit (a partial co-activation condition would be a new question) |
| 4 | minor | ceiling / construct | H2 driven by co-pairs reaching cosine ceiling | Fixed: components preregistered as secondaries |
| 5 | minor | ceiling | H1/H2/H3b certain | Accepted; stated in spec v2 |
| 6 | minor | construct | D is discrete | Accepted as limit |
| 7 | minor | rules | no multiplicity correction | Fixed: Bonferroni over 3 |
| 8 | minor | code | W not stored | Fixed |
| 9 | minor | code | error handling | Fixed |
| 10 | minor | spec/code | gate_log.txt claim, arguments not recorded | Fixed: gate_log.txt is committed (v1 run with arguments 30 300 1000 2000 4000 6000); v2 arguments in results.md |
| 11 | minor | rules | run overwrites | Fixed: refuses to overwrite |

Counts: 1 critical (held), 2 major, 8 minor. A critical problem held and was fixed, so round 2 follows.
