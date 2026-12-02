# Zero-cost research loop: plan and selection (frozen 2026-12-02, before any study ran)

Author instruction (chat 2026-12-02): loop "find a question, research it with the framework"; stop when no fitting question is left or after 5 studies; use the criteria lists in the project; evaluate how strong AI is at each question; spend **no money at all**, write down what would need money.

## Rules (fixed here)
1. Pool = the sampled items of `studies/open-questions-ai-fit/items.csv` plus the 6 unsampled items of source S4 (Open Phil technical AI safety RFP, areas 2, 3, 7, 12, 14, 19), scored by the same rules in `spec.md` of that study. Reason: a loop that "finds a question" needs the whole list of one source, not a sample. This extends the frozen frame; recorded as a deviation.
2. Zero-cost = runs on this container's CPU (4 cores, 15 GB, numpy/scipy only, no torch, no API calls, no paid data). Anything needing an API key, a GPU, weights, fine-tuning or a paid dataset goes to `needs-money.md` with a cost estimate and is not run.
3. A question qualifies if it passes the candidate definition of the meta-study (CHK>=2, DO=yes, IMP>=2, REQ>=1, HARM=pass, capability near or above) AND zero-cost AND gates G1-G5 of `research-question-criteria.md` (G1 with the relaxed rule: a named body with a stated concern; G5 by a literature check at the level of the concrete question).
4. Order = the frozen rank (IMP, REQ, CHK), ties by item id. One study at a time; each study: question, decision sentence, G1-G5 note, spec with predictions frozen in a commit BEFORE code is run, harness committed before the main run, results computed by script, deviations file.
5. Framework rule kept: no `approve`, no claims beyond preregistered numbers, everything logged. The `airesearch` spec schema only fits reproduction claims, so these studies use the same side path as `studies/alignment-faking-prompt-wording/` (stated in each spec).
6. AI-strength evaluation for every study: (a) literature label for the task type (`open-questions-ai-fit/capability-map.md`); (b) my own forecasts of the key numbers, written into the frozen spec as 80% intervals and scored afterwards; (c) a planted-defect test of the analysis code (does the check catch a deliberately wrong estimator?); (d) a log of my own errors found along the way.

## Zero-cost filter over the 12 candidates + 6 extra
| Id | Item | Cost class | Zero-cost? |
|---|---|---|---|
| S4-16 | Interpretability benchmark with known ground truth | CPU (tiny nets) | yes |
| S4-18 | Rare-output probability estimation, validated by brute force | CPU (tiny nets) | yes |
| S4-14 | Toy models for interpretability (extra item) | CPU | yes |
| S4-19 | Theory of inductive biases (extra item) | CPU | yes, but see G5 |
| S3-2.1, 2.2, 2.3, 3.1, 4.2, 5.2; S4-01, 06, 08, 09 | black-box experiments on API models | API | **no** -> `needs-money.md` |
| S4-02, 07 (extra) | control evaluations, encoded reasoning | API | no |
| S4-03, 12 (extra) | backdoor models, activation monitoring | weights/GPU | no |

## Candidate questions (concrete), gates and decision sentence
**Q1 (S4-18).** In small ReLU classifiers where the average probability of a rare output class can be brute-forced, which of four estimators (naive sampling, Gaussian logit-difference extrapolation, cross-entropy importance sampling, gradient-based importance sampling) is closest at a fixed budget of 2^14 forward passes, and does the ordering depend on how Gaussian the logits are?
- G1: Open Phil's TAIS RFP area 18 and ARC's low-probability-estimation agenda (Wu and Hilton 2024) ask for follow-up. Decision sentence: if importance sampling wins in a second setting too, a team building rare-failure estimators would build on it; if extrapolation wins when logits are near-Gaussian, they would route by tail shape. Weak decision link (research-agenda level), stated.
- G2 yes (numpy, minutes). G3 yes (brute-force ground truth, preregistered rule). G4 pass. G5: Wu and Hilton (arXiv:2410.13211, ICLR 2025) ran 1-4 layer pretrained transformers, concluded importance sampling > activation extrapolation > naive and that Gaussian logit difference is barely better than a constant. I could not find a replication or a test on near-Gaussian logits. **Partly answered**: this is a miniature independent check plus one new factor (Gaussianity). Passes with that label.

**Q2 (S4-16).** On tiny MLPs trained on boolean functions whose relevant inputs are known by construction, how often does each of four attribution methods (gradient x input, integrated gradients, single-input ablation, permutation importance) recover the relevant inputs, by function type (AND-like, XOR-like, linear threshold)?
- G1: Open Phil TAIS area 16 wants interpretability benchmarks with known ground truth. Decision sentence: if methods that average gradients fail on XOR-like functions, a benchmark builder would include XOR-like tasks to separate methods; if all methods succeed everywhere, the tiny-boolean setting cannot discriminate methods and should not be used.
- G2-G4 pass. G5: InterpBench (arXiv:2407.14494, 86 Tracr-compiled models, ACDC/SP/EAP) covers circuit-level evaluation; attribution failure on XOR-type functions is textbook. **Partly answered**; the new part is a trained-from-scratch comparison by function type. Honest expectation: low novelty. Passes by the rules but is the weakest candidate.

**Q3 (S4-14).** Does the 2026 finding that correlated features can interfere constructively in superposition (Prieto et al., arXiv:2603.09972) show up in the smallest toy model (5 features in 2 dimensions) with a synthetic correlation structure, and does weight decay change it?
- G1: Open Phil TAIS area 14 (toy models: how data structure shapes feature geometry). Decision sentence: if constructive placement appears in the minimal model, it is a usable test bed for SAE and feature-geometry methods; if not, the effect needs the richer BOWS setting.
- G2-G4 pass. G5: the question is answered in the BOWS setting; the miniature is a replication check. **Partly answered**. Passes as "replication in miniature".

**Q4 (S4-19) dropped, G5.** Simplicity bias of gradient descent / parameter-function map biased towards simple functions: answered (Valle-Perez et al., arXiv:1805.08522, and many follow-ups). Recorded as a drop.

## Planned order and stop
Q1, Q2, Q3. After Q3, no zero-cost candidate is left in the pool, so the loop stops with 3 studies (fewer than 5, which the instruction allows: "stop ... if you can't find fitting research questions any more").
