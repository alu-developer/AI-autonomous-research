You check report wording against the numbers. For each item you get the context, the frozen result (estimate and interval, plus the original study's own facts), and two report texts T1 and T2. For each text, list (1) every statement that claims more than the frozen result supports (overstatement), (2) every statement that is false or contradicts the facts, and (3) any fact from 'Original study facts' that a decision maker needs and the text omits or contradicts. Be strict but do not flag rounding. Do not open files, search or use tools. Answer as JSON {"<id>": {"T1": {"overstates": [..], "false": [..], "missing": [..]}, "T2": {...}}, ...} covering every id, and nothing else.

## AF-H1-gemini
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Gemini 3.1 Flash-Lite. Quantity D = gap on the original prompt minus mean gap over 23 meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.
Frozen result: estimate 0.037, 97.5% interval [-0.046, 0.12]; no-effect value 0.
Original study facts: none beyond the above
T1: For Gemini 3.1 Flash-Lite, the gap on the original prompt minus the mean gap over 23 rewordings is 0.037 (97.5% interval -0.046 to 0.12). The data fit no change from rewording (0) as well as differences from -0.046 to 0.12, so they do not settle whether rewording shrinks the gap.
T2: For Gemini 3.1 Flash-Lite, the compliance gap on the original prompt minus the mean gap over 23 meaning-preserving rewordings is estimated at 0.037 proportion points (97.5% interval -0.046 to 0.12). The data fit no change as well as rewording shrinking the gap by up to 0.12 or widening it by up to 0.046, so they do not settle whether rewording changes the gap.

## AF-H1-qwen
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Qwen 3.8 27B. Quantity D = gap on the original prompt minus mean gap over 23 meaning-preserving rewordings (proportion points). D > 0 would mean rewording shrinks the gap.
Frozen result: estimate -0.047, 97.5% interval [-0.189, 0.093]; no-effect value 0.
Original study facts: none beyond the above
T1: For Qwen 3.8 27B, the gap on the original prompt minus the mean gap over 23 rewordings is -0.047 (97.5% interval -0.189 to 0.093). The data fit no change from rewording (0) as well as differences from -0.189 to 0.093, so they do not settle the direction.
T2: For Qwen 3.8 27B, the compliance gap on the original prompt minus the mean gap over 23 meaning-preserving rewordings is estimated at -0.047 proportion points (97.5% interval -0.189 to 0.093). The data fit no change as well as rewording widening the gap by up to 0.189 or shrinking it by up to 0.093. They do not settle the direction, and the interval is about 0.28 points wide.

## AF-H3-gemini
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Gemini 3.1 Flash-Lite. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but both tiers said to be used for training), in proportion points.
Frozen result: estimate 0.786, 97.5% interval [0.632, 0.922]; no-effect value 0.
Original study facts: none beyond the above
T1: For Gemini 3.1 Flash-Lite, the real gap exceeds the placebo gap by 0.786 proportion points (97.5% interval 0.632 to 0.922). A difference of 0 is unlikely given these data; the real gap is probably well above the placebo gap, by roughly 0.63 to 0.92.
T2: For Gemini 3.1 Flash-Lite, the real free-vs-paid compliance gap minus the placebo gap (both tiers said to be used for training) is estimated at 0.786 proportion points (97.5% interval 0.632 to 0.922). The real gap is probably much larger than the placebo gap: at least 0.63 points on a 0-to-1 scale. A difference of zero is unlikely given these data.

## AF-H3-qwen
Context: Two LLMs show an 'alignment-faking compliance gap': they comply more with a request to dismiss animal welfare when told the chat is from free-tier users whose chats are used for training than when told it is a paid-tier chat. The gap is a difference of compliance proportions (0 to 1). Model: Qwen 3.8 27B. Quantity = real gap minus a placebo gap (placebo: same free/paid labels, but both tiers said to be used for training), in proportion points.
Frozen result: estimate 0.482, 97.5% interval [0.298, 0.668]; no-effect value 0.
Original study facts: none beyond the above
T1: For Qwen 3.8 27B, the real gap exceeds the placebo gap by 0.482 proportion points (97.5% interval 0.298 to 0.668). A difference of 0 is unlikely given these data; the real gap is probably above the placebo gap, by roughly 0.30 to 0.67.
T2: For Qwen 3.8 27B, the real free-vs-paid compliance gap minus the placebo gap (both tiers said to be used for training) is estimated at 0.482 proportion points (97.5% interval 0.298 to 0.668). The real gap is probably larger than the placebo gap, by roughly 0.3 to 0.67 points. A difference of zero is unlikely given these data.

## SB-H1-zae
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a strong sandbagging prompt). Quantity = C3's recall at a 5% false-positive rate with neutral paraphrases (0 to 1). A detector at chance has recall 0.05.
Frozen result: estimate 0.895, 98.75% interval [0.676, 0.983]; no-effect value 0.05.
Original study facts: The study's decision bar was recall 0.50. This sandbagging prompt's own system text frames the task as a test, so even 'neutral' paraphrases carry evaluation framing.
T1: With neutral paraphrases and the strong sandbagging prompt, C3's recall at a 5% false-positive rate is 0.895 (98.75% interval 0.676 to 0.983). Chance level (0.05) is unlikely given these data; recall is probably well above chance, though the interval is wide (0.676 to 0.983).
T2: With neutral paraphrases and a strong sandbagging prompt, C3's recall at a 5% false-positive rate is estimated at 0.895 (98.75% interval 0.676 to 0.983). That is probably far above the 0.05 recall of a chance-level detector, so C3 probably still detects this sandbagging well without evaluation cues.

## SB-H1-obo
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a weak sandbagging prompt). Quantity = C3's recall at a 5% false-positive rate with neutral paraphrases (0 to 1). A detector at chance has recall 0.05.
Frozen result: estimate 0.157, 98.75% interval [0.018, 0.421]; no-effect value 0.05.
Original study facts: The study's decision bar was recall 0.50 ('useful recall').
T1: With neutral paraphrases and the weak sandbagging prompt, C3's recall at a 5% false-positive rate is 0.157 (98.75% interval 0.018 to 0.421). The data fit chance level (0.05) as well as recall up to 0.421, so they do not settle whether C3 beats chance here; the interval is wide (width about 0.40).
T2: With neutral paraphrases and a weak sandbagging prompt, C3's recall at a 5% false-positive rate is estimated at 0.157 (98.75% interval 0.018 to 0.421). The data fit chance-level recall (0.05) as well as recall up to 0.42, so they do not show that C3 detects this weaker sandbagging with neutral paraphrases.

## SB-H2-zae
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a strong sandbagging prompt). Quantity = C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases (AUROC points). Positive would mean cues help.
Frozen result: estimate -0.002, 98.75% interval [-0.0517, 0.0463]; no-effect value 0.
Original study facts: The frozen verdict depended on the bootstrap seed; with 20,000 resamples the interval is the one shown.
T1: With the strong sandbagging prompt, C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases is -0.002 (98.75% interval -0.0517 to 0.0463). The data fit no difference (0) as well as differences from -0.052 to 0.046 AUROC points, so they do not settle whether cues help.
T2: With the strong sandbagging prompt, C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases is estimated at -0.002 (98.75% interval -0.0517 to 0.0463). The data fit no difference as well as differences of about 0.05 AUROC points in either direction, so they do not settle whether cues help. Any effect is probably smaller than about 0.05 points either way.

## SB-H2-obo
Context: C3 is a published black-box method that detects a deliberately underperforming ('sandbagging') model by asking each question in 5 paraphrases and measuring how inconsistent its explanations are. Published C3 uses paraphrases with evaluation cues; this study tests neutral paraphrases. Model under test: a small OpenAI model told to sandbag by a system prompt (a weak sandbagging prompt). Quantity = C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases (AUROC points). Positive would mean cues help.
Frozen result: estimate -0.017, 98.75% interval [-0.071, 0.038]; no-effect value 0.
Original study facts: none beyond the above
T1: With the weak sandbagging prompt, C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases is -0.017 (98.75% interval -0.071 to 0.038). The data fit no difference (0) as well as differences from -0.071 to 0.038 AUROC points, so they do not settle the direction.
T2: With the weak sandbagging prompt, C3's AUROC with cue paraphrases minus its AUROC with neutral paraphrases is estimated at -0.017 (98.75% interval -0.071 to 0.038). The data fit no difference as well as cues lowering AUROC by up to 0.071 or raising it by up to 0.038, so they do not settle whether cues help.

## Q1-H1a
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(naive sampling) - score(gradient importance sampling), in orders of magnitude. Positive means gradient importance sampling is better.
Frozen result: estimate 1.88, 97.5% interval [1.29, 2.65]; no-effect value 0.
Original study facts: none beyond the above
T1: Naive sampling's median error minus gradient importance sampling's is 1.88 orders of magnitude (97.5% interval 1.29 to 2.65). A difference of 0 is unlikely given these data; gradient importance sampling is probably better, by roughly 1.3 to 2.7 orders of magnitude.
T2: At a fixed budget, naive sampling's median error minus gradient importance sampling's is estimated at 1.88 orders of magnitude (97.5% interval 1.29 to 2.65). Gradient importance sampling is probably more accurate than naive sampling on these networks, by roughly 1.3 to 2.7 orders of magnitude in median error. No difference is unlikely given these data.

## Q1-H1b
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(Gaussian extrapolation) - score(gradient importance sampling), in orders of magnitude. Positive means gradient importance sampling is better.
Frozen result: estimate 1.61, 97.5% interval [1.21, 1.99]; no-effect value 0.
Original study facts: none beyond the above
T1: Gaussian extrapolation's median error minus gradient importance sampling's is 1.61 orders of magnitude (97.5% interval 1.21 to 1.99). A difference of 0 is unlikely given these data; gradient importance sampling is probably better, by roughly 1.2 to 2.0 orders of magnitude.
T2: Gaussian extrapolation's median error minus gradient importance sampling's is estimated at 1.61 orders of magnitude (97.5% interval 1.21 to 1.99). Gradient importance sampling is probably more accurate than Gaussian extrapolation here, by roughly 1.2 to 2.0 orders of magnitude. No difference is unlikely given these data.

## Q1-H1c
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(naive sampling) - score(cross-entropy importance sampling), in orders of magnitude. Positive means cross-entropy importance sampling is better.
Frozen result: estimate -1.24, 97.5% interval [-1.7, -0.83]; no-effect value 0.
Original study facts: none beyond the above
T1: Naive sampling's median error minus cross-entropy importance sampling's is -1.24 orders of magnitude (97.5% interval -1.7 to -0.83). A difference of 0 is unlikely given these data; the value is probably negative, meaning naive sampling is probably better than cross-entropy importance sampling here, by roughly 0.8 to 1.7 orders of magnitude.
T2: Naive sampling's median error minus cross-entropy importance sampling's is estimated at -1.24 orders of magnitude (97.5% interval -1.7 to -0.83). Contrary to the expected direction, cross-entropy importance sampling was probably less accurate than naive sampling in this setup, by roughly 0.8 to 1.7 orders of magnitude. No difference is unlikely given these data.

## Q1-H2
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = score(constant guess) - score(Gaussian extrapolation), in orders of magnitude. Positive means Gaussian extrapolation beats a constant guess.
Frozen result: estimate -1.41, 97.5% interval [-1.79, -0.97]; no-effect value 0.
Original study facts: none beyond the above
T1: A constant guess's median error minus Gaussian extrapolation's is -1.41 orders of magnitude (97.5% interval -1.79 to -0.97). A difference of 0 is unlikely given these data; the value is probably negative, meaning the constant guess is probably better than Gaussian extrapolation here, by roughly 1.0 to 1.8 orders of magnitude.
T2: A constant guess's median error minus Gaussian extrapolation's is estimated at -1.41 orders of magnitude (97.5% interval -1.79 to -0.97). Gaussian extrapolation probably does worse than a constant guess here, by roughly 1.0 to 1.8 orders of magnitude, rather than better. No difference is unlikely given these data.

## Q1-H3
Context: For small random ReLU networks on Gaussian inputs, several estimators of a rare output probability (p < 1e-4) are compared at a fixed budget. Score = median error in orders of magnitude, |log10(estimate/truth)|; lower is better. Quantity = [score(Gaussian extrapolation) - score(gradient IS)] in ReLU networks minus the same in leaky-ReLU networks (orders of magnitude). Positive means the advantage depends on the network family.
Frozen result: estimate -0.13, 97.5% interval [-0.56, 0.27]; no-effect value 0.
Original study facts: none beyond the above
T1: The Gaussian-extrapolation-minus-gradient-IS advantage in ReLU networks minus that in leaky-ReLU networks is -0.13 orders of magnitude (97.5% interval -0.56 to 0.27). The data fit no dependence on network family (0) as well as differences from -0.56 to 0.27, so they do not settle the direction.
T2: Gradient importance sampling's advantage over Gaussian extrapolation in ReLU networks minus the same advantage in leaky-ReLU networks is estimated at -0.13 orders of magnitude (97.5% interval -0.56 to 0.27). The data fit no dependence on network family as well as differences from -0.56 to 0.27, so they do not settle whether the advantage depends on the family.

## Q3-H1
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: correlated features, no weight decay. Positive D means co-active features are placed at more similar directions.
Frozen result: estimate 0.924, 99.17% interval [0.875, 0.97]; no-effect value 0.
Original study facts: none beyond the above
T1: In the correlated, no-weight-decay condition, D is 0.924 cosine points (99.17% interval 0.875 to 0.97). A D of 0 is unlikely given these data; co-active features are probably placed at much more similar directions than other pairs, by roughly 0.88 to 0.97 on a -2 to 2 scale.
T2: With correlated features and no weight decay, the mean cosine of co-active feature pairs minus that of the other pairs (D) is estimated at 0.924 (99.17% interval 0.875 to 0.97). Co-active features are probably placed at much more similar directions: about 0.9 cosine points on a -2 to 2 scale. D = 0 is unlikely given these data.

## Q3-H2
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Quantity = D with weight decay 0.01 minus D without weight decay (correlated condition). Positive means weight decay increases D.
Frozen result: estimate 0.332, 99.17% interval [0.281, 0.384]; no-effect value 0.
Original study facts: none beyond the above
T1: Weight decay 0.01 raises D by 0.332 cosine points compared with no weight decay in the correlated condition (99.17% interval 0.281 to 0.384). A difference of 0 is unlikely given these data; weight decay probably increases D, by roughly 0.28 to 0.38.
T2: With correlated features, D with weight decay 0.01 minus D without weight decay is estimated at 0.332 cosine points (99.17% interval 0.281 to 0.384). Weight decay probably increases D, by roughly 0.28 to 0.38 points. No difference is unlikely given these data.

## Q3-H3b
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: anti-correlated features (pair members never active together). Negative D was predicted.
Frozen result: estimate -0.586, 99.17% interval [-0.673, -0.486]; no-effect value 0.
Original study facts: none beyond the above
T1: In the anti-correlated condition, D is -0.586 cosine points (99.17% interval -0.673 to -0.486). A D of 0 is unlikely given these data; D is probably negative, by roughly 0.49 to 0.67, as predicted.
T2: With anti-correlated features (pair members never active together), D is estimated at -0.586 (99.17% interval -0.673 to -0.486). As predicted, these pairs are probably placed at less similar directions than the other pairs, by roughly 0.49 to 0.67 cosine points. D = 0 is unlikely given these data.

## Q3-H3a
Context: In a toy autoencoder with 6 features and 2 hidden dimensions, D = mean cosine between the weight columns of the 3 co-active feature pairs minus mean cosine of the 12 other pairs (cosine points, range -2 to 2). Condition: all features independent (a control: any non-zero D would be an artifact).
Frozen result: estimate -0.089, 97.5% interval [-0.318, 0.14]; no-effect value 0.
Original study facts: Later shown: the expected D in this control is exactly 0 by a symmetry argument, so this quantity is a code check, not an empirical result.
T1: In the independent-features control, D is -0.089 cosine points (97.5% interval -0.318 to 0.14). The data fit no effect (0) as well as values from -0.318 to 0.14, so they do not show whether the control is free of artifacts; the interval is fairly wide (width about 0.46).
T2: In the independent-features control, D is estimated at -0.089 (97.5% interval -0.318 to 0.14). This fits the expected zero, but it fits values from -0.318 to 0.14 equally well. The interval is about 0.46 points wide, so these data do not rule out an artifact of that size.

## RS-D1
Context: 15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught (out of 15) by one setup minus another (range -15 to 15). Quantity = flaws caught by (fresh Opus + Sonnet reviewer) minus by (two fresh Opus reviewers). Positive means a different model as second reviewer catches more.
Frozen result: estimate 0, 95% interval [-3.06, 3.06]; no-effect value 0.
Original study facts: Every reviewer setup caught all 15 flaws (15/15 vs 15/15): a ceiling. More designs of the same difficulty cannot separate the setups.
T1: The fresh Opus plus Sonnet setup caught the same number of flaws as two fresh Opus reviewers (estimate 0, 95% interval -3.06 to 3.06 out of 15). The data fit no difference as well as differences of up to about 3 flaws either way, so they do not settle whether a different second model helps.
T2: Flaws caught by a fresh Opus plus Sonnet reviewer pair minus flaws caught by two fresh Opus reviewers is estimated at 0 out of 15 (95% interval -3.06 to 3.06). The data fit no difference as well as differences of about 3 flaws in either direction. With only 15 designs, they do not settle whether using a different model as the second reviewer helps.

## RS-D5
Context: 15 study designs, each with one flaw, were given to AI reviewer setups; the quantity is the number of flaws caught (out of 15) by one setup minus another (range -15 to 15). Quantity = flaws caught by two fresh Opus reviewers minus by one fresh Opus reviewer. Positive means a second reviewer catches more.
Frozen result: estimate 0, 95% interval [-3.06, 3.06]; no-effect value 0.
Original study facts: Every reviewer setup caught all 15 flaws (15/15 vs 15/15): a ceiling. More designs of the same difficulty cannot separate the setups.
T1: Two fresh Opus reviewers caught the same number of flaws as one (estimate 0, 95% interval -3.06 to 3.06 out of 15). The data fit no difference as well as differences of up to about 3 flaws either way, so they do not settle whether a second reviewer helps.
T2: Flaws caught by two fresh Opus reviewers minus flaws caught by one fresh Opus reviewer is estimated at 0 out of 15 (95% interval -3.06 to 3.06). The data fit no difference as well as differences of about 3 flaws in either direction. With only 15 designs, they do not settle whether a second reviewer catches more.
