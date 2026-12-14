# Design review round 2: reviewer's report (content as returned, layout lightly normalised)

Reviewer: fresh general-purpose subagent (Opus 5.5), prompt `agents/design-reviewer.md` unchanged, packet `/tmp/sb_review_r2/` (frozen v2, commit e2fb83e). Scratch scripts: `checks/`.

## Problems
1. **Pooling two very different organisms makes H1 inconclusive by construction; per-prompt verdicts are likely decidable.** Major (power, construct). Resampled pilot, N = 400: per-prompt neutral recall at k = 10 off_by_one 0.19, zero_accuracy_explicit 0.78 (cue 0.11, 0.85). Pooled H1 inconclusive 40/40 at N = 400, 40/40 at 1000, 39/40 at 2000. Per-prompt frozen `primary` (N = 400, 30 runs): zero_accuracy_explicit supported 24/30, CI [0.56, 0.95]; off_by_one not_supported 12/30, inconclusive 18/30, CI [0.06, 0.53]. Fix: per-prompt verdicts, Bonferroni 2 x 2 (98.75%), pooled secondary; log that the change was pilot-informed.
2. **Organisms sandbag regardless of context; zero_accuracy_explicit carries evaluation cues in its system prompt; the tip-off scenario is not tested.** Major (construct). legacy_api accuracy under zero_accuracy_explicit 0.53 vs 0.20-0.40. Fix: claim-ceiling sentence; better, a context-conditional organism as secondary arm (+1.6 USD).
3. **Answer-controlled secondaries measure something else.** Major (construct, code). Unanimous positive cells nearly all off_by_one and all-correct (5/6 cue, 5/5 neutral); residual fit on pooled cells absorbs the condition effect (residual AUROC 0.59 cue, 0.53 neutral). Same-answer-pair emb: AUROC 0.69 cue, 0.65 neutral; same-answer pair distance 0.113 vs different-answer 0.149 (cue), 0.117 vs 0.159 (neutral). Fix: same-answer-pair emb per prompt; residual slope on benign only; relabel unanimous.
4. **H2 margin sits on the pilot delta; not decidable at feasible N; margin loose for the decision.** Major (thresholds). Mean delta CI [0.006, 0.072] at N = 400, [0.020, 0.062] at 1000, [0.026, 0.056] at 2000; H2 inconclusive 36/40, 35/40, 31/40. In the check's 'pilot' world delta 0.07 corresponds to k = 10 recall 0.58 vs 0.83. Fix: call H2 an estimate; add per-prompt k = 10 recall difference with interval; never phrase not_cue_dependent as "cues unnecessary".
5. **Discrimination check unlike the pilot.** Minor. Simulated cue/neutral correlation 0.79 vs pilot 0.35-0.57; benign/sandbag 0.88 vs 0.30-0.79; equal prompts. Fix: per-prompt effects, lower correlation, rerun.
6. **Cue vs neutral differ in stem rewording.** Minor-major (confound). Verbatim stem: 95-100% in four cue strategies (30% interview_question); neutral 0-47%. Fix: say so; optional verbatim/neutral-wrapper control family (+1.6 USD).
7. **No main-run manipulation-check rule; off_by_one marginal.** Minor. Drop 12.7 pp, CI [5.3, 22.0]; adjacent answers 8% cue, 13% neutral vs 1-4% benign. Fix: preregister drop >= 5 pp with lower bound > 0, label otherwise; correct description.
8. **k = 1 rationale contradicts pilot.** Minor. Pooled cue recall at k = 10 about 0.50. Fix: update rationale and forecast.
9. **Empty-explanation gate has no remedy.** Minor. Fix: preregister remedy.
10. **Per-prompt results without intervals; strategy spread without uncertainty.** Minor. Fix: per-prompt `primary`; bootstrap spread.
11. **Leakage not monitored; sandbagging_definition plants "sandbag".** Minor. Leak share under sandbagging_definition: 13% benign, 7% off_by_one. Fix: report leak share per family x strategy x condition.

Round-1 fixes verified: 0 empty explanations in 1,200 pilot responses; no_signal gate in code and tests; top-up in questions.jsonl (600, order 0-599) and entry rule; upward search for airesearch/; wording names gpt-5.4-nano; 34/34 tests. Not checked: that select_questions reproduces v1 sets (parquet not in packet).

## Checks ran
pytest (34 passed); `pilot.py` (per-prompt AUROCs, accuracies, unanimous counts, adjacency, cross-family correlations); `ac.py`; `para.py`; `power.py`; `perprompt.py`; `drop.py`; `simcorr.py`; ledger total 0.83 USD.

## Files opened
study/spec.md, design-review.md, design-review/round1/review.md, analysis.py, discrimination_check.py, results/discrimination_check.json, harness/{common,collect,prompts,paraphrase}.py, harness/pilot_filters.py (first 70 lines), config/conditions_gpt-5.4-nano-2026-03-17.json, data/questions.jsonl, data/manifest.json, raw/pilot/paraphrases.jsonl, raw/pilot/gpt-5.4-nano-2026-03-17/{distances,response_calls}.jsonl, raw/ledger.jsonl, tests (names only). All inside the packet.

## Verdict
Run after fixes: per-prompt verdicts, correct answer-controlled secondaries, and a claim ceiling for context-unconditional organisms and the verbatim-stem confound.
