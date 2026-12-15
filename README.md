# AI-autonomous-research

A thin "research director" layer for AI-run research that aims to help people. It does not replace existing agents or frameworks; it keeps their work honest. Goals, constraints and the author's role are in `docs/author-notes.md` (read first, never edit).

## What it enforces (and why)
The steps are in `docs/rules.md`; this table maps them to code.

| Rule | Counters (from the research notes and our own errors) | Code |
|---|---|---|
| Preregistered claims, frozen by hash: estimate claims (estimate + interval + plain reading; the default for new questions), reproduction claims (published value + tolerance) or hypothesis claims (verdict rule + interval level, only where a decision needs one) | post-hoc selection, metric misuse | `airesearch/spec.py` |
| Discrimination check before freezing: every verdict must be reachable, every estimate recovered | ceilings, unreachable bounds, pre-settled hypotheses | `airesearch/discrimination.py` |
| Tests on the real code path with generic sanity assertions | method equals baseline, search stuck at bound, score zero by symmetry, interval level or resample count differs from spec | `airesearch/sanity.py` |
| Blind design review by a fresh AI instance before the main run | designs that cannot discriminate, unchecked premises | `docs/design-review.md`, `agents/design-reviewer.md` |
| Hash-chained, append-only log of every attempt | losing context, hiding failures | `airesearch/runlog.py` |
| Verdict computed only from raw results vs frozen spec; interval level checked | overstated success, implementation drift | `airesearch/verify.py` |
| Blind results audit by a fresh AI instance after the run | code bugs that change conclusions | `docs/results-audit.md`, `agents/results-auditor.md` |
| Release gate: report only when all of the above exist, with an honest status line (no human review needed) | unverified claims, overclaiming | `airesearch/gate.py` |
| Hard monthly and per-run budget set by the author | runaway cost | `airesearch/budget.py` |

Question choice follows `docs/research-question-criteria.md` (gates, then scored, decision-linked; the author picks). The earlier `rank` script was removed on 2026-12-10: it was unused and rewarded easy-to-check topics by construction.

## Use
```
python -m airesearch new-run <id>              # then edit runs/<id>/spec.json
python -m airesearch freeze <id>               # lock the spec before running anything
python -m airesearch log <id> failure "..."    # log every attempt and failure
# the agent writes runs/<id>/outputs/results.json = {claim_id: number or {estimate, lo, hi, level}}
python -m airesearch verify <id>               # independent verdict
python -m airesearch release <id>              # what still blocks a report (design-review.md, results-audit.md, ...)
python -m airesearch report <id>               # report with status line
python -m airesearch approve <id> --reviewer NAME --decision accept   # optional, a named HUMAN only
python -m airesearch budget / spend <run> <eur> "<note>"
python -m pytest -q                            # tests
```

## Layout
- `airesearch/`: the package; `tests/`: tests
- `budget/`: caps (author-owned) and ledger
- `runs/<id>/`: one folder per pipeline run (spec, lock, log, outputs, verdict, design-review.md, results-audit.md)
- `agents/`: role prompts (`design-reviewer.md`, `results-auditor.md`); `evals/`: domain verifiers (e.g. the spreadsheet audit tool)
- `studies/`: studies run with their own scripts; they follow the same steps in `docs/rules.md` (frozen spec by commit, design review, script verdict, results audit, status line)
- `airesearch/checks.py`: mechanical checks for reproduction audits (protocol v2)
- `docs/`: `rules.md` (the rulebook), `audit-protocol-v2.md` (reproductions), `author-notes.md` (author's words), `research-question-criteria.md`, `design-review.md`, `results-audit.md`, `outcome-log.md`, `reproduction-appendix.md`, `blueprint.md` (background and evidence), `framework-evaluation.md`, `framework-research.md`, `topic-candidates.md`, `sources.md`
- `LOG.md`: decision log, newest first. `CLAUDE.md`: rules for Claude sessions

## Status
Framework v0.1 built and tested. Pilot 1 done (see docs/pilot-1-results.md). Framework v1 (2026-12-10): one rulebook in the repo, no human-review gate, discrimination and sanity checks, blind results audit. Results so far are machine-checked and not reviewed by a human expert; see `docs/outcome-log.md`.
