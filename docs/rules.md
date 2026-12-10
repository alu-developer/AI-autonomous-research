# Rules: the steps every study follows

This is the one page of rules. Background and evidence: `blueprint.md`. Choosing questions: `research-question-criteria.md`. Reproductions add `reproduction-appendix.md`. Merged into one version on 2026-12-10 (before that, a newer copy of the framework sat outside the repo).

## Who decides what
- **The author decides topics and money, nothing else.** Propose, never decide. Never edit `budget/config.json`.
- **The author does not review results** (said 2026-11-27, confirmed 2026-12-10). Nothing waits for a human review, and no session asks him for one. The independent checks are blind AI reviews (steps 6 and 9) and an honest status line (step 10).
- **Contacting anyone outside the project** (original authors, GiveWell, a forum post) is the author's call. Sessions draft; the author sends. A discrepancy about a named study or person is never published before the authors were offered the spec, logs and numbers.

## The steps (studies under `studies/` and pipeline runs under `runs/` alike)
1. **Choose the question** with `research-question-criteria.md` (gates G1-G5; G1 as relaxed by the author on 2026-12-02). The author picks.
2. **Write the spec**: question and decision sentence; hypotheses with verdict rules (exact thresholds, interval level, what counts as supported / not supported / inconclusive); sample size and stopping rule; which runs count and how exclusions work; one primary hypothesis or a stated correction for several. Record your forecast for each verdict and main number (used only as a surprise log, step 10).
3. **Discrimination check.** Simulate data (or use pilot seeds outside the main data) under each world the hypotheses distinguish, run the analysis, and record how often each verdict comes out (`airesearch/discrimination.py`). Every verdict must be reachable in its own world and rare in the others. Each problem found is fixed or written into the spec's limits.
4. **Tests on the real code path.** Tests call the real harness on a small pilot seed, not stubs, and use `airesearch/sanity.py` where it applies: each method differs from its baseline on the same draws; no search or clamp sits at its bound; no score is zero or constant by construction; interval level and resample count in code equal the spec. Planted-defect tests stay useful, but they do not replace these.
5. **Freeze**: commit spec, code and tests (pipeline runs also `python -m airesearch freeze <id>`). Nothing from the main run may exist yet.
6. **Blind design review** (`design-review.md`): a fresh AI instance with only the frozen packet; respond to every problem; re-freeze; repeat until no critical problem or 3 rounds.
7. **Run** the main experiment. Log every attempt and failure (`python -m airesearch log` or the study's own log). Report all runs; never pick the best of several.
8. **Verdict by script** from the raw results and the frozen rules (`python -m airesearch verify <id>`, or the study's frozen `analysis.py`). Numbers that were not preregistered are labelled exploratory, never findings.
9. **Blind results audit** (`results-audit.md`): a fresh AI instance gets the spec, code and raw data, not the write-up; it recomputes the headline numbers and tries to break them. Respond to every problem in `results-audit.md`.
10. **Release.** Every report opens with a status line (format below) and stays within the claim ceilings (below). Pipeline runs: `python -m airesearch release <id>` must print "releasable", then `report <id>`. List results that surprised you, next to your forecast.
11. **Outcome log**: add an entry to `outcome-log.md` (who should read it, where it went, cost, checks reached; later: did it change anything).

Small exception: desk research with no experiment (a literature scan, a candidate list) skips steps 3-4 and 6-9, and says so in its status line.

## Status line (first line of every report)
`Status: machine-checked, not reviewed by a human expert. Checks: <which of steps 3, 4, 6, 8, 9 ran, with links>. Not checked: <what those checks did not cover>. Cost: <EUR>.`
A study that skipped a step says which and why. "Not a finding until the author reviews it" is no longer used: the author does not review, so the status line carries the information instead.

## Claim ceilings (what a report may say)
- "Supported" / "not supported" / "reproduced" only for preregistered verdicts computed by script, after the design review and the results audit.
- Exploratory or post-hoc numbers: "exploratory, not preregistered", never a conclusion.
- "Error" or "wrong" about a named study, person or organisation: never from this pipeline alone; at most "did not match when running X at version Y; likely cause: <label>" (`reproduction-appendix.md`).
- New causal or policy claims: hypothesis only.

## Other standing rules
- Choose studies, models and benchmarks by a rule recorded in the spec, not by what looks promising.
- Pin software and data versions; record dataset hashes.
- For AI topics use only current evidence (models from roughly the last 12 months); name models and dates.
- Verify details from the research notes in primary sources before relying on them; mark numbers read only from summaries.
- When the framework tests one of its own steps, a different instance scores the outcomes, blind to which arm is which.
- Keep dual-use and harm risk in mind; if a topic conflicts with public benefit, stop and ask.
- Log every decision in `LOG.md`. Run `python -m pytest -q` before committing.

## Known limits of these checks (2026-12-10)
- All reviewers are AI, mostly the same model as the author; shared blind spots are possible.
- The design reviewer's false-alarm rate on sound designs is not yet measured (all 6 test reviews said "redesign").
- The results audit is new: it uses the same mechanism that caught real code bugs in the design-review test, but has not itself been tested on planted bugs.
- The sanity checks and the discrimination check were shown to fire on the real Q1-Q3 bugs and pass the clean cases (LOG 2026-12-10), but they were written knowing those bugs.
