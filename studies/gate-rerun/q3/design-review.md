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

## Round 2 (2026-12-14)
- Reviewer: new fresh subagent (Opus), same prompt, packet `/tmp/rv2/hb3x/packet` (v2 spec and code at commit d201585, plus the round-1 review and this log). Full review `design-review/round2.md`, scripts `design-review/round2-scratch/`. Verdict line: "run after fixes". It trained 900 models on seeds 91000+ (outside the main run): 0 errors, all three primaries decisive, H3a check null.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | major | discrimination | every outcome fixed before the run; rerun is no evidence about the gate | Accepted; stated in spec v2.1 |
| 2 | major | rules | no decision sentence; v1 lines not marked superseded | Fixed in v2.1 |
| 3 | major | power | ±0.15 band too loose for a bug check (bias 0.08 passes 66%) | Fixed: "interval contains 0" is the primary form |
| 4 | major | construct | no rule for reading H2 as merging | Fixed: preregistered reading rule with intervals |
| 5 | minor | confound | D depends on represented count | Fixed: 6-feature sensitivity |
| 6 | minor | construct | other-pair cosine set by 2-D geometry | Accepted as limit |
| 7 | minor | rules | gate arguments not recorded; check() not run | v2 gate arguments: `python gate_q3.py 30 100 600`; v1 arguments in gate_log.txt; check() rates taken from the reviewer's simulation |
| 8 | minor | rules | no crash rule | Fixed: crash rule in v2.1 |

Counts: 0 critical, 4 major, 4 minor. No critical problem, so no round 3; run after these fixes.
