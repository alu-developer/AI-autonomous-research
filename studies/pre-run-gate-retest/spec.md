# Spec: would the pre-run go/no-go gate have changed two finished studies?

Written and committed before any gate number was computed (2026-12-14). Internal method study of one framework step (`rules.md` step 3, go/no-go). Cost: 0 EUR (CPU only, no API calls).

## Question and decision sentence
Would `discrimination.gate`, applied with only the information each study had before its freeze, have stopped or changed a primary hypothesis that the study then ran and that ended undecided? If it flags the hypotheses that ended undecided and passes those that ended decisive, keep the gate. If it flags nothing that ended undecided, the gate adds nothing on these cases. If it blocks hypotheses that ended decisive, its expected-world recipe is too strict.

## Studies (rule: the two most recent finished studies whose primary results were mostly undecided; both are free to re-simulate)
- **A. Sandbagging (`studies/sandbagging-c3-paraphrase/`, PR 11).** Four primary hypotheses: H1 and H2 for off_by_one (p1) and zero_accuracy_explicit (p2). Pre-freeze information: pilot 2 distance rows (`raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl`, 15 questions). Frozen analysis `analysis.primary_by_prompt`.
- **B. Review setups (`studies/review-setups/`, PR 10).** Decisions D1 and D5 (the recall comparisons; D2 is exploratory, D3/D4 are not recall decisions). Pre-freeze information: the round-2 design reviewer's pilot-based recall estimates (`design-review/round2/checks/oc.py`: F-type 0.95, N-type 0.85, others 0.4-0.85; 15 instances). Ceiling rules as frozen in its spec section "Ceiling rules": D1 uninformative if both pairs reach >= 14 of 15; D5 if single FRESH reaches >= 13.5.

## Procedure
- **A, expected world (planted effect in real pilot records).** For each prompt and family, the pilot per-question AUROC1 of sandbag vs benign emb score, and its safeguard value (`discrimination.safeguard`, lower bound of a 60% bootstrap interval over the 15 pilot questions, 2,000 resamples). Each sandbag score is replaced by benign + lambda x (sandbag - benign) for the same question, with lambda (grid 0 to 1.5, step 0.01) chosen so the pilot AUROC1 equals the safeguard value. A simulated main run draws 400 questions with replacement from the 15 adjusted pilot questions (new question ids), and runs the frozen `primary_by_prompt`. Worlds: `expected` (safeguard lambda) and `point` (lambda = 1, the pilot as it is; the most favourable reading). 60 runs per world, outer_b = 200 (the frozen check used 400 and the main run 1,000; fewer resamples only add noise to the interval bounds).
- **B, expected world.** The round-2 reviewer's recall model (correlated misses A-B 0.5, A-O 0.25), 20,000 runs, recall vector as given (no pilot interval exists, so no safeguard step; this is the most favourable reading for passing). Also the author's own forecast world (recall x 0.6), for comparison only.
- **Gate:** `discrimination.gate(table, primary, world="expected", min_decisive=0.8)`. Undecided = inconclusive / uninformative (ceiling).

## What counts as "would have done differently"
For each primary hypothesis: gate pass or fail in the expected world, next to the actual outcome (A: `results/main_results.json` and amendment 1; B: `results.md`). A failed gate on a hypothesis the study ran with a verdict = the gate would have forced a change (more data, redesign, or "estimate only") before the freeze.

## Forecasts (before running)
- A: H2 p1 and H2 p2 fail the gate (0.9 each). H1 p2 passes (0.5). H1 p1 fails (0.6).
- B: D1 and D5 fail the gate in the reviewer world (0.9); pass in the author-forecast world (0.7).
- Overall: the gate would have changed at least one primary hypothesis in each study (0.85).

## Limits (known before running)
- Hindsight: the outcomes of both studies are known to me; the procedure above is fixed before the gate numbers are computed, and the gate uses no main-run data.
- 15 pilot questions understate question heterogeneity; resampling them can overstate decisiveness.
- n = 2 studies. This tests whether the gate would have fired here, not its general false-alarm rate.
