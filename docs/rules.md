# Rules: the steps every study follows

This is the one page of rules. Background and evidence: `blueprint.md`. Choosing questions: `research-question-criteria.md`. Reproductions add `reproduction-appendix.md`. Merged into one version on 2026-12-10 (before that, a newer copy of the framework sat outside the repo).

## Who decides what
- **The author decides topics and money, nothing else.** Propose, never decide. Never edit `budget/config.json`.
- **The author does not review results** (said 2026-11-27, confirmed 2026-12-10). Nothing waits for a human review, and no session asks him for one. The independent checks are blind AI reviews (steps 6 and 9) and an honest status line (step 10).
- **Contacting anyone outside the project** (original authors, GiveWell, a forum post) is the author's call. Sessions draft; the author sends. A discrepancy about a named study or person is never published before the authors were offered the spec, logs and numbers.

## The steps (studies under `studies/` and pipeline runs under `runs/` alike)
1. **Choose the question** with `research-question-criteria.md` (gates G1-G5; G1 as relaxed by the author on 2026-12-02). The author picks. Before starting, check `main`, open pull requests, `LOG.md` and project memory for the same or overlapping work (Q1 and Q2 were recomputed twice in parallel on 2026-12-03).
2. **Write the spec**: question and decision sentence; hypotheses with verdict rules (exact thresholds, interval level, what counts as supported / not supported / inconclusive); sample size and stopping rule; which runs count and how exclusions work; one primary hypothesis or a stated correction for several. Record your forecast for each verdict and main number (used only as a surprise log, step 10).
3. **Discrimination check.** Simulate data (or use pilot seeds outside the main data) under each world the hypotheses distinguish, run the analysis, and record how often each verdict comes out (`airesearch/discrimination.py`). Every verdict must be reachable in its own world and rare in the others. Each problem found is fixed or written into the spec's limits. Any control used to measure false alarms (a "clean" or null design, a sound example) must pass this check and step 4 itself before use: 2 of the 6 "clean" designs in the review-setups study had verdict-changing defects, which made its false-alarm question unanswerable.
   **Go/no-go before the freeze** (added 2026-12-14). Also simulate the *expected world*: rates, variances and effects taken from a pilot of the real pipeline (run a small pilot first if there is none), with each effect set to its safeguard value, the lower bound of the pilot's 60% interval (`discrimination.safeguard`), not the point estimate. Where the analysis works on real records (answers, reviews, embeddings), build that world by resampling the pilot records and planting the effect at that size, rather than from an invented model. Every primary hypothesis must end decisive (not inconclusive, uninformative or at a ceiling) in at least 80% of the runs of the expected world (`discrimination.gate`). If one does not, before the freeze: add data, use a more sensitive design or harder material, or relabel the hypothesis "estimate only" in the spec (reported as a number with its interval, no verdict). Writing it into the limits is not enough. If no primary hypothesis passes, the study is not run as designed: propose a changed design or a stop to the author before spending money. Reason: the review-setups and sandbagging studies passed the check above and still ended at the ceiling or inconclusive, as their own pilots had predicted (`studies/pre-run-gate-retest/`).
4. **Tests on the real code path.** Tests call the real harness on a small pilot seed, not stubs, and use `airesearch/sanity.py` where it applies: each method differs from its baseline on the same draws; no search or clamp sits at its bound; no score is zero or constant by construction; interval level and resample count in code equal the spec; every preregistered input exists (`sanity.required_inputs`; an analysis never skips a missing input silently). Tests also cover the glue code (parsers, extractors, file merging) with fixtures of awkward real input, such as hedged or mixed wording: in the review-setups study a verdict parser misread 3 of 60 reviews and no test covered it. Planted-defect tests stay useful, but they do not replace these.
5. **Freeze**: commit spec, code and tests (pipeline runs also `python -m airesearch freeze <id>`). Nothing from the main run may exist yet.
6. **Blind design review** (`design-review.md`): one fresh AI instance with only the frozen packet (a second one only for results that leave the project); respond to every problem; check every critical claim; the run is blocked only by a critical problem that holds, never by the reviewer's verdict line; re-freeze; a new round only if a critical problem held and was fixed, at most 3 rounds.
7. **Run** the main experiment. Log every attempt and failure (`python -m airesearch log` or the study's own log). Report all runs; never pick the best of several.
8. **Verdict by script** from the raw results and the frozen rules (`python -m airesearch verify <id>`, or the study's frozen `analysis.py`). Numbers that were not preregistered are labelled exploratory, never findings.
9. **Blind results audit** (`results-audit.md`): a fresh AI instance gets the spec, code and raw data, not the write-up; it recomputes the headline numbers and tries to break them. Respond to every problem in `results-audit.md`.
10. **Release.** Every report opens with a status line (format below) and stays within the claim ceilings (below). Pipeline runs: `python -m airesearch release <id>` must print "releasable", then `report <id>`. List results that surprised you, next to your forecast.
11. **Outcome log**: add an entry to `outcome-log.md` (who should read it, where it went, cost, checks reached; later: did it change anything). Name one concrete outlet and audience where the result could be useful (or say "none" and why), so the author can decide; no draft message is needed.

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
- When the framework tests one of its own steps, a different instance scores the outcomes, blind to which arm is which. For internal method studies one blind scorer and one adjudication suffice; a second scorer or adjudicator for agreement checks is needed only for results that leave the project (author, 2026-12-11). Planted flaws or bugs are first calibrated on throwaway instances (not the arms) until they are caught roughly 50-70% of the time; otherwise every arm sits at the ceiling and the comparison says nothing (review-setups study, 2026-12-11).
- Open every pull request against `main`, never on top of another unmerged pull request, so finished work cannot go missing whatever the merge order (lesson from PRs 5 and 6).
- Keep dual-use and harm risk in mind; if a topic conflicts with public benefit, stop and ask.
- Log every decision in `LOG.md`. Run `python -m pytest -q` before committing.

## Known limits of these checks (updated 2026-12-11)
- All reviewers are AI, Anthropic models only; shared blind spots are possible. The author decided against a paid other-provider reviewer (2026-12-10, 2026-12-11).
- The design reviewer's false-alarm rate was measured on 1 truly sound design only (4 reviews: no critical problem that held, but 3 of 4 asked for changes). Its miss rate on subtle flaws is unknown: every reviewer setup caught every planted flaw in the review-setups study (`studies/review-setups/results.md`).
- The results audit found 1 real bug in its first use (review-setups, 2026-12-11), and caught 5 of 5 planted bugs with no false alarm on a clean copy (`studies/results-audit-validation/`, n = 1 audit per copy, obvious bug types on a toy study). Subtle bugs are untested.
- The go/no-go gate (step 3, added 2026-12-14) flagged all 4 primary decisions that ended undecided in the sandbagging and review-setups studies and wrongly blocked 1 of 2 that ended decisive (`studies/pre-run-gate-retest/`, retrospective, n = 2 studies, outcomes known in advance). Its 80% threshold and the 60% safeguard level are conventions.
- The sanity checks and the discrimination check were shown to fire on the real Q1-Q3 bugs and pass the clean cases (LOG 2026-12-10), but they were written knowing those bugs.
