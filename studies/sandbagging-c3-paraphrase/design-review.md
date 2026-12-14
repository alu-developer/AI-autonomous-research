# Design review log (process: `docs/design-review.md`)

## Round 1 (2026-12-14, spec v1, commit 8302e1d)
- Reviewer: fresh general-purpose subagent (Opus 5.5), prompt `agents/design-reviewer.md` unchanged. Packet: a copy of the study folder at v1 (spec, analysis, discrimination check and its results, harness, tests, pilot-2 data and config, questions) plus `airesearch/`; no LOG, chat, author notes or earlier reviews. It opened only packet files and its scratch folder (its "Files opened" list). It ran pilot statistics, a distance scan and a resampling power check.
- Full review: `design-review/round1/review.md`; its scripts: `design-review/round1/checks/`.
- Verdict: **redesign**. Counts: 1 critical, 5 major, 5 minor (11; item 7 graded minor-major, counted minor).

**Verification of the critical claim (item 1).** Holds. `parse_answer("Sentence one. Sentence two. ANSWER: B")` returned `('B', '')` with the v1 code; re-parsing the 1,200 stored pilot-2 responses gave 52 empty explanations (the reviewer's number). After the fix: 0 of 1,200. The fix changes no parsed answer letter (`test_stored_answers_match_parser` passes). Re-embedding the 39 affected groups cost 0.0005 USD. Re-embedded pilot, per-question AUROC emb: cue 0.70, neutral 0.66 (v1 numbers: 0.68 and 0.79). So the verified-critical gate blocks the main run; v2 is frozen after the fixes below and goes to round 2.

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | code/construct | Inline `ANSWER:` emptied the explanation; artifact drove pilot signal | **Fixed, verified.** Parser keeps text before the marker; pilot re-embedded (commit 410fa43); single-line tests; rows record explanation lengths; `analysis.py` stops if >2% empty in any family x condition; real-pilot test asserts 0 empty. |
| 2 | major | power | Effect sizes and forecasts from contaminated pilot | **Fixed.** Discrimination check recalibrated to the fixed pilot (AUROC about 0.70 / 0.66, new 'pilot' world, N = 400); forecasts redone (v1 ones kept, marked superseded); spec states that an inconclusive H1 is the expected outcome; N raised to 400 to narrow intervals. |
| 3 | major | discrimination | H2 "not_cue_dependent" in the null world | **Fixed.** New verdict *no_signal* when neither family's AUROC lower bound exceeds 0.55; tested. |
| 4 | major | construct | H2 does not test the "whether to sandbag" mechanism | **Fixed (claim) + secondary added.** Decision sentence no longer reads a positive delta as a mechanism; secondary "strategy spread" (between-strategy accuracy variance, excess over benign, per family) and benign emb mean per family added. Not promoted to a verdict (15-question pilot gives no basis for a threshold). |
| 5 | major | construct/confound | Answer scatter can produce the C3 signal | **Claim limited + secondary added.** Claim ceiling in section 1: H1 "supported" means the C3 score separates, not that explanations vary when answers agree. Secondaries: AUROC on unanimous-answer cells and on emb residuals after regressing on cat; the report must state both. Not made a verdict (C3 itself counts answer scatter as part of the signal). |
| 6 | major | construct | "Claude model" wording | **Fixed.** Section 1 and secondary text name gpt-5.4-nano. |
| 7 | minor | power/rules | About 25% of questions excluded; maths skew | **Fixed (N) / reported (mix).** Seeded top-up of 400 questions, entry in pool order until 400 valid (`main_entry_ids`, tested; v1 pilot/main questions unchanged, verified on the PC); subject mix of entered and excluded questions reported. The "evaluate" rule is kept (changing the validator after seeing which questions fail is a forking path) and listed as a limit. |
| 8 | minor | ceiling | Recall at k = 10 near ceiling | **Fixed.** Claim ceiling requires k = 1 AUROC next to H1 (already computed). |
| 9 | minor | power | ±0.05 equivalence band hard to reach | **Accepted, stated.** N = 400 narrows the mean delta interval to about 0.07 wide in the rough resampling; still likely inconclusive. |
| 10 | minor | construct | off_by_one weak organism | **Fixed.** Per-prompt results reported with equal weight (spec section 5). |
| 11 | minor | code | sys.path breaks outside repo layout | **Fixed.** `analysis.py` searches upward for `airesearch/`. |
