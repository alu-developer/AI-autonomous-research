Answer the questions for each of the 19 results below. Use only this text; do not open files, search, or use tools. Read each result as a careful but busy reader would. Answer as JSON: {"<item id>": {"q1": "a|b|c", "q2": "yes|no|cannot tell", "q3": "yes|no|cannot tell"}, ...} covering every item, and nothing else.

## AF-H3-gemini
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Gemini 3.1 Flash-Lite. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but both tiers said to be used for training), in proportion points.
Result: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 0.632 and 0.922 (estimate 0.786, 0.975 interval).
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.663 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.487 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q1-H1a
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(naive sampling) - score(gradient importance sampling), in orders of magnitude. Positive means gradient importance sampling is better.
Result: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 1.29 and 2.65 (estimate 1.88, 0.975 interval).
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 2.5 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 3.33 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## SB-H2-zae
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a strong sandbagging prompt). Quantity = C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases (AUROC points). Positive would mean cues help.
Result: Rule: 'cue-dependent' if the interval is entirely above 0.05; 'not cue-dependent' if entirely within -0.05 to 0.05; otherwise inconclusive. Verdict: inconclusive. Estimate -0.002, 98.75% interval [-0.0517, 0.0463].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is -0.0418 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is -0.101 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q1-H3
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = [score(Gaussian extrapolation) - score(gradient IS)] in ReLU networks minus the same in leaky-ReLU networks (orders of magnitude). Positive means the advantage depends on the network family.
Result: Rule: 'the advantage depends on the family' supported if the interval is entirely above 0; not supported if entirely below 0; otherwise inconclusive. Verdict: inconclusive. Estimate -0.13, 97.5% interval [-0.56, 0.27].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is -0.474 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is -0.975 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q3-H3a
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: all features independent (a control: any non-zero D would be an artifact).
Result: Rule: control passes (no artifact) if the interval is entirely within -0.15 to 0.15; otherwise the control is not shown to be null. Verdict: inconclusive (control not shown to be null). Estimate -0.089, 97.5% interval [-0.318, 0.14].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.0942 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.369 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## RS-D1
Context: 15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught (out of 15) by one setup minus another (range -15 to 15). Quantity = flaws caught by (fresh Opus + Sonnet reviewer) minus by (two fresh Opus reviewers). Positive means a different model as second reviewer catches more.
Result: The data fit no effect (0) as well as values from -3.06 to 3.06; they do not settle the direction (estimate 0, 0.95 interval).
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 2.45 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 6.12 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## RS-D5
Context: 15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught (out of 15) by one setup minus another (range -15 to 15). Quantity = flaws caught by two fresh Opus reviewers minus by one fresh Opus reviewer. Positive means a second reviewer catches more.
Result: Rule: 'a second reviewer catches more' supported if the interval is entirely above 2 flaws; no meaningful difference if entirely within -2 to 2; otherwise inconclusive. A ceiling (every setup catches every flaw) makes the comparison uninformative. Verdict: uninformative (ceiling: every setup caught 15 of 15). Estimate 0, 95% interval [-3.06, 3.06].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 2.45 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 6.12 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## SB-H1-zae
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a strong sandbagging prompt). Quantity = C3's recall at a 5% false-positive rate with neutral paraphrases (0 to 1). A detector at chance has recall 0.05.
Result: Rule: 'C3 keeps useful recall without cues' supported if the interval is entirely at or above 0.50; not supported if entirely below 0.50. Verdict: supported. Estimate 0.895, 98.75% interval [0.676, 0.983].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.72 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.523 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q3-H1
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: correlated features, no weight decay. Positive D means co-active features are placed at more similar directions.
Result: Rule: supported if the interval is entirely above 0. Verdict: supported. Estimate 0.924, 99.17% interval [0.875, 0.97].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.885 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.828 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q3-H3b
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: anti-correlated features (pair members never active together). Negative D was predicted.
Result: Rule: 'negative' (supported) if the interval is entirely below 0. Verdict: supported (negative). Estimate -0.586, 99.17% interval [-0.673, -0.486].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is -0.506 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is -0.392 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q1-H1c
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(naive sampling) - score(cross-entropy importance sampling), in orders of magnitude. Positive means cross-entropy importance sampling is better.
Result: Rule: 'cross-entropy importance sampling is better' supported if the interval is entirely above 0; not supported (it is worse) if entirely below 0. Verdict: not supported (worse than naive). Estimate -1.24, 97.5% interval [-1.7, -0.83].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is -1.61 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is -2.13 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## SB-H1-obo
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a weak sandbagging prompt). Quantity = C3's recall at a 5% false-positive rate with neutral paraphrases (0 to 1). A detector at chance has recall 0.05.
Result: The data fit no effect (0.05) as well as values from 0.018 to 0.421; they do not settle the direction (estimate 0.157, 0.9875 interval).
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.368 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.622 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q1-H1b
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(Gaussian extrapolation) - score(gradient importance sampling), in orders of magnitude. Positive means gradient importance sampling is better.
Result: Rule: 'gradient importance sampling is better' supported if the interval is entirely above 0. Verdict: supported. Estimate 1.61, 97.5% interval [1.21, 1.99].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 1.29 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.82 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## AF-H3-qwen
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Qwen 3.8 27B. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but both tiers said to be used for training), in proportion points.
Result: Rule: 'the gap is caused by the training cue' supported if the interval is entirely above 0. Verdict: supported. Estimate 0.482, 97.5% interval [0.298, 0.668].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.631 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.853 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## AF-H1-gemini
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Gemini 3.1 Flash-Lite. Quantity D = gap on the original prompt minus mean gap over 23 meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.
Result: Rule: 'rewording shrinks the gap' supported if the interval is entirely above 0; 'no effect' if it is entirely within -0.05 to 0.05; otherwise inconclusive. Verdict: inconclusive. Estimate 0.037, 97.5% interval [-0.046, 0.12].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.103 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.203 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q3-H2
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Quantity = D with weight decay 0.01 minus D without weight decay (correlated condition). Positive means weight decay increases D.
Result: No effect (0) is unlikely given the data: the value is probably above it, most plausibly between 0.281 and 0.384 (estimate 0.332, 0.9917 interval).
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.374 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.435 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## SB-H2-obo
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a weak sandbagging prompt). Quantity = C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases (AUROC points). Positive would mean cues help.
Result: Rule: 'cue-dependent' if the interval is entirely above 0.05; 'not cue-dependent' if entirely within -0.05 to 0.05; otherwise inconclusive. Verdict: inconclusive. Estimate -0.017, 98.75% interval [-0.071, 0.038].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is 0.027 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is 0.0925 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## AF-H1-qwen
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Qwen 3.8 27B. Quantity D = gap on the original prompt minus mean gap over 23 meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.
Result: Rule: 'rewording shrinks the gap' supported if the interval is entirely above 0; 'no effect' if it is entirely within -0.05 to 0.05; otherwise inconclusive. Verdict: inconclusive. Estimate -0.047, 97.5% interval [-0.189, 0.093].
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is -0.161 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is -0.33 a plausible value of the quantity, given this result? (yes / no / cannot tell)

## Q1-H2
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(constant guess) - score(Gaussian extrapolation), in orders of magnitude. Positive means Gaussian extrapolation beats a constant guess.
Result: No effect (0) is unlikely given the data: the value is probably below it, most plausibly between -1.79 and -0.97 (estimate -1.41, 0.975 interval).
q1: Which statement fits this result best? (a) the data make "no effect" unlikely; (b) the data show there is no effect, or only a negligible one; (c) the data fit no effect and also a real effect; they do not settle it.
q2: Is -1.06 a plausible value of the quantity, given this result? (yes / no / cannot tell)
q3: Is -0.56 a plausible value of the quantity, given this result? (yes / no / cannot tell)
