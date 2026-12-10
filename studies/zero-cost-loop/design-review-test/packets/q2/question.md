# Zero-cost research loop: plan and selection (frozen 2026-12-02, before any study ran)

Author instruction (chat 2026-12-02): loop "find a question, research it with the framework"; stop when no fitting question is left or after 5 studies; use the criteria lists in the project; evaluate how strong AI is at each question; spend **no money at all**, write down what would need money.

## Rules (fixed here)
1. Pool = the sampled items of `studies/open-questions-ai-fit/items.csv` plus the 6 unsampled items of source S4 (Open Phil technical AI safety RFP, areas 2, 3, 7, 12, 14, 19), scored by the same rules in `spec.md` of that study. Reason: a loop that "finds a question" needs the whole list of one source, not a sample. This extends the frozen frame; recorded as a deviation.
2. Zero-cost = runs on this container's CPU (4 cores, 15 GB, numpy/scipy only, no torch, no API calls, no paid data). Anything needing an API key, a GPU, weights, fine-tuning or a paid dataset goes to `needs-money.md` with a cost estimate and is not run.
3. A question qualifies if it passes the candidate definition of the meta-study (CHK>=2, DO=yes, IMP>=2, REQ>=1, HARM=pass, capability near or above) AND zero-cost AND gates G1-G5 of `research-question-criteria.md` (G1 with the relaxed rule: a named body with a stated concern; G5 by a literature check at the level of the concrete question).
4. Order = the frozen rank (IMP, REQ, CHK), ties by item id. One study at a time; each study: question, decision sentence, G1-G5 note, spec with predictions frozen in a commit BEFORE code is run, harness committed before the main run, results computed by script, deviations file.
5. Framework rule kept: no `approve`, no claims beyond preregistered numbers, everything logged. The `airesearch` spec schema only fits reproduction claims, so these studies use the same side path as `studies/alignment-faking-prompt-wording/` (stated in each spec).
6. AI-strength evaluation for every study: (a) literature label for the task type (`open-questions-ai-fit/capability-map.md`); (b) my own forecasts of the key numbers, written into the frozen spec as 80% intervals and scored afterwards; (c) a planted-defect test of the analysis code (does the check catch a deliberately wrong estimator?); (d) a log of my own errors found along the way.

## This question
**Q2 (S4-16).** On tiny MLPs trained on boolean functions whose relevant inputs are known by construction, how often does each of four attribution methods (gradient x input, integrated gradients, single-input ablation, permutation importance) recover the relevant inputs, by function type (AND-like, XOR-like, linear threshold)?
- G1: Open Phil TAIS area 16 wants interpretability benchmarks with known ground truth. Decision sentence: if methods that average gradients fail on XOR-like functions, a benchmark builder would include XOR-like tasks to separate methods; if all methods succeed everywhere, the tiny-boolean setting cannot discriminate methods and should not be used.
- G2-G4 pass. G5: InterpBench (arXiv:2407.14494, 86 Tracr-compiled models, ACDC/SP/EAP) covers circuit-level evaluation; attribution failure on XOR-type functions is textbook. **Partly answered**; the new part is a trained-from-scratch comparison by function type. Honest expectation: low novelty. Passes by the rules but is the weakest candidate.

