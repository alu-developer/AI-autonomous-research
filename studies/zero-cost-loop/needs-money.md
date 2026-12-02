# Candidates that were NOT run because they need money (or a GPU)

Written 2026-12-02 on the author's instruction ("write down what needs money, run only the free ones"). All items passed the meta-study filters (`../open-questions-ai-fit/items.csv`; G5 "partly answered" for each). Costs are my estimates from this project's earlier price list (OpenRouter, the alignment-faking study cost about 10 USD at its design G1), not measurements. Nothing here was run or purchased.

| Item | Concrete first study | Needs | Estimated cost (USD) |
|---|---|---|---|
| S3-2.3 | Chain-of-thought faithfulness in math vs social prompts, with and without telling the model its CoT is monitored; 3 open reasoning models, 200 prompts, 4 conditions | API | 3-8 |
| S4-09 | Evaluation awareness: can models tell evaluation transcripts from real ones? 500 transcripts, 4 models | API | 2-6 |
| S3-5.2 | Inter-query defences: run lightweight sequential monitors on an existing decomposition-attack dataset, 3 models | API (+ public dataset) | 3-6 |
| S3-2.1 | Belief vs pleasing the user: same factual items with and without user pressure; 3 models | API | 4-10 |
| S3-2.2 | Persona suite: 6 personas x 5 behaviours x 100 prompts x 3 models | API | 5-12 |
| S4-01 | Are published scheming cases role-play? Ablate the setups of one published scheming evaluation on 3 models | API | 4-10 |
| S4-08 | Black-box LLM "psychology": goals vs constraints in 20 agentic scenarios, 3 models | API | 5-15 |
| S3-3.1 | Paraphrasing untrusted output before a trusted monitor, small control game | API | 5-15 |
| S3-4.2 | Debate with inference only, 300 questions with known answers, 3 models | API | 8-20 |
| S4-06 | Alignment faking: already done once (`studies/alignment-faking-prompt-wording/`); an extension to more models | API | 5-10 |
| S4-02, S4-07 (extra items) | Control evaluations; encoded reasoning in CoT | API | 10-25 each |
| S3-3.2, S3-4.1, S3-4.3, S3-6.1, S4-03, S4-05, S4-10, S4-11, S4-12, S4-13, S4-15, S4-17 | Probes, fine-tuning, RL, SAEs, unlearning attacks | GPU and model weights | not estimated (outside the stated budget) |

Ten API studies at one study each: roughly 40-110 USD. At the author's 20 EUR per month, that is several months of budget.
