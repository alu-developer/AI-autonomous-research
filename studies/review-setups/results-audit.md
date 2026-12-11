# Results audit (step 9)

- Date: 2026-12-11. Auditor: fresh Claude Opus subagent, prompt `agents/results-auditor.md`, 1 round.
- Blinding: packet copied to a separate folder outside the repository (spec, `analysis.py`, `design-review.md` and `design-review/`, `deviations.md` as of 2026-12-10, `materials/`, `harness/`, `scoring/`, `tests/`, `reviews/raw`, `reviews/reduced`, `review_map.json`, `run_log.json`). No `results.md`, no chat. The auditor listed every file it opened; all were in the packet.
- Audit text: `results-audit/audit-text.md`; its scripts and outputs: `results-audit/checks/`.
- Verdict: **results stand after corrections**.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | major | data/recompute | Verdict parser misreads 3 of 60 verdicts (keyword order, not position) | Fixed in `harness/extract.py`; `verdicts.csv` regenerated; analysis rerun. OTHER clean penalised 2 -> 3, discrimination 0.67 -> 0.50; no decision changes. |
| 2 | major | verdict logic | 5 of 6 "clean" controls have problems that hold; D3 not measurable | Accepted. `results.md` reports D3 as not measurable, gives clean results per base and names B5 as the only sound control. Framework proposal: discrimination-check controls before use. |
| 3 | major | code-vs-spec | Second scorer and second adjudicator missing; `analysis.py` skips them silently | Accepted as a deviation (`deviations.md`); stated in the status line. |
| 4 | minor | code-vs-spec | D1 false-alarm term uses all packets, spec says clean | Accepted; reported in `results.md`; no effect (ceiling). Frozen code left unchanged. |
| 5 | minor | no-op | McNemar and miss correlations degenerate | Accepted; reported as ties / undefined. |
| 6 | minor | missing output | Pair cost and forecast scoring not computed; key.md vs spec on clean "run after fixes" | Pair cost and forecast scoring added to `results.md` (Brier 0.149, 0/5 recall intervals covered, matching the auditor). The spec rule was used, as frozen. |
| 7 | minor | data | Two implausibly short review times | Explained: resumed after a rate limit, only the resumed part timed (`deviations.md`). |
| 8 | minor | alternative explanation | Same-model adjudicators may confirm reviewers | Accepted as a limit; D4 labelled moderate reliability. |

Counts: 0 critical, 3 major, 5 minor.
