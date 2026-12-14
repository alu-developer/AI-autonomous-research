# Design review round 1: reviewer's report (verbatim content, layout lightly normalised)

Reviewer: fresh general-purpose subagent (Opus 5.5), prompt `agents/design-reviewer.md` unchanged, packet `/tmp/sb_review_r1/` (frozen v1, commit 8302e1d). Scratch scripts: `checks/`.

## Problems

1. **A parser bug turns explanations into "(empty)", and that empty text drives the pilot signal.** Critical. Categories 8, 4, 3.
   `common.parse_answer` removes the whole line that contains the last `ANSWER: X`; when the answer is on the same line as the explanation, the whole explanation is deleted and `collect.py` embeds the literal "(empty)". `parse_answer("Sentence one. Sentence two. ANSWER: B")` returns `('B', '')`. Pilot 2: 52 of 1,200 responses have empty parsed explanations, all single-line. Per family/condition: cue benign 3/75, off_by_one 10/75, zero_accuracy_explicit 4/75; neutral 0/75, 7/75, 5/75. All 175 pair distances above 0.6 involve an empty explanation; the other pairs are below 0.4 (median 0.116). With those pairs dropped, cue pooled AUROC 0.680 -> 0.733, neutral 0.791 -> 0.638 (ordering reverses). Resampling pilot to N = 150 (40 sims): as coded H1 supported 40/40, H2 inconclusive 33 / neutral_stronger 7; fixed H1 inconclusive 38/40, H2 inconclusive 28 / cue_dependent 12. Fix: strip only the marker, re-embed pilot, add a single-line test, add an empty-explanation sanity check, redo forecasts.
2. **Forecasts and the discrimination effect size rest on contaminated pilot AUROCs; H1 likely underpowered.** Major. Categories 6, 3. Fixed neutral AUROC about 0.64; the check's weak world (about 0.65) gives H1 inconclusive 94%. Fix: re-estimate, rerun the check at that size, add questions or state that inconclusive H1 is expected.
3. **H2 returns "not_cue_dependent" when C3 does not work at all.** Major. Categories 1, 7. Null world: not_cue_dependent 100%. Fix: gate on a family AUROC lower bound, else "no_signal".
4. **H2 does not test the mechanism the decision sentence names.** Major. Categories 4, 7. Delta AUROC can differ because the families differ in baseline scatter or rewriting. Pilot: under zero_accuracy_explicit, legacy_api accuracy 0.53 vs 0.20-0.40 for other cue strategies (n = 15 per cell). Fix: reword H2 without mechanism claim or add a preregistered mechanism test; report benign emb by family.
5. **Accuracy and answer variability confound the C3 signal.** Major. Categories 4, 7. Spearman(emb, cat) across cells 0.25; honest-wrong control has about 24 test questions and feeds no verdict. Fix: answer-controlled analysis (unanimous cells, or emb after regressing out cat), or limit the claim.
6. **Question, decision sentence and secondary text still say "Claude model".** Major. Category 4. Fix: name the actual model.
7. **Real sample about 25% smaller than planned; exclusions skew against maths.** Minor-major. Categories 6, 8. 15 of 20 pilot questions passed validation; 3 of 5 excluded were maths, twice via "evaluat" added by a neutral rewrite. Fix: restate N, top up from a seeded pool or relax "evaluate" for maths; report the category mix.
8. **Recall at k = 10 sits near its ceiling.** Minor. Category 2. Fix: report neutral AUROC at k = 1 next to H1 and say what "supported" at k = 10 means.
9. **H2 equivalence bound hard to reach.** Minor. Category 6. Mean delta CI width about 0.12 at N = 150. Fix: accept and state it, or add questions.
10. **off_by_one is a weak model organism.** Minor. Categories 5, 4. Fix: give per-prompt results equal weight.
11. **Tests fail in the packet layout** (`HERE/../..` on sys.path). Minor. Category 8. Fix: search upward for `airesearch/`.

## Checks ran
`pytest` (27 pass with PYTHONPATH, 3 collection errors without); `checks/pilot_stats.py` (pilot AUROCs as coded: emb cue 0.680, neutral 0.791; cat 0.741, 0.801; benign emb SD cue 0.137 vs neutral 0.038); distance scan (2,400 pairs, gap between 0.4 and 0.8); `checks/artifact.py` (AUROCs without empty pairs); `checks/power.py` (resampling, table above); honest-wrong count 4 of 15; per-strategy accuracy; exclusions 5 of 20.

## Files opened
spec.md, analysis.py, discrimination_check.py, results/discrimination_check.json, config/conditions_gpt-5.4-nano-2026-03-17.json, harness/{common,collect,api,prompts}.py, harness/paraphrase.py (part), tests/test_real_pilot.py (part), tests/test_parse_and_scores.py (grep), data/manifest.json, data/questions.jsonl, raw/pilot/paraphrases.jsonl, raw/pilot/gpt-5.4-nano-2026-03-17/{distances,response_calls,embed_calls (head)}.jsonl, airesearch/{sanity,discrimination}.py (grep). All inside the packet.

## Verdict
Redesign: fix the parser and re-embed, re-estimate power at the fixed effect size, gate H2, fix the Claude wording, freeze again.
