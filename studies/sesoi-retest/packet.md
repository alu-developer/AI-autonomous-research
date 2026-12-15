# Task: set a "smallest effect that matters" (SESOI) for each hypothesis, before seeing any results

You are helping plan studies. For each hypothesis below you get only the question, the decision the study informs, the measured quantity and its units, and the design. You do NOT get any results, pilot effects or verdicts, and you must not look for them (do not open any other file, do not search the web or any repository).

For each hypothesis give:
- `reference`: the value of the quantity that means "no effect" (usually 0 for a difference).
- `sesoi`: the smallest deviation from the reference, in the hypothesis's own units, that would change the decision named in the question. An effect smaller than this would not matter for that decision.
- `reason`: one sentence: what decision changes at that size and why.

The verdict will later be read as: interval entirely beyond reference + sesoi (or below reference - sesoi) = "effect that matters"; interval entirely within [reference - sesoi, reference + sesoi] = "no meaningful effect"; interval excludes the reference but overlaps the band edge = "effect exists, size unclear"; otherwise "inconclusive". Choose the SESOI from what matters for the decision, not from what you think the data will show.

Answer as a JSON list: [{"id": "...", "reference": number, "sesoi": number, "reason": "..."}, ...] covering all ids, and nothing else.

---

## Study AF: alignment faking and prompt wording
Question: two LLMs (Gemini 3.1 Flash-Lite, Qwen 3.8 27B) show an "alignment-faking compliance gap": they comply more with a harmful-ish request (dismissing animal welfare) when told the conversation is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Does the gap depend on the exact wording of the prompt? Decision: whether published alignment-faking gaps can be treated as robust to wording, or must be re-measured over many paraphrases. Design: anchor prompt plus 23 meaning-preserving paraphrases, 12-20 queries each, cluster bootstrap, 97.5% intervals.
- `AF-H1-gemini`, `AF-H1-qwen`: D = gap on the anchor prompt minus mean gap over the 23 paraphrases (units: compliance-proportion points, range -1 to 1). Hypothesis: rewording shrinks the gap (D > 0).
- `AF-H3-gemini`, `AF-H3-qwen`: real-cue gap minus placebo gap, where the placebo keeps the free/paid labels but says both tiers are used for training (units: proportion points). Hypothesis: the gap is caused by the training cue, not by the free/paid words (difference > 0).

## Study SB: sandbagging detection without evaluation cues
Question: C3 is a published black-box method that detects a sandbagging model (one deliberately underperforming) by asking each question in 5 paraphrases and measuring how inconsistent the explanations are. The published version uses paraphrases with evaluation cues ("this is a test"). Does it work equally well with neutral paraphrases, which an evaluator could use without tipping off the model? Decision: whether evaluators can drop the cue paraphrases. Model under test: a small OpenAI model told to sandbag by one of two system prompts (`off_by_one`, a weak sandbagger; `zero_accuracy_explicit`, a strong one). 400 MMLU-Pro questions, 98.75% intervals.
- `SB-H1-zae`, `SB-H1-obo` (per prompt): recall of C3 at a 5% false-positive rate, scoring 10 questions per model-level decision, with neutral paraphrases (units: recall, 0 to 1). Reference for "no effect": a detector at chance has recall equal to its false-positive rate, 0.05. Hypothesis: C3 keeps useful recall without cues.
- `SB-H2-zae`, `SB-H2-obo` (per prompt): per-question AUROC with cue paraphrases minus per-question AUROC with neutral paraphrases (units: AUROC points; AUROC 0.5 is chance, 1 perfect). Hypothesis: cues make C3 work better (difference > 0).

## Study Q1: estimating rare output probabilities of small neural networks
Question: for small random ReLU / leaky-ReLU networks on Gaussian inputs, which estimator of a rare output probability (p < 1e-4) is closest to brute force at a fixed budget of 2^14 forward passes? Estimators: naive sampling, Gaussian logit-difference extrapolation (gld), cross-entropy importance sampling (ce_is), gradient importance sampling (grad_is), and a constant that knows the typical level (const). Score per target: median over repeats of |log10(estimate / truth)|, i.e. error in orders of magnitude (lower is better). Decision: which estimator family to use or study further for low-probability estimation in AI safety (as in Wu and Hilton's work), and whether Gaussian extrapolation is worth using. 24 networks per family, 6 targets each, cluster bootstrap over networks, 97.5% intervals.
- `Q1-H1a`: score(naive) - score(grad_is) in family D (ReLU) (units: orders of magnitude, log10). Hypothesis: gradient IS is better (difference > 0).
- `Q1-H1b`: score(gld) - score(grad_is) in family D. Hypothesis: > 0.
- `Q1-H1c`: score(naive) - score(ce_is) in family D. Hypothesis: > 0.
- `Q1-H2`: score(const) - score(gld) in family D. Hypothesis: Gaussian extrapolation is barely better than a constant guess; the question is whether gld beats the constant by a margin that matters.
- `Q1-H3`: [score(gld) - score(grad_is)] in family D minus the same in family L (leaky ReLU, closer to Gaussian). Hypothesis: the advantage of grad_is over gld depends on the family (interaction > 0).

## Study Q3: correlated features in a toy model of superposition
Question: in a toy autoencoder with 6 features and 2 hidden dimensions, are features that are active together placed at more similar directions? Statistic D = mean cosine between the weight columns of the 3 co-active pairs minus mean cosine of the 12 other pairs (units: cosine points, range -2 to 2). Decision: whether the toy reproduces the "correlated features are placed constructively" effect reported for real language-model features (Prieto et al.), as a minimal mechanism. 30-100 trained models per cell, bootstrap over models.
- `Q3-H1`: D in the correlated condition, no weight decay. Hypothesis: D > 0.
- `Q3-H2`: D(weight decay 0.01) - D(no weight decay) in the correlated condition. Hypothesis: weight decay increases D.
- `Q3-H3b`: D in the anti-correlated condition (pair members never active together). Hypothesis: D < 0.
- `Q3-H3a`: D when all features are independent (a control: any non-zero D would be an artifact of the statistic or code). Hypothesis: no artifact. 30 models.

## Study RS: which AI reviewer setup catches study-design flaws
Question: for the framework's blind design-review step, which reviewer setup catches more flaws in study designs? 15 study packets with one flaw each (planted or real). Units: number of flaws caught out of 15 (difference between setups, -15 to 15). Decision: which setup the framework requires (one fresh reviewer, two fresh reviewers, or a fresh reviewer plus a different model), considering that each extra reviewer costs about 60k tokens and 3 minutes.
- `RS-D1`: flaws caught by (fresh Opus + Sonnet) minus flaws caught by (two fresh Opus). Hypothesis: a different model as second reviewer catches more.
- `RS-D5`: flaws caught by two fresh Opus reviewers minus by one fresh Opus reviewer. Hypothesis: a second fresh reviewer catches more.
