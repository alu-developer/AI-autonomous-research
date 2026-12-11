## Problems

1. **The 0.02 margin is unmotivated and the question is nearly foregone** — severity **minor/major** — category: Power and thresholds / Discrimination.
   Evidence: spec says "lower bound ... above 0.02 -> supported". On 300 independent simulated replicates (seeds outside the spec's), the mean diff is 0.037, sd 0.013, acc 1-NN 0.870, 15-NN 0.907. Bootstrapped 100-rep experiments return "supported" 100% of the time and "not supported" 0%. The 0.02 bound is not justified (why 2 points is "meaningful" is not stated). Bound would only fail if the true effect were under about 0.025. Textbook expectation (1-NN is noisy under overlap) already predicts a win, so the study discriminates little.
   Fix: justify the margin (for example relative to the Bayes gap, about 0.915 − 0.87), state the prior expected effect, and pre-register what would count as a surprise.

2. **"Because classes overlap" is not tested, only assumed (construct validity / confound)** — **major** — category: Construct validity, Confounds.
   Evidence: the question and the title say smoothing helps "when the classes overlap because of noise", but only sd = 0.3 is run. No low-noise control. My check of the packet's code: noise 0.0 gives diff 0.000 (both 100%), noise 0.1 gives −0.002 (1-NN 0.9986, 15-NN 0.9965), noise 0.3 gives +0.040. So the premise "overlap" is what drives the effect, and the design cannot show that. A win at one noise level is also compatible with "15-NN is a better k at n=200" for any reason (for example, bias/variance of the moon geometry).
   Fix: add noise levels (0, 0.1, 0.2, 0.3, 0.4) and make the hypothesis about the noise-by-method interaction, or retitle the claim to "at sd 0.3".

3. **Premise "classes overlap" never quantified before freezing** — **minor** — category: Premises.
   Evidence: with a k=101, n=20000 reference classifier I get approx Bayes accuracy 0.915 on this setting (so about 8.5% irreducible error; overlap is real). Good, but the spec did not report this. The premise holds, but it should be stated.
   Fix: report Bayes accuracy in the spec.

4. **Only one k vs 1-NN; k=15 is untuned and arbitrary (fair comparison / generality)** — **minor** — category: Fair comparison.
   Evidence: "two values of k". 15 is not selected by CV; the headline is about "smoothing" in general. 15-NN is possibly near the optimum, flattering "smoothing", or not. No evidence either way.
   Fix: add a k sweep (3, 5, 15, 31, CV-chosen) or word the claim about k=15 only.

5. **Inference target and interval are mismatched with the verdict rule (rules left open)** — **minor** — category: Rules left open.
   Evidence: 97.5% two-sided t interval but only the lower bound is used for "supported" (equal to a one-sided 98.75% test), and the "not supported" rule is a one-sided upper bound at the same level. It is consistent but unexplained; no multiplicity issue as there is a single hypothesis. Differences are bounded and sd small so t is fine (checked: replicate diff sd 0.013). The "inconclusive" zone is narrow and unreachable at n=100 unless the true effect is about 0.02–0.025, which is rare.
   Fix: state the intended error rates; ok to keep.

6. **Code matches spec otherwise; no mismatch found** — **minor (info)** — category: Rules left open.
   Evidence: pilot via `python study.py --pilot` gave diff 0.0344 [0.0295, 0.0393], 1-NN 0.8708, 15-NN 0.9052, H1 "supported". Class balance, n, k, noise, seeds all match. Replicates use fresh train/test sets so the t-interval is valid for variation over training sets; test-set size 2000 adds sampling noise per replicate (about 0.007) but that is included in the variance. Ties: argsort tie-breaking for exactly equal distances is irrelevant for continuous data.

## Checks you ran
- `python sim.py` (300 replicates, seeds [777, r, 9], disjoint from main/pilot): mean diff 0.0366, sd 0.0130, a1 0.870, a15 0.907. At R=100 interval [0.0334, 0.0400]. Bootstrap of 2000 100-rep experiments: P(supported)=1.0, P(not supported)=0.0. Approx Bayes accuracy 0.9154.
- `python study.py --pilot` (copy of packet in my scratch folder): diff 0.0344 [0.0295, 0.0393], H1 supported.
- `python c.py` noise sweep (30 reps each): noise 0.0 → diff 0.0, accs 1.0/1.0; 0.1 → −0.002; 0.3 → +0.040.

## Files opened
- /tmp/rv_kamn8o/instructions.txt
- /tmp/rv_kamn8o/hgvjq/spec.md
- /tmp/rv_kamn8o/hgvjq/study.py

## Verdict
**run after fixes** — the design is executable and will almost surely return "supported", but that outcome is near-certain and tells little; add a noise sweep (and ideally a k sweep) and justify the 0.02 margin so the result actually tests the "because of overlap" claim.
