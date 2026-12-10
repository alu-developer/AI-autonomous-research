# Criteria for choosing research questions (2026-11-27)

Replaces the "Method" paragraph of `topic-candidates.md`. That file ranks broad topics with importance / neglectedness / tractability plus two project filters, using Claude's rough judgment. This file defines how a concrete QUESTION is chosen. Author decides the final choice and the budget (see `author-notes.md`). The steps every study follows are in `rules.md`; reproduction-specific verification levels V0-V5 are in `reproduction-appendix.md`.

Provenance: the CHNRI and value-of-information material below was read from search snippets and abstracts, not full texts. Scores in section 8 are Claude's judgment from `topic-candidates.md` alone and need checking.

## 1. What was wrong with the old method
1. It ranks topics, not questions. Burden-based ranking finds neglected areas but does not say which study inside an area is worth doing; this is the standard criticism that motivated value-of-information (VOI) methods in health research (Minelli and Baio, PLOS Medicine 2015).
2. No link to a decision. A topic can be important and still produce nothing anyone acts on. The old table had no column asking who would do what differently.
3. Scores were unanchored judgments with no sources and no ranges.
4. Problem choice is the least independently checked step in current AI-scientist systems (survey of 24 systems, arXiv:2608.05179, Jun 2026), and a May 2026 position paper (arXiv:2605.08956, cited in `framework-evaluation.md`, not re-read here) argues that AI drifts towards what is easy to measure and that different models propose strongly similar hypotheses. So an AI ranking its own favorite questions is the weakest link, and "ask several models" does not fix it.

## 2. What established methods contribute
- **CHNRI method (health research priority setting, since 2007):** five standard criteria: answerability, effectiveness of the resulting intervention, deliverability (affordability, sustainability), maximum potential to reduce burden, and effect on equity. Many scorers score every candidate question on each criterion, with explicit thresholds and weights. A review of the first 50 applications found that more than two thirds of exercises by 2016 had modified the standard criteria to fit the context; another study found that more than 75% of exercises skipped the stakeholder step. Its authors criticize a long history of rewarding new and original ideas with little attention to whether they help reduce disease burden. A 2025 paper describes AI language models now serving as partners in all steps.
- **Value of information:** a decision-theoretic way to value a study by how much it reduces uncertainty about a specific decision. A 2024 "rapid VOI" heuristic estimates it from numbers usually in a funding application.
- **What we take:** the path from knowledge to impact (CHNRI), the decision link and the question "would this answer change the choice" (VOI), explicit criteria with sources, and an outside view on stakes. What we cannot copy: expert panels and stakeholder consultation at scale. We substitute published demand (section 4, gate G1).

## 3. The decision sentence (written first, for every candidate)
> If the answer is X, <named decision-maker> would do A; if it is Y, they would do B.

- Name a real decision-maker and a real decision, with a source that shows the decision exists (a funding recommendation, a published list of open questions, a policy under review).
- If A and B are the same action, the question has no decision value. Drop it or relabel it "pipeline test".
- If only one branch triggers action (for example "mismatch found: flag it; reproduces: nothing changes"), say so, because the value then rests on that branch's probability.

## 4. Hard gates (pass/fail; any fail removes the question)
| Gate | Test |
|---|---|
| G1 Decision link | Decision sentence exists with a named decision-maker and a source. A candidate taken from a decision-maker's own published wish list is the cheapest outside signal of demand we have, but it still needs the decision sentence. **Relaxed by the author (2026-12-02, see below):** a named body with a stated concern, or an item on a named organisation's published research list ("REQ 1"), may replace a named decision |
| G2 Doable here | Public data and code only; no lab, no human subjects, no private data, no GPU; fits the budget (author's ceiling is about 50 EUR/month) and a stated time limit |
| G3 Checkable | The result has a pre-specified form and at least V0-V2 (see blueprint) can be run without the agent's own judgment, or an external check (V5) is arranged. Otherwise the output can only be tier D |
| G4 Harm | No dual-use or information-hazard content; no targeting of private individuals; findings about named studies or people follow the disclosure rule in the blueprint; autonomous AI-safety self-improvement work stays human-led |
| G5 Not already answered | A literature search finds no recent answer to this exact question. For AI topics, only current evidence counts (source rule) |

### G1 as applied since 2026-12-02 (author decision)
The author said "you can relax the rule" (LOG, 2026-12-02). In practice every candidate since then passes G1 only at REQ 1: it is listed as wanted by a named organisation or in papers' future work, but no organisation states a decision that depends on the answer (REQ 2). Two consequences, written here so the rule and the practice match:
- Such a candidate is allowed, but its write-up says "REQ 1: listed as wanted, no named decision" and its impact label defaults to "pipeline-building / indirect value" unless a decision sentence with a source exists.
- The meta-study's sensitivity result stays in view: under REQ 2 no candidate found so far passes.

## 5. Scoring (only for questions that pass all gates)
Estimate each factor as a range (low-high) with a source, or mark it "guess". Rank by the product of the midpoints, but look at the ranges:

value ≈ S × p_flip × p_answer × p_trust × c_counter × p_reach

| Factor | Meaning | Anchors |
|---|---|---|
| S stakes | size of the decision in a common unit (money allocated, people affected, DALYs) | cite the number and where it comes from |
| p_flip | probability the answer changes the decision | high only if the quantity sits near a decision threshold; "interesting" is not a reason |
| p_answer | probability we produce a usable answer with our tools and budget | the pilot or a first slice is the evidence; without one, call it a guess |
| p_trust | probability the answer reaches the verification level its wording needs | from measured planted-defect catch rates once they exist (blueprint) |
| c_counter | would it be done anyway, by whom, how soon (1 = nobody will, 0 = already underway) | name the actors found |
| p_reach | probability the result reaches the decision-maker in usable form | a named channel (contact, forum, report series) |

Notes:
- Equity (CHNRI) and downside size are reported next to the score, not multiplied in; equity is a tiebreaker.
- The product orders candidates. It is not a forecast. If the top two swap places anywhere inside the stated ranges, say so and give the choice to the author with the one thing that would settle it.

## 6. Question formulation checklist (before the spec is frozen)
- Specific: population or sample, quantity or outcome, version or time frame.
- Resolution rule fixed in advance: what counts as match, mismatch, supported, unsupported; tolerances; what happens in between.
- Scope fits the budget; kill criteria written (stop when spend passes X, or the required data is missing by day Y).
- Pre-mortem: one sentence on the most likely way this fails.
- Verification target: the ladder level the intended wording needs, and who or what supplies it.
- Branch test: both answers lead to different action, or the one-sided case is stated.

## 7. Controls against AI bias in the ranking
1. **Measurability flag.** For each top candidate, state why it ranks high apart from being easy to check. If the only reason is checkability, label it "pipeline-building", not "impact".
2. **Diversity from sources, not from more models.** Collect candidates from external agendas and wish lists (GiveWell open questions, Open Philanthropy and CGD reports, listed in `topic-candidates.md`), not only from model brainstorming.
3. **Sources or "guess".** Every factor carries a link or the word guess; guesses are listed separately at the top of the proposal.
4. **Slice first.** Before committing the budget to a question, run its smallest slice (one or two items) to test p_answer and p_trust.
5. **Author gate.** The author sees the top three with cost, main risk, and what would change the ranking, and chooses.
6. **Outcome log.** After each study add an entry to `outcome-log.md`: who should read it, where it went, actual cost, checks reached, and later whether the answer changed anything. These records are the only data that can later calibrate p_flip, p_answer and p_trust; until there are enough, treat the factors as guesses.

## 8. First application to the current topic list (topic level only; judgment from `topic-candidates.md`, not rechecked)
| # | Topic | G1 decision link | G2 doable | G3 checkable | G4 harm | G5 new | Result |
|---|---|---|---|---|---|---|---|
| 1 | Reproduction audits for studies behind funding decisions | likely (GiveWell, assumed; the exact decisions must be named) | yes (pilot cost 0 EUR) | yes (V0-V2, V3 for mismatches) | yes if disclosure rule is followed | partly (general AI reproduction work exists; this study set is specific) | passes; rewrite as a question (below) |
| 2 | Evidence gaps in cost-effectiveness analyses | strong (published open questions) | partly | weak (judgment-heavy) | yes | likely | conditional: passes G3 only if the question is narrowed to checkable sub-claims or V5 is arranged |
| 3 | Importance and neglectedness maps for R&D targets | strong (funders) | yes | partly (data recomputable, value weights are not) | yes | partly | candidate; keep value judgments explicit and separate from recomputation |
| 4 | Childhood lead sources | strong | no: key evidence is field measurement | partly | yes | open | fails G2 as an AI-only project |
| 5 | AMR burden with sparse data | medium | partly | weak | yes | open | fails G3 |
| 6 | Global priorities research | unclear | partly | no | yes | open | fails G1 and G3 |
| 7 | Math and algorithm discovery | none | yes | yes | yes | open | pipeline test only, not impact |
| 8 | AI safety research by AI | strong | unclear | no | fails for autonomous work | open | human-led only |

### Topic 1 rewritten as a question
"Among the studies whose estimates most affect <a named GiveWell funding recommendation>, for how many does the headline estimate reproduce from the shipped code and data, and for those that do not, is the cause material to the recommendation?"
Two changes this forces:
- Choose studies by influence, not by pool and seed. Rank candidate studies by how much the recommendation's cost-effectiveness changes if that study's key estimate changes (sensitivity of the model), among those with a public replication package. Pilot 1 picked studies from a pool by seed; that tested the pipeline, not the value.
- Expect modest p_flip. In pilot 1 both discrepancies were paper-versus-code version mismatches rather than headline errors, and 11 of 15 numbers matched (95% interval of the match share 48-89% on 15 numbers, so this is weak evidence either way). The decision value of an audit therefore comes mostly from the rare study where the mismatch is material, plus the option value of a verified pipeline. Rating its importance "medium, uncertain" is more honest than "medium-high".

## 9. Procedure
1. Collect 10-20 candidate questions, mostly from external agendas (section 7, item 2).
2. Write each decision sentence; drop candidates without one.
3. Apply gates G1-G5; record the reason for each drop.
4. Score the survivors with ranges and sources; run the measurability flag and the rank-stability check.
5. Slice test for the top three if cheap.
6. Present the top three to the author; author picks and sets the budget.
7. Freeze the question spec (resolution rule, kill criteria, verification target) in the repo before any run.
8. After the study, write the outcome-log entry.

## 10. Open items
- Name the actual GiveWell decisions and models that cite candidate studies, and check which studies ship replication packages.
- Check the dates of the external agendas listed in `topic-candidates.md` (non-AI facts are exempt from the source rule, but their dates should be visible).
- Read the CHNRI and VOI primary papers in full before adopting thresholds or weights; this file uses their structure, not their numbers.

## Sources
- CHNRI standard criteria and history: https://pmc.ncbi.nlm.nih.gov/articles/PMC4938380 ; guidelines https://pmc.ncbi.nlm.nih.gov/articles/PMC2621022 ; original method https://pmc.ncbi.nlm.nih.gov/articles/PMC2443616 ; first 50 applications https://pmc.ncbi.nlm.nih.gov/articles/PMC5481891 ; stakeholders https://pmc.ncbi.nlm.nih.gov/articles/PMC6445564 ; AI as partner (2025) https://jogh.org/2025/jogh-15-01006
- Value of information: Minelli and Baio 2015 https://pmc.ncbi.nlm.nih.gov/articles/PMC4587808 ; barriers to adoption (Andronis et al.) https://research.birmingham.ac.uk/files/21426787/Andronis_Expert_Review_accepted.pdf ; rapid VOI 2024 https://eprints.whiterose.ac.uk/id/eprint/212863
- AI systems and problem choice: survey https://arxiv.org/pdf/2608.05179 ; position paper https://arxiv.org/abs/2605.08956 (as cited in `framework-evaluation.md`)
