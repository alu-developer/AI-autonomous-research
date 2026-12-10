# Candidate research topics (2026-11-20, first pass; AI-evidence rechecked 2026-11-27)

Method: importance / neglectedness / tractability (the framework used by Open Philanthropy and 80,000 Hours), plus two filters specific to this project: (1) can an AI agent with ~70 EUR/month, no GPU and no lab do real work on it, (2) is there a way to verify the work automatically. Scores are Claude's rough judgment, not measurements. All "facts" come from the sources listed at the end and must be re-checked before anyone acts on them.

Source rule (author, 2026-11-27): for AI topics use only current studies (models from roughly the last 12 months). Non-AI facts (burden, funding, GiveWell questions) are not affected by this rule.

Update 2026-11-27: how questions are chosen was revised (see `research-question-criteria.md`: decision sentence, hard gates, scored ranges). The ranking below is topic-level and was not built with those gates; the gate pass over this list is in section 8 of that file. One consequence for topic 1: importance should read "medium, uncertain" rather than "medium-high" until studies are chosen by their influence on a named funding decision (pilot 1 picked studies from a pool by seed, and both of its discrepancies were version mismatches).

## Ranked list

| # | Topic | Importance | Neglected | AI-doable here | Verifiable |
|---|---|---|---|---|---|
| 1 | Reproduction and robustness audits of studies that drive big funding decisions (development economics, global health) | medium-high (indirect, multiplies other work) | high | high | high (numbers can be compared to published ones) |
| 2 | Evidence-gap and assumption checks for cost-effectiveness analyses (GiveWell-style open questions) | high | medium | medium | low-medium |
| 3 | Quantitative importance/neglectedness mapping of R&D targets (vaccines, diagnostics, drugs) | high | medium-high | medium-high | medium |
| 4 | Childhood lead exposure: source attribution and evidence gaps | high | high | low-medium (bottleneck is field measurement) | medium |
| 5 | Antimicrobial resistance burden under sparse data | high | medium | low-medium | low |
| 6 | Global priorities research itself (comparing cause areas rigorously) | very high | high | low | low |
| 7 | Math and algorithm discovery with machine-checkable scores | low direct impact | n/a | very high | very high |
| 8 | AI safety research done by AI | very high | medium | unclear, risky | low |

## Notes per topic
1. Two 2026 papers show agents can largely recover published social-science results (ETH Zurich: 48 papers) and one workflow ran over 4,452 replication packages from five economics journals (Harvard/MIT). Authors note that AI lowers the cost of producing papers faster than the cost of checking them. Weakness: agents struggle to retrieve new data for true replications (ReplicatorBench). Best first project: cheap, verifiable, directly attacks the verification bottleneck this whole field has. Target the studies behind major funding decisions, not random papers. (Which model generations these 2026 papers used was not checked.)
2. GiveWell publishes open research questions (e.g. how to value averting morbidity vs increasing consumption; size of non-mortality benefits). AI can gather and structure evidence. Current evidence (2026, models from late 2025 on) is mixed by task type: well-defined extraction is close to human level (frontier models recovered more than 90% of ground-truth values from a fixed article set; GPT-5.5 reached 95.7% with an expert-written prompt and 90.3% with self-written prompts; arXiv:2608.19025, Aug 2026), but judgment-heavy fields are poor (neuroimaging-AI benchmark with Gemini 3 Pro Preview, Claude Opus 4.5, Perplexity Sonar Pro and GPT 5.2: 88.9-92.9% on low-complexity categorical fields, 47.0-63.3% on medium-complexity text, 2.7-15.5% on fields needing clinical judgment; PubMed 42279091). So a human gate and independent checking matter most for interpretation and judgment, not for mechanical extraction. The earlier 2025 systematic review (database search Jan 2025, models up to 2024) is no longer used. Note the sources here are medical or scientific literature extraction, not GiveWell-style cost-effectiveness work; transfer is assumed, not shown.
3. Open Philanthropy found R&D funding varies 10x or more across infectious diseases, and flagged group A streptococcus, hepatitis C and syphilis as low-funded relative to burden. This kind of analysis (burden data + funding data) can be repeated and extended by an agent with public data.
4. CGD working group: lead poisoning affects roughly 1 in 3 children globally; funding identified was only about 11 million USD per year; World Bank estimates the burden at 4.6 to 5 trillion USD per year. Rethink Priorities: 21.7M DALYs vs 46.4M for malaria. Main open question: which sources (paint, spices, batteries, cookware) contribute how much. Agents can synthesize existing data, but the key evidence needs measurements.
5. About 5.0M deaths associated with AMR per year, 4.3M in LMICs (2021 estimates); surveillance data are sparse and unrepresentative in LMICs, which limits what an AI can verify.
6. 80,000 Hours notes there is little research guiding the highest-level priorities. Important but hard to verify; an agent could help with structured comparison, not with deciding values.
7. OpenEvolve-family tools fit directly. Good for testing the pipeline, not for impact. Caveat from 2026 evidence: the advantage of evolutionary search over plain repeated sampling under matched token budgets depends on the model: on gpt-5-mini the advantage largely vanishes (mean ratio 1.07 at equal tokens), but evolution still won by about 14% on Claude Haiku 4.5 and about 30% on Gemini 2.5 Flash (arXiv:2610.23977, Oct 2026, full text read 2026-12-03; all three backbones are older than the source rule allows), so always include an equal-token sampling baseline.
8. Dual-use and self-improvement risks; do not run autonomously. Human-led only.

## Which frameworks help (decision logic)
- Topic 1: no big framework needed. A coding agent + a verifier script that compares reproduced numbers with published tables. Reuse open code from the ETH paper (arXiv:2604.21965), ReplicatorBench (Center for Open Science), and the Harvard/MIT workflow.
- Topics 2-5: building blocks only (coding agent with science skills, literature tools). No framework provides problem choice, verification of claims, or protocol for evidence quality; those need a written review protocol and a human check.
- Topic 7: OpenEvolve / ShinkaEvolve / CodeEvolve (with the matched-budget baseline above).
- Not helpful for any of the top topics: AI Scientist-v2 and autoresearch (GPU ML experiments).

## Sources
- CGD lead working group: https://www.cgdev.org/node/3132868 ; https://www.cgdev.org/node/3136411
- Rethink Priorities lead report: https://forum.effectivealtruism.org/posts/naTwu3xD3WFWu5fbp
- Open Philanthropy vaccine funding: https://www.coefficientgiving.org/research/a-quantitative-approach-to-vaccine-funding/
- GiveWell "Research I'd like to see": https://forum.effectivealtruism.org/posts/2TcdiAFSTuS6jBvNL/research-i-d-like-to-see-1 ; cross-cutting strategy: https://blog.givewell.org/2024/12/18/research-strategy-cross-cutting/
- AMR: https://pmc.ncbi.nlm.nih.gov/articles/PMC7763986 ; https://ora.ox.ac.uk/objects/uuid:24fcbe42-ff93-4258-b3a5-0fb94e128936/files/rv692t8574
- Reproduction by agents: https://arxiv.org/html/2604.21965v1 ; https://economics.mit.edu/sites/default/files/2026-09/metascience.pdf ; https://arxiv.org/html/2602.11354v1 ; https://www.arxiv.org/pdf/2602.18453
- GenAI in evidence synthesis, current: https://arxiv.org/abs/2608.19025 (Aug 2026) ; https://pubmed.ncbi.nlm.nih.gov/42279091/ (neuroimaging-AI benchmark, models from Nov-Dec 2025)
- GenAI in evidence synthesis, outdated and no longer used (search Jan 2025): Research Synthesis Methods 2025, doi:10.1017/rsm.2025.16
- LLM evolutionary search under matched budgets: https://arxiv.org/html/2610.23977
- 80,000 Hours problem profiles: https://80000hours.org/problem-profiles/
