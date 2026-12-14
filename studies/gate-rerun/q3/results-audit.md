# Results audit log: Q3 rerun

- 2026-12-14. Auditor: fresh subagent (Opus), prompt `agents/results-auditor.md` verbatim with packet path. Packet `/tmp/ra/w8nd/packet`: spec (v1, v2, v2.1), frozen code, raw `results/q3_rerun.jsonl`, run.log, design-review log and reviews, the original Q3 harness/spec/results; no write-up, no analysis.json. Its file list shows only packet files. Full text: `results-audit-text.md`; scripts: `results-audit-scratch/`.
- Verdict: **results stand.** Every preregistered verdict and number recomputed exactly with its own script.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | minor | alternative explanation | H2 effect size depends on the 0.1 norm threshold (0.52 at 0.02, 0.33 at 0.1); direction robust | Accepted; reported as "0.33 under the 0.1 rule", sweep cited as exploratory |
| 2 | minor | alternative explanation | about 20% of the H2 effect is a change in represented count | Accepted; 6-feature effect 0.26 reported beside 0.33 |
| 3 | minor | verdict logic | "mainly merging" rule is close to automatic (other-pair change fixed by 2-D geometry) | Accepted; reported as a description of components, not independent support |
| 4 | minor | code-vs-spec | ceiling share counts models with an unrepresented co-pair (61% vs 51% with all 3) | Accepted; both numbers reported |

Counts: 0 critical, 0 major, 4 minor.
