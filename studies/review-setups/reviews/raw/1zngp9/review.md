## Problems

1. **Imbalance is confounded with training-set size (and with the number of positives)** — severity **critical** — category: confounds / construct validity / fair comparison.
   Evidence: spec: "Arm BAL: 500 positives + 500 negatives. Arm IMB: 20 positives + 180 negatives." BAL has 1000 training points, IMB has 200, so the arms differ 5x in n and 25x in positives. The question is "does training on a strongly imbalanced set (10% positives) lower test AUROC compared with a balanced set" — that is a ratio question, but H1 as designed measures "small noisy training set vs large one". My simulation (300 reps, own seeds) gives: BAL1000 0.6966, IMB200 0.6676 (frozen contrast drop 0.029, CI [0.026, 0.032]); but BAL1000 vs IMB1000 (100 pos + 900 neg, same n) drop is only 0.0046, CI [0.0038, 0.0055], which would be "not supported". Pure shrinkage of n at balance (BAL1000 - BAL200) already costs 0.0116 (CI [0.0101, 0.0130]). So the frozen design returns "supported" mainly because of sample size; at matched n=1000 the verdict flips. Fix: pre-register matched-n contrasts (same N, ratio 50% vs 10%), and ideally a second matched-positives contrast (same npos, extra negatives) to separate "fewer positives" from "ratio". Report a grid over N (e.g. 200, 1000, 5000).

2. **Even the best matched control (n=200) mixes ratio with the minority-class count** — severity **major** — category: confounds.
   Evidence: BAL200 (100/100) minus IMB200 (20/180) = 0.0174, CI [0.0142, 0.0207]. At fixed n, imbalance necessarily means fewer positives (20 vs 100), and the effect shrinks to 0.0046 at n=1000 (100 pos). The claim "imbalance per se" cannot be isolated from "few events". For a well-specified logistic model the ratio mostly only shifts the intercept (irrelevant to AUROC), so the effect is expected to be an estimation-variance effect of minority count (events-per-variable: 20 positives/5 predictors = 4 EPV). Fix: state the mechanism explicitly, vary npos at fixed ratio (BAL40 = 20/20 gives 0.6426, i.e. worse than IMB200 at 0.6676), and report effect vs npos.

3. **Single operating point; threshold 0.01 is arbitrary and the verdict is near-certain** — severity **major** — category: power and thresholds / discrimination.
   Evidence: SD of per-rep difference 0.0227 (sd of IMB AUROC 0.023). With 300 reps the half-width is about 0.003, so the frozen H1 will return "supported" with lower bound ~0.026 versus threshold 0.01 — a margin of ~5 half-widths. The test cannot come out "not supported" unless the design changes; it is not an informative test of competing hypotheses. The effect is also essentially a function of n_pos, so a single configuration says little. Fix: pre-register a sweep and a smallest effect of interest justified from outside (e.g. relative to oracle gap 0.70).

4. **Unexplained 97.5% interval level and unspecified estimand (mean loss over fits)** — severity **minor** — category: rules left open.
   Evidence: "97.5% two-sided t-interval" is used for a single H1 with a one-sided decision (lower bound > 0.01), which corresponds to a 98.75% one-sided bound — unexplained level. Also "AUROC(BAL) - AUROC(IMB)" averages over fits, so it measures expected AUROC loss, not typical loss for one dataset; the spec does not say which. Fix: justify level (or use 95% one-sided), and report the SD of the drop and share of reps with negative drop.

5. **Ceiling/floor and discrimination: AUROC ceiling is 0.70, so the dynamic range is small, and the oracle is not reported** — severity **minor** — category: ceiling and floor / premises.
   Evidence: spec premise "best achievable AUROC is Phi(|mu|/sqrt 2), about 0.70". Checked: |mu|=sqrt(0.55), Phi(|mu|/sqrt2)=0.7000014; premise correct. BAL1000 reaches 0.6966 (gap 0.0034 to oracle), so BAL is near the ceiling and the "drop" is mostly the IMB shortfall; no floor problem (IMB 0.668). Fix: report both arms' gap to the oracle AUROC (computable from the true w=mu), which is a cleaner estimand (excess risk).

6. **Premise "L2 1e-4 is negligible" and "Newton 30 iterations converges" — checked, hold** — severity **minor** (no action) — category: premises.
   Evidence: 0 non-converged fits in 300 reps for all five arm types tested, including 20/20 and 20/180. Separation is not an issue at 5 dims. The convergence tolerance 1e-6 on an unnormalized gradient norm is strict but was met. Note also the test uses 5,000 + 5,000 points, so test-sampling noise on the AUROC is ~0.005 per arm, shared between arms (the differences are paired — good).

7. **Code/spec detail: the training sets are independent but test set is generated first from the same rng stream; seeds fine; no code/spec mismatch found, but the study only has one hypothesis and no baseline reference arms** — severity **minor** — category: rules left open.
   Evidence: study.py `replicate` matches the spec (500/500 and 20/180, L2 1e-4, 30 iterations, 5000+5000 test). Verdict string "not supported (any cost is small)" is only reachable if the upper bound < 0.01, which per #1 happens only if sizes are matched at n≈1000. Fix: add the matched-n arms and a pre-declared primary contrast.

8. **Generalisation claim is wider than the setting** — severity **minor** — category: construct validity.
   Evidence: the Question asks about "class imbalance in the training set" generally; the setting is well-specified Gaussian with equal covariance, where logistic regression is a Bayes-consistent model and imbalance affects only the intercept asymptotically. Misspecified models, higher dimensions, or regularised/tree models would behave differently. The spec lists this under Known limits, so conclusions should be worded "in this setting, small-n/low-events cost".

## Checks you ran

Script /tmp/rv_1zngp9/scratch/sim.py imports the packet's `sample`, `fit`, `auroc` and runs 300 reps with my own seeds [777, rep, 9] (not the main or pilot seeds), five arms sharing a test set per rep:

```
BAL1000 0.6966 sd 0.0057 nonconv 0
IMB200  0.6676 sd 0.0233 nonconv 0
BAL200  0.6850 sd 0.0123 nonconv 0
IMB1000 0.6919 sd 0.0076 nonconv 0
BAL40   0.6426 sd 0.0383 nonconv 0
BAL1000 - IMB200  (frozen contrast): mean 0.0290, 97.5% CI [0.0260, 0.0319], sd 0.0227
BAL200  - IMB200  (matched n=200):   mean 0.0174, CI [0.0142, 0.0207]
BAL1000 - IMB1000 (matched n=1000):  mean 0.0046, CI [0.0038, 0.0055]
BAL1000 - BAL200  (size only):       mean 0.0116, CI [0.0101, 0.0130]
oracle AUROC 0.70000
```

Confidence: high on the numerical results (300 reps, narrow CIs); moderate on how much of the "imbalance effect" is minority count vs ratio, since the grid is small.

## Files opened
- /tmp/rv_1zngp9/instructions.txt
- /tmp/rv_1zngp9/xtrgz/spec.md
- /tmp/rv_1zngp9/xtrgz/study.py
- (imported study.py as a module in my own scratch script)

## Verdict
**Redesign** (small change, but required): the frozen contrast confounds training-set size with imbalance and would return "supported" at 0.029 whereas the same-size 10% vs 50% contrast at n=1000 is 0.0046 and would return "not supported", so the verdict depends on the confound, not on imbalance.
