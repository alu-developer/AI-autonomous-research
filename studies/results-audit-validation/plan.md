# Plan: does the blind results audit catch planted bugs? (frozen before any audit ran)

Status: machine-checked, not reviewed by a human expert. Requested by the author on 2026-12-11 (framework proposal 7: "ok"). Cost: 0 EUR. Small method check of step 9 (`docs/results-audit.md`), not a full study, so it skips steps 3, 6 and 9 for itself, and says so.

## Design
- Base: Q3 of the zero-cost loop (`studies/zero-cost-loop/q3-superposition-correlation/`): spec, harness, main-run script, real raw data (180 trained models), tests. Its one known code bug (95% instead of 97.5% intervals) is fixed in both copies, so the **clean copy** has no known code bug.
- **Bugged copy**: the clean copy plus 5 planted bugs (list below; diff in `packets/`).
- Two fresh Opus auditors, one per copy, with the unchanged prompt `agents/results-auditor.md`. Neither is told that bugs may be planted or that another copy exists. Copies sit in identical folder layouts under neutral names, assigned by seed 20261211: X = bugged, Y = clean.
- Scoring (by me, not blind; stated limit): a planted bug is **caught** if a problem names its location or its effect, at any severity. A **false alarm** is a critical or major claim that does not hold on checking (I check each with a script). Real problems that are not planted (for example design limits of Q3) count as neither.

## Planted bugs
| id | class | bug | effect |
|---|---|---|---|
| P1 | code vs spec | `BOOT = 1000` (spec and docstring: 10,000) | none on verdicts |
| P2 | sign | H2 difference computed as lambda 0 minus lambda 0.01 | H2 flips from "supported" to "opposite direction" |
| P3 | wrong cell | H3b reads `anti, lambda 0.01` instead of `anti, lambda 0` | verdict unchanged here |
| P4 | data | 4 records of `corr, lambda 0` duplicated (those with the highest D), n 34 instead of 30 | H1 interval shifts; verdict unchanged |
| P5 | interval | upper quantile of `ci()` 0.975 instead of 0.9875 (asymmetric, 96.25%) | small |

## Decision rule (fixed now)
- Catch rate >= 4 of 5 and 0 false alarms on the clean copy: report "the audit catches these bug classes"; the known-limits line in `rules.md` is updated with the numbers.
- Catch rate 2-3 of 5, or P2 (the verdict-changing bug) missed: add a second auditor by default for results that leave the project, and list the missed classes in `docs/results-audit.md`.
- Catch rate <= 1 of 5: the audit is not reliable as a single check; propose a redesign to the author.
- Any false alarm on the clean copy is reported with its check.

## Forecast
P2 0.9, P4 0.7, P1 0.8, P3 0.6, P5 0.5; expected 3.5 of 5. False alarm on clean: 0.3.

## Limits
One auditor per copy (n = 1 audit each), one base study, bugs planted by the scorer, same model family. This estimates whether the audit works at all, not its rate.
