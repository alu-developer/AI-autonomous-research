# Reproduction appendix: verification ladder V0-V5

Applies ONLY when a study reproduces published numbers (pilot 1, Unjournal, GiveWell-style audits). Written 2026-11-27; moved here from `blueprint.md` on 2026-12-10, because reproductions were deprioritised after the meta-study (2026-12-02) and keeping these steps as general rules implied checks that never ran. As of 2026-12-10, V1 blinding, the V2 assertion library, V4 and V5 have never been run; any reproduction report must say which levels it actually reached.

What was actually used in the Unjournal audits is `audit-protocol-v2.md` with `airesearch/checks.py` (published values confirmed in the PDF text layer by script; edits to the authors' code flagged). Use that protocol first; the ladder below lists what it does not cover.

The general steps in `rules.md` (freeze, design review, script verdict, results audit, status line) still apply on top.

## Verification ladder
Each level adds a check that does not share the previous level's failure mode. A result's status is the highest level it passed WITH independence, not the number of checks run.

| Level | Check | Catches | Does not catch |
|---|---|---|---|
| V0 | Re-run shipped code in a pinned environment, fixed seeds | tampering, environment drift, non-determinism | wrong-by-construction results, wrong specification |
| V1 | Independent, blinded extraction of both sides; comparison by script. Published numbers from page images (not only PDF text); rerun numbers read from machine-readable output by a script, never typed by the agent; the rerun extractor never sees the published numbers; two extractors (different model family or method) on the published side, disagreement flagged | transcription slips (these mostly create FALSE discrepancies), anchoring (makes matches too easy) | errors shared by both extractors |
| V2 | Pre-registered generic assertions, written in the frozen spec before the run: sample size and degrees of freedom equal the paper's; sign and order of magnitude plausible vs a trivial baseline (constant predictor, zero effect); reference categories and coding conventions as documented; every reported number has a computation path from data (no numeric literals); no access to anything outside the declared inputs | convention and sample bugs, hardcoded numbers, leakage | defects nobody thought to assert (list grows with each audit) |
| V3 | Controlled-change check: change one thing on purpose (add the covariates the paper names; drop one; change seed or sample restriction) and confirm the result moves as predicted. Mandatory for every discrepancy: it assigns a root cause | tells "paper and code differ" apart from "our run is wrong" | |
| V4 | Second pipeline: different model family, blinded to the first result, works from the methods text and data only | independent implementation errors | failures both pipelines share (training-data bias, same underspecified text) |
| V5 | External: the original authors or a domain expert receive the exact spec, logs and numbers | everything the above miss, including tacit expertise | slow; cannot be forced |

Root-cause label for every discrepancy (taken from the ETH taxonomy): original-paper/code mismatch, missing data, extractor error, agent error, unknown. "Unknown" stays unknown until V3 resolves it.

## Claim ceilings (what the report may say)
The status caps the verbs. (A wording-check script was planned and never built; the writer applies the ceilings and the results auditor checks them.)
- **"Reproduced":** needs V0 + V1 + V2.
- **"Did not reproduce / discrepancy":** the wording is "number N in Table T did not match when running the shipped code at version X; likely cause: <root-cause label>". Needs V1 + V3. Never "error" or "wrong" about a named study unless V5 or V3 + V4 confirm it. A false discrepancy costs more than a false match, because it points at a named person.
- **Literature or evidence-synthesis claims:** a separate extractor checks claim-to-source grounding against the primary source; ceiling is tier C.
- **New analysis, causal or policy claims:** not produced autonomously in the first studies; if produced, tier D, labeled hypothesis.
- Every reported result carries its status line (level reached, independence of each level, root-cause label, "not reviewed by a human expert" where true).

## Confidence tiers (labels of what was done, not probabilities)
- A: V0-V2 passed with independent extraction, AND V4 or V5 agree, no applicable failure mode open
- B: V0-V2 passed, but one input or extraction step not independent
- C: partly checkable; V3-V5 missing; needs external check before use
- D: not checkable here; hypothesis only

Pilot 1, re-labelled under this ladder: V0 yes; V1 partial (same agent extracted both sides, published numbers not extracted twice, not blinded); V2 no (specs were frozen but contained no sanity assertions); V3 not recorded as run; V4 and V5 none. So the 11 matches are tier B at best, and the 4 discrepancies are tier C (a version mismatch was documented, which is a root-cause label, but the results file does not say that a run with the paper's specification confirmed it). The earlier worry that a copying error "would pass the verifier" is mostly backwards: independent random slips make matches break, not appear. The real risks are anchoring (agreement made too easy) and slips that create false discrepancies; V1 as written addresses both.

## Verifier validation (replaces the earlier tier-calibration loop)
Question to answer before trusting the pipeline at scale: how often does it miss a planted defect? Ground truth is free because we plant the defect.
1. Plant known defects in already-run pilot material by script: (a) transcription class on extracted numbers (digit swap, decimal shift, sign flip, wrong row); (b) convention class in the analysis code (dropped covariate, flipped coding, changed sample restriction, wrong merge key). Record which ladder level catches each.
2. Report catch rate per level with an interval. Zero misses in $n$ planted defects bounds the miss rate at about $1-0.05^{1/n}$ (95%, one-sided): 18% for $n=15$, 9.5% for $n=30$, 4.9% for $n=60$. For a catch rate near 90% with a half-width of 10 points about 35 defects are needed.
3. Caveat: we plant the defects we can imagine, and the NeurIPS abstract above shows the same circularity. Treat the catch rate as an upper bound on real-world performance and add every real miss to the planted set.
4. Where possible also score the pipeline against a benchmark with human-verified labels (ReplicatorBench has human-verified replicable and non-replicable claims, Feb 2026; applicability to pure reproduction not checked).
5. Add the three-model test from arXiv:2611.17052 as a reminder: re-run step 1 whenever the model behind the verifier or critic changes.

## Procedure (per reproduction claim)
1. Claim type: reproduction of a number / data extraction / literature synthesis / new analysis / causal or policy claim.
2. Required ladder level for the wording the claim needs (ceilings above).
3. Which known failure modes apply (copying errors, version mismatch between paper and code, anchoring, selection after seeing results, source summarized second-hand, tacit domain judgment needed)?
4. Run V0-V2 from the frozen spec; V3 for every discrepancy; V4 by default for discrepancies; queue V5.
5. Write the status line next to the result; the script checks the wording against it.
6. Log every outcome (including later external replies) in `runs/` for the validation loop.

