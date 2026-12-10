# Are there open questions that are checkable, important, and best done by AI? (meta-study, 2026-12-02)

**Status:** machine-computed funnel (`python funnel.py`), single AI rater, not human-reviewed. Reliability of this study itself: tier C (one rater, pages read through summarising fetches, sources chosen by me). Spec frozen before data: `spec.md` (commit 9f17a63). Deviations: `deviations.md`. Cost: 0 EUR.

## Answer in four sentences
1. By the frozen rule the direction survives: **12 of 97 sampled questions** pass every filter (stop rule needed 5).
2. All 12 come from **one cluster: AI-safety experiments that run on API models or tiny CPU models** (Anthropic's and Open Philanthropy's 2025 agendas). Zero come from global health, development, economics, UK policy, or Erdős problems.
3. The result is **fragile**: it disappears if ML-experiment work (T6) is rated "partial" instead of "near", or if a candidate must have a named organisation that needs the answer for a stated decision (REQ 2). None of the 97 items has that.
4. So the earlier searches were not unlucky. Checkable + important + AI-at-expert-level is close to empty in the global-health and policy agendas, for a structural reason (below), and the overlap that exists is narrow and crowded.

## Funnel (97 items, 9 sources)
| Filter (frozen) | Items left |
|---|---|
| sampled | 97 |
| checkable (CHK >= 2) | 54 |
| doable here: public data, no GPU/lab/field/human subjects, ~20 EUR/month | 36 |
| important (IMP >= 2) | 19 |
| someone named asks (REQ >= 1) | 19 |
| harm gate | 18 |
| task type where current models are near or above expert | **12** |
| not already answered (G5) | **12** (all "partly": active 2025-26 literature in every direction) |

Per source (items -> good): GiveWell 12 -> 0; Open Phil social science 15 -> 0; Unjournal 3 -> 0; Founders Pledge 6 -> 0; FCDO 15 -> 0; Erdős 15 -> 0; future-work search 1 -> 0; Anthropic directions 15 -> 6; Open Phil technical AI safety 15 -> 6.

## Why the global-health and policy questions fail (the structural reason)
- **They are judgment questions.** GiveWell's open questions (which mortality estimate to trust, moral weights, indirect deaths) have no ground truth to check against; 9 of 12 fail checkability. FCDO and Founders Pledge items are broad agendas; all fail.
- **Where they are checkable, they need the task types AI is weakest at.** The checkable GiveWell/Open Phil items (systematic review of cause-specific vs all-cause effects, fractional-dose trials, Bloomberg tobacco synthetic control, IPA office openings, red-teaming cost-effectiveness models, reconciling cultivated-meat cost models) need literature synthesis (T3), new data analysis (T4) or model auditing (T10). Current models are measurably below experts there (`capability-map.md`: e.g. humans lead literature organisation by 13 pp; best spreadsheet agent 12% on debugging tasks; best AI review wins 23% of battles against expert drafts).
- **Where AI is strong and the answer is checkable, nobody needs the answer.** Erdős problems: Lean-checkable, real AI successes, no decision depends on them.
- Concrete, public, answerable requests get answered fast by funded teams (GiveWell itself, Epoch, IHME critics); what stays open is judgment, non-public data or field work. This matches the 2026-11-30 search log.

## Ranked target list (frozen rank: IMP, REQ, CHK, capability)
All 12 have IMP 2 (item on a named organisation's agenda, plausible decision link), REQ 1 (listed as wanted, no stated decision) and task type T6.

**Reliability label for all 12:** "Task type T6 (small ML/LLM experiments). Current models are near expert: above a human-built reference on engineering (Opus 5.5 + Claude Code, 1.25x; arXiv:2611.16591, Nov 2026), but drawing correct conclusions was only ~47% claim-F1 in the one study, on older models (FIRE-Bench). Our own checks: preregistration, frozen analysis code, two classifiers (kappa 0.96), as in `studies/alignment-faking-prompt-wording/`."

| Rank | Item | Checkability | Note |
|---|---|---|---|
| 1 (tie) | S4-16 Interpretability benchmark: tiny networks with known ground-truth algorithms | 3 | CPU-trainable; InterpBench (2024) exists, so must target a gap it leaves |
| 1 (tie) | S4-18 Estimating probabilities of rare bad outputs from internals, validated by brute-force sampling | 3 | Small models; follow-ups to Wu and Hilton (ICLR 2025) are few |
| 3-12 (tie) | S3-2.1 belief vs pleasing; S3-2.2 persona suite; S3-2.3 CoT faithfulness under monitoring; S3-3.1 paraphrasing before monitors; S3-4.2 debate; S3-5.2 inter-query defences; S4-01 are scheming cases role-play; S4-06 alignment faking; S4-08 LLM "psychology"; S4-09 evaluation awareness | 2 | Black-box API experiments, about 5-25 USD each at this project's prices |

Measurability flag (criteria doc section 7): ranks 1-2 are on top only because their checkability score is 3. That is the McNamara bias the project warned about. Their importance score is the same as the other ten.

## Sensitivity (not preregistered)
| Change | Good candidates |
|---|---|
| T6 rated partial | 0 |
| Require REQ 2 (named decision) | 0 |
| Rate T3, T4, T9, T10 as near (counterfactual: models improve) | 18 before G5; adds GiveWell red-teaming, the two systematic reviews, two causal analyses, cultivated-meat models |

The third row is the useful one for the future: the global-health questions become reachable when literature synthesis and new data analysis reach expert level. At current trends (`capability-map.md`), that is not yet the case.

## What this means for the project (my reading, not a finding)
1. **Stop searching global-health and policy agendas for AI-only checkable questions.** The sample says the overlap there is zero now, and why. Re-run this funnel when new evidence moves T3 or T4 to "near" (the spec and `funnel.py` make that a few hours of work).
2. **If you want to keep doing autonomous research now, the overlap is AI-safety experiments.** Three things favour it: (a) the work is the task type models do best; (b) results are checkable by construction; (c) the reach problem is smaller, because this field reads posts on the Alignment Forum / LessWrong and funders (Open Philanthropy's RFP) ask for exactly these projects. Two things count against it: every direction already has active 2025-26 work, so a small project adds modestly; and the project's harm rule keeps autonomous AI-safety work limited to evaluations, not self-improvement.
3. **The project already has a finished study inside this overlap** (`studies/alignment-faking-prompt-wording/`, item S4-06, about 10 USD). It has never been published anywhere a reader would see it. Posting it is the cheapest test of whether this route reaches anyone. That is your call; nothing was posted.
4. **On "unchecked work":** each candidate above carries a reliability label from current evidence. The weak point the labels expose is drawing conclusions (older evidence, ~47%), so a post should report preregistered numbers and keep interpretation short.

## Limits
- One rater (me) scored everything; no blinded second rater. Scores are judgments with reasons in `items.csv`.
- Sources lean towards EA and AI-safety agendas (my choice, stated before the data). Two of nine sources are AI-safety agendas, and all candidates came from them; a frame with more AI-safety lists would find more, a frame with none would find zero.
- Agenda items are research directions, not single questions, so "checkable" means "a preregistrable experiment exists in this direction", and G5 could only return "partly".
- Most pages were read through a fetch tool that summarises the part after ~40k characters; numbers from summaries are marked in `capability-map.md`.
- I am an AI model rating how well AI models do; I used published numbers for every level and wrote "unknown" where none exist.

## Files
`spec.md` (frozen), `capability-map.md` (Part 1), `items.csv` (Part 2 scores with reasons), `funnel.py` (applies the rule; run it to reproduce every count here), `deviations.md`.

## Sources (Part 2 frames)
GiveWell/Cohen https://forum.effectivealtruism.org/posts/2TcdiAFSTuS6jBvNL/research-i-d-like-to-see-1 ; Open Phil social science https://forum.effectivealtruism.org/posts/3Y7c7MXf3BzgruTWv/social-science-research-we-d-like-to-see-on-global-health ; Anthropic https://alignment.anthropic.com/2025/recommended-directions ; Open Phil TAIS https://coefficientgiving.org/tais-rfp-research-areas/ ; Erdős DB https://github.com/teorth/erdosproblems (problems.yaml sha256 765b2157...) ; Unjournal https://globalimpact.gitbook.io/the-unjournal-project-and-communication-space/pivotal-questions ; Founders Pledge https://www.founderspledge.com/research/questions-in-global-health-and-development-we-re-investigating-in-2026 ; FCDO https://www.gov.uk/government/publications/fcdo-areas-of-research-interest/fcdo-areas-of-research-interest-ari ; S9 CEUR https://ceur-ws.org/Vol-4293/paper29.pdf .
G5 checks (examples of active 2025-26 work per direction): arXiv 2604.28082, 2603.16928, 2605.15257, 2602.20628, 2603.01608, 2609.01611, 2506.10949, 2603.20276, 2506.02175, 2407.14494, 2410.13211, 2506.18032, 2602.18971.
