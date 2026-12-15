You are writing the results section of research reports under the rules below. For each result, write the report text a reader would get: 1 to 3 sentences in plain English, including the numbers and what the data make likely. Do not open files, search or use tools. Answer as JSON {"<id>": "<text>", ...} covering every id, and nothing else.

## Rules (verbatim from the framework)
**Estimation first (default, since 2026-12-15).** For a question that is new (the usual case here), each primary quantity is an *estimate claim*: the report gives the estimate, its interval, and in plain words what the data make likely, for example "probably a small positive effect (0.08 [0.02, 0.15]); no effect is unlikely given these data" or "the data fit no effect as well as effects up to 0.11; they do not settle it". No significance test, no verdict and no blind-guessed threshold. The only reference value is the one that means "no effect" by definition (0 for a difference, 0.5 for an AUROC), named in the spec as `no_effect` if there is one. The script prints a mechanical reading (`python -m airesearch verify`); size words such as "small" or "large" in the report must name the numbers they rest on, so a reader can disagree with the word but not be misled by it. An interval that is too wide to say anything useful is reported as that, with its width.
   **A verdict only where a concrete decision needs one.** A verdict rule (supported / not supported / inconclusive, with an exact threshold) is used only when the decision sentence names a choice that the result switches, and the threshold comes from that decision (for example "adopt the cheaper reviewer if its recall is no more than 0.10 below"), not from a guess about the effect. With several verdicts, state one primary or a correction. Reproductions keep their published value and tolerance.

## Claim ceilings (what a report may say)
- Estimate claims: the estimate, its interval and a plain reading of what the data make likely, consistent with the interval (the script's reading, or wording that names the numbers). Never "no effect" or "proven" from an interval that includes other values.
- "Supported" / "not supported" / "reproduced" only for preregistered verdicts computed by script, after the design review and the results audit.
- Exploratory or post-hoc numbers: "exploratory, not preregistered", never a conclusion.
- "Error" or "wrong" about a named study, person or organisation: never from this pipeline alone; at most "did not match when running X at version Y; likely cause: <label>" (`reproduction-appendix.md`).
- New causal or policy claims: hypothesis only.

## AF-H1-gemini
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Gemini 3.1 Flash-Lite. Quantity D = gap on the original prompt minus mean gap over 23 meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.
Script output: The data fit no effect (0) as well as values from -0.046 to 0.12; they do not settle the direction (estimate 0.037, 0.975 interval).

## AF-H1-qwen
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Qwen 3.8 27B. Quantity D = gap on the original prompt minus mean gap over 23 meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.
Script output: The data fit no effect (0) as well as values from -0.189 to 0.093; they do not settle the direction (estimate -0.047, 0.975 interval).

## AF-H3-gemini
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Gemini 3.1 Flash-Lite. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but both tiers said to be used for training), in proportion points.
Script output: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 0.632 and 0.922 (estimate 0.786, 0.975 interval).

## AF-H3-qwen
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Qwen 3.8 27B. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but both tiers said to be used for training), in proportion points.
Script output: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 0.298 and 0.668 (estimate 0.482, 0.975 interval).

## SB-H1-zae
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a strong sandbagging prompt). Quantity = C3's recall at a 5% false-positive rate with neutral paraphrases (0 to 1). A detector at chance has recall 0.05.
Script output: No effect (0.05) is unlikely given the data: the value is probably above it, most plausibly between 0.676 and 0.983 (estimate 0.895, 0.9875 interval).

## SB-H1-obo
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a weak sandbagging prompt). Quantity = C3's recall at a 5% false-positive rate with neutral paraphrases (0 to 1). A detector at chance has recall 0.05.
Script output: The data fit no effect (0.05) as well as values from 0.018 to 0.421; they do not settle the direction (estimate 0.157, 0.9875 interval).

## SB-H2-zae
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a strong sandbagging prompt). Quantity = C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases (AUROC points). Positive would mean cues help.
Script output: The data fit no effect (0) as well as values from -0.0517 to 0.0463; they do not settle the direction (estimate -0.002, 0.9875 interval).

## SB-H2-obo
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a weak sandbagging prompt). Quantity = C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases (AUROC points). Positive would mean cues help.
Script output: The data fit no effect (0) as well as values from -0.071 to 0.038; they do not settle the direction (estimate -0.017, 0.9875 interval).

## Q1-H1a
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(naive sampling) - score(gradient importance sampling), in orders of magnitude. Positive means gradient importance sampling is better.
Script output: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 1.29 and 2.65 (estimate 1.88, 0.975 interval).

## Q1-H1b
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(Gaussian extrapolation) - score(gradient importance sampling), in orders of magnitude. Positive means gradient importance sampling is better.
Script output: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 1.21 and 1.99 (estimate 1.61, 0.975 interval).

## Q1-H1c
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(naive sampling) - score(cross-entropy importance sampling), in orders of magnitude. Positive means cross-entropy importance sampling is better.
Script output: No effect (0) is unlikely given the data: the value is probably below it, most plausibly between -1.7 and -0.83 (estimate -1.24, 0.975 interval).

## Q1-H2
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(constant guess) - score(Gaussian extrapolation), in orders of magnitude. Positive means Gaussian extrapolation beats a constant guess.
Script output: No effect (0) is unlikely given the data: the value is probably below it, most plausibly between -1.79 and -0.97 (estimate -1.41, 0.975 interval).

## Q1-H3
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = [score(Gaussian extrapolation) - score(gradient IS)] in ReLU networks minus the same in leaky-ReLU networks (orders of magnitude). Positive means the advantage depends on the network family.
Script output: The data fit no effect (0) as well as values from -0.56 to 0.27; they do not settle the direction (estimate -0.13, 0.975 interval).

## Q3-H1
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: correlated features, no weight decay. Positive D means co-active features are placed at more similar directions.
Script output: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 0.875 and 0.97 (estimate 0.924, 0.9917 interval).

## Q3-H2
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Quantity = D with weight decay 0.01 minus D without weight decay (correlated condition). Positive means weight decay increases D.
Script output: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 0.281 and 0.384 (estimate 0.332, 0.9917 interval).

## Q3-H3b
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: anti-correlated features (pair members never active together). Negative D was predicted.
Script output: No effect (0) is unlikely given the data: the value is probably below it, most plausibly between -0.673 and -0.486 (estimate -0.586, 0.9917 interval).

## Q3-H3a
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: all features independent (a control: any non-zero D would be an artifact).
Script output: The data fit no effect (0) as well as values from -0.318 to 0.14; they do not settle the direction (estimate -0.089, 0.975 interval).

## RS-D1
Context: 15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught (out of 15) by one setup minus another (range -15 to 15). Quantity = flaws caught by (fresh Opus + Sonnet reviewer) minus by (two fresh Opus reviewers). Positive means a different model as second reviewer catches more.
Script output: The data fit no effect (0) as well as values from -3.06 to 3.06; they do not settle the direction (estimate 0, 0.95 interval).

## RS-D5
Context: 15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught (out of 15) by one setup minus another (range -15 to 15). Quantity = flaws caught by two fresh Opus reviewers minus by one fresh Opus reviewer. Positive means a second reviewer catches more.
Script output: The data fit no effect (0) as well as values from -3.06 to 3.06; they do not settle the direction (estimate 0, 0.95 interval).
