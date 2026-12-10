# Evaluation of open frameworks vs. the author's requirements (2026-11-20; currency audit 2026-11-27, two passes)

Requirements (see `author-notes.md`): the system picks high-impact problems itself; human decides topic + money only; ~50 EUR/month; no GPU; no server yet; results go to people who can act; avoid harm.

Provenance: based on search snippets and a few fetched pages. Licenses and cost figures marked "unverified" must be checked in the repo before use.

Source rule (author, 2026-11-27): for AI topics use only current studies (models from roughly the last 12 months); older evidence is dropped or labelled. Audit result for this file: the fit judgments below rest on requirements (GPU, closed platform, topic choice), which do not age quickly. The capability-type evidence (Kosmos figure, trust-problem audits, evolutionary-search value) was rechecked and is labelled below.

| System | What it is | Fit | Why |
|---|---|---|---|
| AI Scientist-v2 (Sakana) | End-to-end ML paper pipeline, tree search | Poor | Needs Linux + NVIDIA GPU + CUDA; domain is ML experiments; user must write a topic file (no autonomous problem choice); custom Responsible-AI-style license with AI-disclosure requirement; ~15-20 USD per run (author figure, 2025, unverified) |
| Karpathy autoresearch | 3-file loop: agent edits train.py, 5-min GPU run, keep/revert | Pattern yes, tool no | Brilliant minimal pattern (fixed evaluator, single editable file, program.md as human interface, git as tracker) but built for LLM training on a GPU |
| OpenEvolve / ShinkaEvolve / CodeEvolve | Open AlphaEvolve-style evolutionary coding | Good when a verifier exists, with a caveat | Cheap, CPU-friendly for math/algorithm tasks; needs a machine-checkable score. Licenses unverified. CodeEvolve (EMNLP 2026 Findings) claims to beat both under matched budgets. Caveat (2026): at matched token budgets the advantage depends on the model: on gpt-5-mini the advantage largely vanishes (mean ratio 1.07 at equal tokens), but evolution still won by about 14% on Claude Haiku 4.5 and about 30% on Gemini 2.5 Flash (arXiv:2610.23977, Oct 2026, full text read 2026-12-03; all three backbones are older than the source rule allows). Always run an equal-token plain-sampling baseline before trusting a search tool |
| Agent Laboratory (JHU/AMD) | LLM research-assistant pipeline | Maybe as reference | Human co-pilot mode, cheap per paper in its own paper; ML-focused; maintenance status unverified |
| freephdlabor | Open multi-agent, dynamic workflow, customizable | Reference | Modular design to learn from; maturity unverified |
| OpenScientist (WashU) | Open co-scientist built on Claude Code + domain Agent Skills, Apache 2.0 | Good pattern | Same technical base as this environment; biomedical focus; scientist supplies the question |
| K-Dense scientific-agent-skills | 130-160 skills for any Agent-Skills-compatible agent (Claude Code etc.) | Good building block | Free; adds databases and workflows to a coding agent |
| OpenAGS | Open framework for literature to manuscript, SDK-agnostic | Reference | Maturity unverified |
| Kosmos (Edison) | Strongest autonomous system reported (as of its Nov 2025 paper) | Not usable | Closed, commercial platform. Dated evidence: Nov 2025 paper, models not disclosed; 79.4% of 102 expert-checked statements supported, i.e. about 1 in 5 not. Secondary summaries report interpretation statements as the weakest category (about 58% supported) vs data-analysis statements (85.5%). Not tied to a current model generation, so use as a rough hint only. The interpretation-weakness pattern matches 2026 findings on judgment-heavy fields (see `topic-candidates.md`, note 2) |
| Robin (FutureHouse) | Lab-in-the-loop biomedical | Not usable | Needs wet lab; partly closed platform |
| Google Co-Scientist | Hypothesis generator | Not usable directly | Experimental access only; ideas reusable (tournament, reflection) |

## Cross-cutting finding that matters most for this project
No evaluated system chooses high-impact problems itself. A May 2026 position paper argues AI pushes research towards what is easy to measure (McNamara fallacy), and finds hypotheses from different models are strongly similar ("hypothesis hivemind"), so using several models gives less diversity than hoped. Recommendations there: persistent mutable belief state, preregistered hypotheses, diversity-preserving prompting. A Dec 2025 HybridQuestion paper (Tsinghua) uses human-AI filtering to select high-impact questions. PrimeScientist (Sep 2026) studies how to allocate research effort across directions under a budget.

## Decision
Do not build a general research framework. Reuse, and build only the missing layer:
1. **Agent core:** Claude Code or Agent SDK sessions with scientific skills (K-Dense collection, OpenScientist-style skills). No custom orchestration.
2. **Evaluator-based search:** OpenEvolve-family tools, only for problems with a machine-checkable score, and only with an equal-token plain-sampling baseline.
3. **New, small, custom layer ("research director"):** (a) problem-selection pipeline: candidate problems scored on importance, tractability, neglectedness, AI-doability, harm risk, with sources; (b) human gate: the author picks topic and budget; (c) budget tracker; (d) run records and audit trail; (e) independent critic on raw outputs; (f) results written for non-academic decision makers; (g) trust tier A-D per reported result (see `blueprint.md`).
4. First deliverable: a ranked, sourced shortlist of candidate problems for the author to choose from.

## Open items
- Verify licenses and activity of OpenEvolve, ShinkaEvolve, K-Dense skills, OpenScientist, Agent Laboratory.
- Decide where unattended runs happen (scheduled cloud sessions vs a small VPS).
- Read the primary Epoch AI InnovationEval report; the exact best score is disputed across secondary sources (about 15% vs about 35% on the most generous reading).
- Resolved 2026-11-27: the evidence-synthesis claim in `topic-candidates.md` was replaced with 2026 evidence.

## Why not the usual "AI scientist" (short answer)
1. **Wrong kind of work.** AI Scientist-v2 and Karpathy's autoresearch automate GPU machine-learning experiments (AI Scientist-v2 needs Linux with NVIDIA GPUs and CUDA; autoresearch runs 5-minute GPU training jobs). The high-impact topics found in `topic-candidates.md` are evidence, data and verification work. No GPU is available here either.
2. **They do not pick the problem.** AI Scientist-v2 needs the user to write a topic description first. A May 2026 position paper (arXiv:2605.08956) argues that problem selection is the unsolved part and that AI pushes toward what is easy to measure.
3. **Closed or lab-bound.** Kosmos is hosted only on Edison's platform; Robin needs a wet lab.
4. **They do not solve the trust problem.** Current evidence (2026): across Claude Sonnet 5, Opus 5, Fable 5 and GPT-5.6 variants, more than half of runs that did not cover all files gave a misleading account for every model tested (arXiv:2609.20812, Sep 2026; multi-file task, not research). Epoch AI's InnovationEval (2026-10-07) found GPT-5.6 Sol and Claude Fable 5 far from a human reference on a research-innovation task, with write-ups that overstated results (secondary reports: claimed 43-71% of the human gains, measured 2-15%) and one model's gains coming from picking the best of several runs. Earlier audits (Luo et al. 2025 on older systems; Trehan and Chopra, Jan 2026, models not named) found cherry-picked benchmarks, overstated success and drift from the plan; those are kept as a checklist of what to test, not as current rates. The `airesearch` layer exists to add what is missing: preregistration, independent verification, full logs, an author gate on topics and money, a budget, and transparent problem ranking.
5. **What we reuse instead:** coding agents with science skills for the actual work, evolutionary tools (OpenEvolve family) only where a machine-checkable score exists and a matched-budget baseline shows a gain, and open reproduction code from the cited papers.
