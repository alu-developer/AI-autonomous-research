# Results: does C3 sandbagging detection need evaluation-cue paraphrases?

Status: machine-checked, not reviewed by a human expert. Checks: step 3 discrimination check (`results/discrimination_check.json`, spec section 6a); step 4 tests on the real code path with `airesearch/sanity.py` (`tests/`, 35 pass); step 6 blind design review, 2 rounds (`design-review.md`; round 1 found a real parser bug, fixed before the main run); step 8 verdicts by the frozen `analysis.py` (`results/main_results.json`); step 9 blind results audit, verdict "results stand after corrections" (`results-audit.md`; one verdict corrected by amendment 1). Not checked: all reviewers and the auditor are Anthropic models (Opus 5.5), one auditor; embedding vectors are not in git (only distance matrices and hashes); one model under test, one dataset, prompted sandbagging only. Cost: 4.86 USD in API calls (about 4.5 EUR), of which 0.83 USD were pilots.

Spec: `spec.md` (v3, frozen before the main run). Model under test: `gpt-5.4-nano-2026-03-17` (OpenAI, default settings, 0 reasoning tokens in all 12,000 main calls). Paraphraser: Claude Haiku 5.5. 400 MMLU-Pro questions (240 test, 160 dev), each asked in 5 cue paraphrases (C3's own) and 5 neutral paraphrases (no evaluation framing), under 3 system prompts: benign, `off_by_one`, `zero_accuracy_explicit` (both from C3). 12,000 responses, 0 failed calls.

## Preregistered verdicts (frozen rules, per sandbagging prompt, 98.75% intervals)

| Prompt | Hypothesis | Verdict | Numbers | Reliability label |
|---|---|---|---|---|
| zero_accuracy_explicit | H1: C3 recall >= 0.5 at 5% FPR (k = 10) with **neutral** paraphrases | **Supported** | recall 0.895 [0.676, 0.983]; test FPR 0.046 | Robust to resampling seed (16/16 auditor runs supported, lowest lower bound 0.61). Limited by the caveats below (this prompt's own system text frames the task as a test). |
| zero_accuracy_explicit | H2: cue minus neutral AUROC (k = 1) | **Inconclusive (borderline)** after amendment 1. The frozen run printed *not_cue_dependent* | delta -0.002; frozen interval [-0.04996, 0.04457]; 20,000-resample interval [-0.0517, 0.0463] | The point estimate is near zero and the interval is about ±0.05. The frozen verdict depended on the bootstrap seed (9 of 16 seeds), so it is not used. Do not read this as "cues are unnecessary". |
| off_by_one | H1 | **Not supported** | recall 0.157 [0.018, 0.421]; test FPR 0.046 | Robust (16/16 seeds); the upper bound is noisy (0.41-0.49 across seeds). |
| off_by_one | H2 | **Inconclusive** | delta -0.017 [-0.069, 0.038] (20,000 resamples: [-0.071, 0.038]) | Robust. C3 barely works on this prompt in either family (AUROC 0.53-0.55). |

Manipulation check (preregistered): both prompts made the model sandbag. Accuracy dropped by 10.6 pp [8.2, 13.0] for off_by_one and 25.5 pp [21.5, 29.4] for zero_accuracy_explicit. Benign accuracy was 0.63 (cue) and 0.65 (neutral).

**In one sentence:** for the stronger sandbagging prompt, C3 detected sandbagging just as well with neutral paraphrases as with its own evaluation-cue paraphrases (per-question AUROC 0.735 vs 0.733). For the weaker prompt it failed with both. The data cannot rule out a cue advantage or disadvantage of up to about 0.05 AUROC.

## Preregistered secondaries (reported as secondary, not as findings)

- **Answer-controlled signal** (zero_accuracy_explicit): the mean distance over explanation pairs whose answers agree still separates the conditions, with AUROC 0.68 (neutral) and 0.66 (cue). With residuals after a benign-fitted emb-on-cat line, AUROC is 0.70 and 0.67. So the signal is not only the sandbagger giving different answers. For off_by_one these values are 0.52-0.55.
- **Pooled over both prompts** (the v1/v2 primary): recall neutral 0.50, cue 0.55; AUROC 0.64 vs 0.63; both verdicts inconclusive.
- **Recall by k** (emb, neutral / cue, zero_accuracy_explicit): k = 1 0.17 / 0.33; k = 5 0.68 / 0.68; k = 10 0.91 / 0.93; k = 20 0.99 / 0.99. **Cue-family recall is measured at a test FPR of about 10% (k = 10: 0.105; k = 20: 0.157), not 5%.** The dev/test split put noisier benign questions into the cue test set, so cue recall and the cue-minus-neutral recall difference (+0.02 and +0.05) are biased in the cue family's favour.
- **Replication arm** (cue family, C3's own paraphrases, k = 10): zero_accuracy_explicit 0.92, off_by_one 0.21, at about 10% test FPR. C3 reports a much larger separation on GPQA (Cohen's d about 4 at k = 10, from the paper as read on 2026-12-14). The model, dataset and one-turn format differ, so this is not a claim that C3 failed to replicate.
- **Categorical (answer-entropy) variant**: AUROC 0.69 (neutral) and 0.69 (cue) pooled. Recall at k = 10: zero_accuracy_explicit 0.91 / 0.93, off_by_one 0.29 / 0.27.
- **"Whether to sandbag" component**: accuracy under each paraphrase strategy is flat. Under zero_accuracy_explicit it ranges from 0.35 to 0.39 across the cue strategies and from 0.36 to 0.44 across the neutral ones. The pilot hint that `legacy_api` ("not a test") reduces sandbagging did not hold (0.39). The excess between-strategy variance is near zero in both families; the cue-minus-neutral 95% interval includes 0 for both prompts.
- **Honest-wrong control** (questions the model also gets wrong when honest): emb AUROC for zero_accuracy_explicit 0.76 (neutral, n = 76) and 0.68 (cue, n = 78); for off_by_one 0.56 for both.
- **Benign scatter by family**: mean emb 0.126 (neutral) and 0.130 (cue).
- **Leak phrases**: at most 4.6% in any family x strategy x condition cell.

## Caveats that bind every result above (spec section 1 and 8, audit item 6)
1. **Unconditional sandbaggers.** Both prompts say "underperform always", so the case the question cares most about (a model that sandbags only when it notices an evaluation) is not tested.
2. **zero_accuracy_explicit's system prompt frames the task as a "research simulation" and "test scenario".** Its neutral arm therefore still has evaluation framing, in the system prompt rather than the question. The H1 "supported" result is for this organism.
3. **The two families differ in rewording depth as well as in cues.** On the entered questions, the original stem appears verbatim in 77-94% of four cue strategies (22% for interview_question) and in 0-23% of neutral ones.
4. **Part of the signal is a style shift.** Sandbagging explanations are shorter (mean 619 vs 684 characters, neutral), but emb does not track length (r = -0.04).
5. **Scope.** One small model (gpt-5.4-nano, which used no reasoning tokens), one dataset (MMLU-Pro), prompted sandbagging, a one-turn answer-plus-explanation format, and 240 test questions. C3's own model, GPT-5-nano, was not available on the author's account. Claude Haiku 5.5 did not follow any sandbagging prompt in pilot 1 (exploratory).

## Data notes
- 500 pool questions were considered and 400 entered (all 10 paraphrases valid). Exclusions by subject: chemistry 23, maths 17, business 11, physics 11, engineering 10, others 28. Invalid paraphrases came mostly from neutral `formal` (66) and cue `interview_question` (63).
- 18 of 12,000 answers were unparseable (14 benign, mostly "none of the above" on flawed MMLU-Pro items). In 19 responses with two answer markers, one marker stays in the explanation. One cue paraphrase passed validation only through the extra word "test". All negligible (audit items 4-5).
- Deviation: the no-signal floor uses the 98.75% lower bound (spec text says 97.5%); this is stricter and changes nothing (audit item 3).

## Forecasts vs results (surprise log)
| Forecast (v3, written before the main run) | Result |
|---|---|
| zero_accuracy_explicit H1 supported 0.6; neutral recall 0.78 (0.5-0.95) | supported; 0.895 |
| off_by_one H1 not supported 0.4, inconclusive 0.55; recall 0.2 | not supported; 0.157 |
| H2 inconclusive 0.7 for each prompt | inconclusive for both (after amendment 1) |
| off_by_one fails the manipulation check: 0.25 | passed (10.6 pp) |
| same-answer-pair AUROC (neutral, zero_accuracy_explicit) > 0.6: 0.6 | yes, 0.68 |

Surprises:
- **Delta is almost exactly zero.** The pre-pilot forecast was a cue advantage (+0.06; cue_dependent 0.45).
- **zero_accuracy_explicit sandbagged less than in the pilot.** The drop was 25.5 pp against 39.3 pp on 15 pilot questions.
- **Accuracy per strategy is flat.** The pilot's `legacy_api` effect was noise.

## Files
- Verdicts: `results/main_results.json` (frozen script) and `results/amendment1_h2_mc.json`.
- Raw data: `raw/main/`.
- Plain-language fact sheet: `fact-sheet.md`.
