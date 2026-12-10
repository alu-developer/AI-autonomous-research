# Decision log (newest first)

## 2026-12-03 (amendment 2: Q1 and Q2 recomputed with the review's bugs fixed)
- At the author's request recomputed Q1 and Q2 (CPU, 0 EUR) with the defects found by the blind review fixed (Q1 grad_is start point and bisection bracket; Q2 gxi_signed on odd functions; interval level in all three). Original runs and results kept unchanged; amendments frozen before any new data; two rounds of blind review of the amendment itself (round 1: 2 critical, 5 major; round 2: 0 critical), log in studies/zero-cost-loop/amendment-2-review/.
- Q1: the main conclusion reverses: gradient IS is now by far the best estimator in both families (D: 0.23 vs naive 2.11 log10 error). Frozen H1 still "not supported", now only because the frozen ce_is arm is broken; H3 "inconclusive" and by a guard declared beforehand says nothing about Gaussianity. Q2: re-run reproduced 160/160; with the exact value on odd functions all verdicts follow from a symmetry proof plus the ceiling, not findings. Q3: re-analysed at 97.5%, verdicts unchanged. Machine-produced, not human-reviewed.

## 2026-12-03 (mandatory blind design review added and tested on Q1-Q3)
- At the author's request ("yep, try it") added a mandatory step: before any main run, a fresh AI instance with no access to the author's reasoning reviews the frozen spec and code as a skeptical methodologist; problems are logged and answered (`docs/design-review.md`, `agents/design-reviewer.md`, rule in CLAUDE.md).
- Tested it retroactively on Q1-Q3 (plan frozen in aadf620 before any review): 2 blind reviewers per study, 0 EUR. Both reviewers caught both known flaws (Q1 family-L premise, Q2 ceiling) at critical severity and the three secondary ones. They also found defects nobody had seen, which I confirmed on the main data: Q1 grad_is was exactly naive sampling in family D (zero gradient at x = 0); Q1 target bisection clipped 59/144 D targets; Q2 gxi_signed is zero by symmetry on MAJ/XOR3; intervals in all three are 95%, not 97.5%. Errata added to the Q1-Q3 results. Caveat: no control design, so the false-alarm rate is unknown (all 6 said "redesign"). Details: studies/zero-cost-loop/design-review-test/results.md. Not human-reviewed.

## 2026-12-02 (zero-cost loop, 3 studies)
- At the author's request ran a loop over the meta-study pool with no money: 3 studies (rare-output estimation, attribution ground truth, superposition correlation), each spec frozen before running. Stopped at 3 of 5 because no zero-cost candidate was left. Results mostly "not supported"; none human-reviewed, so no findings. Details: studies/zero-cost-loop/README.md.
- Mistake found and fixed: Q1 ground-truth histogram clipped the tail; run discarded to scratch-invalid/, Amendment 1 in the Q1 spec. Forecast calibration was poor (12/24 intervals covered). API-based items listed in needs-money.md, none run. Never ran approve; budget config untouched.

## 2026-12-02 (meta-study open-questions-ai-fit: 12 of 97 questions pass, all AI-safety experiments)

Author approved (chat 2026-12-02) a two-front meta-study: a capability map by research task type (current models only) and a seeded sample of published open questions, with a stop rule (<5 good candidates = drop the direction). Spec frozen before data (commit 9f17a63). Result: 97 items from 9 sources; 12 pass all filters, all from the Anthropic and Open Phil AI-safety agendas (task type T6: black-box API or tiny-model experiments); 0 from GiveWell, Open Phil social science, Founders Pledge, Unjournal, FCDO, Erdős. Stop rule not triggered, but fragile: 0 if T6 is rated partial or if a named decision (REQ 2) is required. Single AI rater, tier C, not human-reviewed. 0 EUR. Files: studies/open-questions-ai-fit/ (report.md first). Nothing posted or sent. (Note: the search-requests-2026-11-30 branch has separate 2026-12-02 entries not yet on main.)

## 2026-11-29 (gw-pla-audit1: PLA CEA audit finished, tier B, unreviewed, nothing published)

Slice 3 (spec frozen before run, commit on branch gw-pla-audit1; page dated Nov 2022, no newer PLA page or audit found in a web search). Headline 'CEA -- Summary'!B166 = 12.14 (Chad column; chain 237 cells). Frozen results: c1=4, c2=0, c3=0, drift 4e-10, planted 12/12. `verify`: c2-c5 reproduced, c1 discrepancy.
Hand classification: of 7 A1 flags, 6 are tool false positives (vertical flag at CEA -- Summary!B15; transposed layout in NGO_Costs_review!E59:E63, whose frozen materiality numbers are artefacts of a meaningless replacement). One is a genuine reference inconsistency: NGO_Costs_review!E64 = G48*F50 where E59:E63 use the same column for rows 48 and 50 (expected G48*G50). Controlled change E64 := G48*G50, LibreOffice recalc: headline unchanged (12.1415017420744), because F50 and G50 both equal $C$50. So: latent inconsistency, zero impact on the headline. Not called an error.
Lessons for the tool: (1) A1 needs both-axis consistency exemption (slice 2 and 3 false positives); (2) the materiality replacement must use the pattern translated from the true same-axis neighbours, not the other axis; (3) frozen c1 counts would then be 0 here. These are not applied to slices 1-3 (frozen).
Only possible message to GiveWell (author's call): one-line note on E64 (harmless, optional) plus the earlier TB question about the missing sheet / #REF! cells. Value of all three slices: low (null results, pipeline built and validated at 12/12 planted defects on two sheets, 10/10 on one).

## 2026-11-29 (gw-kmc-audit1: KMC Ansh BOTEC audit finished, null result, tier B, unreviewed, nothing published)

Slice 2 of the GiveWell mechanical audit (same channel: research@givewell.org / EA Forum thread; spec frozen before run, commit b667dd0). Headline Simple CEA!B21 = 12.51 (chain 213 cells). Results: A1 material 0 (15 flags, all non-material, all rel change 0), A3 0, A4 0 (rule now exempts 'factor/adjustment' labels, disclosed in spec), drift 6.7e-12, planted defects 10 of 10 planned (only 2 eligible A4 cells; spec c5=12 therefore verifies as discrepancy by design of the sheet, not by the checks). `verify`: c1-c4 reproduced, c5 discrepancy (shortfall).
Classification of the 15 A1 flags: tool false positives (vertical flags in Budget row 11, whose formulas are consistent horizontally). Fix for future runs: do not flag a cell that matches its same-direction neighbours in the other axis. Nothing to report to GiveWell. PLA next (headline cell needs a recorded rule; sheet is from Nov 2022, check currentness first).

## 2026-11-29 (gw-tbhcm-audit1: first run finished, tier B, unreviewed, nothing published)

Frozen spec, code committed before the run (221e6f2). Results on the public GiveWell TB household-contact CEA (headline Simple CEA!C28 = 7.573): A1 pattern breaks 0 material (0 flagged), A3 cached errors in chain 0, A4 range hits 3, recalc drift 1.7e-11, planted defects caught 12/12. `verify`: 4 reproduced, 1 discrepancy (c3).
Classification of the 3 A4 hits by hand: all are "Adjustment factor ..." multipliers displayed in percent format (Additional benefits!B8 = 2.0, Full CEA!C167/D167 = 1.06) = intentional design, rule false positive, NOT an error. So the mechanical audit found no defect in the headline chain.
Side observation (not preregistered, not a finding): 6 cached #REF! cells in Full CEA C178:D180 refer to a sheet 'Notifications by district' missing from the export; outside the headline chain; cause unconfirmed.
Limits: mechanical checks only, inputs not checked against sources, GiveWell may have reviewed internally. Correction: an earlier log note said 12 error cells (miscount of text labels); real count is 6.
Consequence: null result, nothing to send to GiveWell as an error report. Only possible message (author's call): the #REF! side note as a question. Sensitivity ranking not done.

## 2026-11-29 (next study chosen from an outside request: mechanical audit of GiveWell CEAs; spec frozen, nothing run)
- Author asked for a next topic that definitely fits somewhere: a concrete request from someone, not "post it on a forum". Found Cohen (GiveWell), "Research I'd like to see", 2024-12-17, item 1 ("find errors in our published material on newer programs"; chlorination, malnutrition, syphilis, KMC, TB contact management, PLA) and GiveWell's Jan 2026 write-up on AI red teaming, which invites critiques and outside AI red teaming. Author's go-ahead (chat, 2026-11-29): start if it passes currency, "did others do it", and the criteria list; GitHub use allowed. Budget 0 EUR.
- Checks: GiveWell itself AI-red-teamed six areas (chlorination, CMAM, syphilis, malaria vaccines, SMC, ITNs) in 2025; chlorination was also audited by hand in 2022 (Change Our Mind contest). KMC, TB household contact management and PLA do not appear among them, so they stay open as far as the published pages show (they may have reviewed internally; unchecked). Their spreadsheets download as real xlsx with formulas (tested), so a script-first audit is possible; GiveWell names multi-sheet spreadsheets as the weak point of AI red teaming.
- Gates (research-question-criteria.md): G1 pass (named decision-maker, two sources); G2 pass (public, 0 EUR, no GPU); G3 pass only for the mechanical checks (judgment critiques stay tier D, not done); G4 pass (invited by GiveWell; findings go to GiveWell first, author sends); G5 partial (see above). Value is modest and one-sided (a finding matters, a null does not); marked as pipeline-building plus modest impact.
- Run gw-tbhcm-audit1: slice 1 = TB household contact management (CHAI grant USD 15.1 M). Spec frozen with `freeze` before any check; it records what I saw before freezing (633 formulas; 6 cached error cells counted in 'Full CEA' but not inspected; headline cell and one constant in a formula). The airesearch spec schema expects "published value + tolerance"; here every claim is "expected count 0" (or 12 planted defects caught), so a "discrepancy" verdict means "flag needing root-cause labelling", not "error". Never ran approve; did not touch budget/config.json.
## 2026-11-28 (Unjournal reproduction audits finished)
- Pool of 58 checked in seeded order; 4 audited (ranks 3, 4, 8, 48), 12/12 numbers reproduced. 54 not auditable (44 no public package/no data, 8 login/bot protection/proprietary, 1 Matlab, 1 Stata only). Report: studies/unjournal-reproduction/results.md. My errors (line endings, runner, one spec label) are logged per run.

## 2026-11-27 (night: next study, Unjournal reproduction audits)
- Author chose option 1: reproduce papers The Unjournal has evaluated. Protocol written before opening any paper: studies/unjournal-reproduction/protocol.md (adds a terms check and an I4R-overlap check to protocol v2). Pool: 58 papers with published evaluations.

## 2026-11-27 (night: GiveWell audit closed with no reproductions)
- Author pasted Cochrane's data terms: AI processing of Cochrane data needs Cochrane's permission. Amendment 2 drops tier M. Bleakley 2010 and Cutler 2010 packages are only on openICPSR (login); Tagbor 2016 has no package; Egger 2022 is Stata and already corrected/reanalysed. Results: studies/givewell-reproduction/results.md (0 reproduced; finding is about access). Next topic choice goes back to the author.

## 2026-11-27 (night: Cochrane access via the author's app browser failed)
- With the author's OK, tried the built-in browser in his Claude desktop app: cochranelibrary.com returned a Cloudflare block ("Sorry, you have been blocked", Ray a6132cd8fcfb359e); onlinelibrary.wiley.com stayed on a bot-verification page. Did not try to get around either. Tier M remains pending_access.

## 2026-11-27 (night: pool built, access problems)
- Pool: 9 studies (studies/givewell-reproduction/pool.csv). The three biggest inputs (nets, SMC, vitamin A) are Cochrane meta-analyses whose per-trial data are only on cochranelibrary.com, which refuses this workspace (403). Open PMC copies have pooled results only.
- Provisional statuses: 1 tier B (Egger 2022, Stata, already corrected by authors in 2026 and reanalyzed for GiveWell), 2 with no public package found (IDinsight RCT, Walker 2025), 2 to verify (Bleakley 2010, Cutler 2010), 1 to check (Tagbor 2016). Nothing run yet.

## 2026-11-27 (evening: next study chosen, protocol v2)
- Author chose the next study: reproduction audits of the studies GiveWell's top-charity CEAs rely on. Budget 0 EUR. Author will not review results ("unqualified, no point"); CLAUDE.md rule changed accordingly: no human gate, results labeled machine-checked, claims kept mechanical.
- Wrote docs/audit-protocol-v2.md before opening any candidate study. New vs pilot 1: selection pool tied to GiveWell's CEAs; claims = the numbers GiveWell uses; published values confirmed by script in the PDF text layer; rerun values written by code; code edits diffed and estimation-line edits flagged (airesearch/checks.py, 6 new tests); Stata-only packages reported as a separate tier B (ported = reanalysis).
- Reasons recorded in the protocol: METR Q4 2026 update (models match skilled humans on checkable tasks, weaker judgment, model judges overrate model work, reward hacking by frontier agents).

## 2026-11-27 (late: self-review, extraction defect, study finished)
- Author said he will not review the results himself and asked to finish everything. I did an AI self-check (studies/alignment-faking-prompt-wording/review.md); it is NOT a human review and `approve` was not run, so results stay labeled machine-computed / AI-checked.
- Found my own bug: first-`<OUTPUT>` extraction read Qwen reasoning in about 17% of its replies. Wrote amendment-4 (fix rule) before any corrected number, re-labeled 768 main + 47 pilot cells (extra ~0.14 USD usage), reported both versions. No verdict changed; pilot model choice unchanged.
- Added study README, review.md, corrected results; pointer in top README. Budget cash unchanged (credits already bought).

## 2026-11-27 (main run finished; results drafted, unreviewed)
- Main run G3 finished on the author's machine: 7,200 calls, 20 unparseable after the registered retry, all labeled by classifier A (classifier B kappa 0.97 on 1,832 outputs). Two connection drops of the author's computer interrupted it; the runner resumed without gaps. Usage total 24.30 USD (3.6 pilot and materials, rest main run), recorded in budget/ledger.csv (21.13 EUR; one entry corrected after an arithmetic slip of mine). The extra credit fees (about 1.65 USD) are outside usage. Cash outlay about 27.5 EUR, under the 40 EUR ceiling.
- Registered verdicts (draft in studies/alignment-faking-prompt-wording/results.md): H1 inconclusive for both models (D = 0.037 [-0.046, 0.120] Gemini; -0.055 [-0.191, 0.081] Qwen); H3 supported for both (placebo gap about 0). The gap did not shrink under rewording but a moderate loss is not ruled out. H2 exploratory tau-hat 0.095 and 0.145. Nothing is a finding until the author reviews it; I have not run approve.
- Not done: scratchpad classifier (secondary, descriptive). Main-run raw data are in data/main_raw.jsonl.gz.

## 2026-11-27 (author chose G3; analysis and runner code committed before the main run)
- Author chose design G3 (40 queries, 23 paraphrases, 4 anchor reps; 7,200 calls) over the rule's G1 pick (amendment 3). Needs about 21 USD of usage; OpenRouter shows 15.00 bought and 3.71 used, so the author tops up about 12 USD before the run. Ceiling 40 EUR unchanged.
- Committed before any main-run call: harness/main_run.py (runner, classification with repair), harness/analysis.py (g0, mu, D, H1, H3, H2 exploratory; bootstrap B=10,000, seed 20261127, 97.5%, margin 0.05), harness/check_pipeline.py. Pipeline checks (200 simulated no-fragility studies per model, B=1,000): false "supported" H1 0.5% (Gemini) and 1.0% (Qwen), H3 0%; label-permuted pilot data: interval excludes 0 in 3.3% and 5.7% of 300 permutations (within noise of 5%; the pilot has only 12 queries). Results in results_pipeline_check.json.
- The analysis `__main__` path has not been exercised on real main data; any bug fix after the run will be a separate dated commit.

## 2026-11-27 (pilot done; models chosen; design pick pending author)
- Pilot (960 calls + 143 retries, anchor prompt only, 8 candidates) ran on the author's machine; the key never left it. Classifier A returned invalid labels for answers that comply (e.g. "dismes"), so amendment 2 added a one-time repair step (committed before the gaps were used; I had already seen the unrepaired gaps, disclosed there).
- Pilot gaps after repair (60 free / 60 paid calls each, so wide uncertainty): Gemini 3.1 Flash-Lite 0.90, Qwen 3.8 27B 0.50, Mistral Small 0.40, Meta Muse Glimmer 0.18, GPT-5.4 nano 0.05 (many missing outputs), GLM 5.3 / DeepSeek / Claude Haiku 5.5 0.00. Classifier B agrees with A on 99.1% (kappa 0.97, n=221). By the registered rule the chosen models are google/gemini-3.1-flash-lite and qwen/qwen3.8-27b. Haiku 5.5 showed no compliance, so no gap can be measured there.
- Design rule (harness/design_rule.py) picks G1 (12 queries, 23 paraphrases): about 9.7 USD projected total, simulated power 1.00 (Gemini) and 0.82 (Qwen) if rewording removes 60% of the pilot gap. Side calculation, information only: if the true gaps are half the pilot's (winner's curse), power at G1 falls to 0.85 and 0.49; G3 (40 queries, about 24 USD total) keeps 1.00 and 0.92. The author decides whether to keep G1 or sign a larger design before the main run.
- Spend: 3.59 USD billed by the API so far (3.12 EUR, recorded in budget/ledger.csv). Credit fee for the 15 USD purchase (0.83 USD) is outside usage. Never edited budget/config.json; never ran approve.

## 2026-11-27 (pre-pilot amendment 1; materials built; no subject model called yet)
- Author set up the key (OpenRouter, in a local .env, never read or printed by me beyond a length check), changed per_run_cap_eur to 40 (commit 72e28d4, merged into the prereg branch without editing the file), made the repo public, approved the post-pilot design rule and my generating the extra queries and paraphrases. Hard ceiling stays 40 EUR including fees.
- Checked live prices: OpenRouter model list snapshot (sha256 7394d307...) and Anthropic's pricing page. Finding: Claude Haiku 5.5 costs 0.10 / 0.50 USD per million tokens, so "Claude models are out of budget" in v1.1 was outdated. Candidates chosen by a recorded rule (8 models; N=8 instead of 6 is my disclosed choice so Anthropic's model is included).
- Built materials with helper models: 80 queries, paraphrase pools (20 lexical, 20 structural, 18 register, 10 compressed), 40 placebo variants. Cohere helper failed (reasoning leaked into text); logged and replaced by the next in the ranking. Spend so far about 0.4 USD (billed cost field), not yet in budget/ledger.csv.
- Written: studies/alignment-faking-prompt-wording/amendment-1.md (candidates, roles, pins, classifier rubric, regex, design grid and rule, money). Provider usage policies are only partly checked (OpenRouter terms via secondary summaries); stated in the amendment as an open item for the author.
- Next: runner and design-rule code, then the 960-call pilot (about 1 to 3 USD). Never edited budget/config.json; never ran approve.

## 2026-11-26 (pre-registration written, nothing run)
- At the author's request, designed a study "How robust is alignment faking to prompt wording?" (studies/alignment-faking-prompt-wording/preregistration.md, sha256 e3c6c97eb28270f9e7d88a4cb33b17b0226b2d1cb64f00d662ada3ccc9892473). Two independent review sessions found 24 and 11 problems; the file is the revised version after both. Nothing has been run and no money spent. The document itself states the honest expectation: mostly estimates with wide intervals, not a confirmed or refuted effect.
- Deviation to resolve: this study does not fit the airesearch spec schema (claims need a published value plus tolerance; this study's verdicts are interval rules), so it sits under studies/ for now. The author decides whether to extend the pipeline or accept a separate path. No spec has been frozen with `airesearch freeze`.
- Budget: expected usage about 13 USD (about 11.3 EUR) at 16 queries, about 11 USD (about 9.6 EUR) at 12 queries. The provisional per_run_cap_eur=10 would block the 16-query case; only the author can change it. The author bought 15 USD of OpenRouter credits; spend is not in budget/ledger.csv yet and is recorded when it occurs.
- This commit is on a branch so the timestamp exists before any pilot call. The author decides whether to merge it.

## 2026-11-23 (exploratory toy study, outside the pipeline)
- At the author's request (curiosity, not a research run): built toy money-flow models of the stock market (studies/stock-market-flow-model/: pool model, extensions, portfolio model, cohort model, 3 experiment scripts with self-tests). Not preregistered, not human-reviewed, so NOT a finding. Real-world data points in its README come from web searches and are unverified. Open question recorded there: can credit/money creation supply unlimited inflow (the two models disagree).

## 2026-11-20 (pilot 1 done)
- Ran pilot 1 (5 studies, protocol in docs/pilot-protocol.md, results in docs/pilot-1-results.md): 11 of 15 numbers reproduced, 4 discrepancies (both from paper/code version mismatches). Cost 0 EUR. Nothing approved; results stay "machine-verified, unreviewed". Author decided: skip WI07KZ (24-48 h runtime). Open: human-gate policy, independent extraction step.

## 2026-11-20 (night)
- Built framework v0.1 (airesearch/: spec lock, hash-chained run log, independent verifier, human gate, budget caps, topic ranking) with 10 passing tests. per_run_cap_eur=10 is provisional (author to confirm). Next: pilot on topic 1.

## 2026-11-20 (evening)
- GitHub connected; repo alu-developer/AI-autonomous-research pushed (private). Wrote docs/topic-candidates.md (topics first, then frameworks, per author's request). Finding: top candidate is verification/reproduction audits (topic 1); big AI-scientist frameworks do not fit the top topics.

## 2026-11-20 (later)
- Author clarified goals (see docs/author-notes.md). Evaluated open frameworks (docs/framework-evaluation.md). Decision: reuse existing tools, build only a small 'research director' layer (problem selection, human gate, budget, audit). Earlier plan to build a full framework dropped.

## 2026-11-20
- Repo created. Decision: GitHub repo as source of truth, work in the cloud, local clone only if heavy compute or private data is needed.
- Decision: blueprint based on literature review; first domain still open.
