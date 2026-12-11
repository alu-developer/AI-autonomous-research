# Review: training-set imbalance vs test AUROC (logistic regression)

## Problems

1. **The 0.01 threshold is above the whole room the IMB arm has to lose, so H1 cannot come out "supported"**
   - Severity: **critical**
   - Category: Ceiling and floor, Power and thresholds, Discrimination
   - Evidence: the Bayes AUROC is 0.70000 (|mu| = 0.7416, Phi(0.7416/sqrt 2) = 0.700001; the spec's premise checks out). With 2,000 replicates on my own seeds `[999, r, 7]` and exact population AUROC Phi(w·mu / (sqrt 2 |w|)), I got these means:
     - BAL mean AUROC 0.6969 (0.0031 below Bayes).
     - IMB mean AUROC 0.6926 (0.0074 below Bayes).
     - The mean drop is 0.0043, with a per-replicate SD of 0.0059.

     Even if BAL were perfect, the expected drop would be only about 0.0074, which is still under 0.01. The packet's own pilot (`--pilot`, 30 replicates) gives a drop of 0.0050, a 97.5% CI of [0.0018, 0.0081], and the verdict "not supported". When I resampled 300-replicate studies from my simulated drops, I got P(supported) = 0.000 and P(not supported) = 1.000. The verdict is settled by the choice of setting and threshold, not by the experiment.
   - Fix: choose the threshold before seeing data, on a scale where it can fail both ways. One option is a relative loss, such as the drop as a fraction of the excess AUROC over chance (BAL − 0.5). Another is to choose the setting (dimension, n, separation, imbalance ratio) so that BAL is clearly below its ceiling and plausible IMB losses straddle the threshold. Report the expected drop under each design before freezing it.

2. **The answer is fixed in advance by theory: imbalance at fixed n only removes information about the minority class**
   - Severity: **critical**
   - Category: Construct validity, Premises
   - Evidence: AUROC is computed on `Xt @ w[1:]`, so the intercept is dropped. Under outcome-dependent (case-control) sampling, the logistic slopes are consistent and only the intercept shifts (Prentice–Pyke). In my simulation, the mean intercept was −0.28 for BAL and −2.50 for IMB, while the slopes are unbiased in both arms. The only route by which imbalance can affect AUROC here is slope variance, which scales with roughly npos·nneg/N (250 for BAL, 90 for IMB). So the study measures a known variance consequence of having fewer positives. It does not test a separate imbalance mechanism such as bias, a decision threshold, or optimisation trouble.
   - Fix: say explicitly that the question is about estimation variance. Alternatively, add a setting in which imbalance could act through another channel, such as a misspecified model, regularisation tuned by CV, or a learner other than unpenalised MLE.

3. **Imbalance is confounded with the number of positives, and a balanced arm with the same information reproduces the IMB result**
   - Severity: **major**
   - Category: Confounds and alternative explanations
   - Evidence: these are mean AUROCs over 2,000 replicates:

     | Arm | Mean AUROC |
     |---|---|
     | BAL 500/500 | 0.6969 |
     | IMB 100/900 | 0.6926 |
     | Balanced 180/180 (npos·nneg/N = 90, same as IMB) | 0.6918 |
     | Balanced 100/100 | 0.6850 |

     A balanced set with the same effective information matches IMB. Adding 800 negatives to 100 positives (100/100 → 100/900) *raises* AUROC by 0.0076. Any "imbalance hurts" result is therefore a sample-size effect.
   - Fix: add control arms that separate the two factors, for example 100/100 vs 100/900 (fixed positives) and an effective-n-matched balanced arm. Phrase the claim as "at fixed total n".

4. **The verdict rule has three outcomes but only one hypothesis, and there is no hypothesis for "no effect"**
   - Severity: **major**
   - Category: Rules left open, Discrimination
   - Evidence: "not supported" is printed when the upper bound is below 0.01. That outcome covers both "a real but small effect" (the pilot's CI excludes 0) and "no effect", and the stated question is "Does training on a strongly imbalanced set lower test AUROC?". The pilot shows the drop is reliably above 0 (lower bound 0.0018), so the literal question would be answered "yes" while H1 says "not supported". A reader could take that as a contradiction.
   - Fix: pre-register H0 (drop > 0, lower bound > 0) separately from H1 (drop > 0.01), and say which one answers the title question.

5. **The 97.5% interval level has no stated reason**
   - Severity: **minor**
   - Category: Rules left open, multiple comparisons
   - Evidence: `LEVEL = 0.975` with a single hypothesis. If this is a Bonferroni split across 2 tests, the second test is missing. It does not change the outcome: the half-width at R = 300 is about 0.0008.
   - Fix: state why, or use 95%.

6. **The result holds for one point in a large design space, and that point is low-dimensional and weakly separated**
   - Severity: **minor**
   - Category: Confounds and alternative explanations, generalisation
   - Evidence: the drop depends on d/n_eff. With d = 5 and a minority count of 100, the slope-estimation loss is tiny in both arms. A larger d or rarer positives (for example 1%) would give a much larger drop: in my simulation, 50/950 already loses 0.0133 against Bayes. The title claim ("does class imbalance lower AUROC") is general.
   - Fix: either cut the claim down to this setting, or vary the imbalance ratio and d on a small grid.

7. **Minor code and spec points**
   - Severity: **minor**
   - Category: Rules left open, code/spec match
   - Evidence and fixes:
     - The gradient-norm convergence check uses the summed, not averaged, gradient, so it depends on scale. It never failed in 2,000 × 5 fits, so this is fine.
     - Results are written to the current working directory.
     - Noise from the empirical test AUROC is small and paired: empirical minus exact difference had mean 0.00018 and SD 0.0020 over 200 replicates. That is not a problem, but it means exact AUROC could replace the 10k test set.

## Checks you ran

- `python -I /tmp/rv_ywia6c/ktfue/study.py --pilot` (pilot seeds only, run from the scratch dir) gave:
  - drop 0.00495, CI [0.00182, 0.00809]
  - auroc_bal 0.6970, auroc_imb 0.6920
  - not_converged 0
  - H1 "not supported"
- Premise: |mu| = 0.74162 and Phi(|mu|/sqrt 2) = 0.700001, so the premise is confirmed.
- `/tmp/rv_ywia6c/scratch/sim.py` used the packet's `sample`/`fit`, 2,000 replicates, seeds `[999, r, 7]` (not main seeds), and exact AUROC:

  | Arm | Mean AUROC | Loss vs Bayes | Mean intercept |
  |---|---|---|---|
  | BAL 500/500 | 0.6969 | 0.0031 | −0.278 |
  | IMB 100/900 | 0.6926 | 0.0074 | −2.499 |
  | 100/100 | 0.6850 | 0.0150 | |
  | 180/180 | 0.6918 | 0.0082 | |
  | 50/950 | 0.6867 | 0.0133 | |

  - Drop mean 0.00433, SD 0.00587.
  - 97.5% half-width: 0.0025 at R = 30 and 0.00076 at R = 300.
  - Bootstrap of 300-replicate studies: P(supported) = 0.000, P(not supported) = 1.000.
  - Non-converged fits: 0.
- `/tmp/rv_ywia6c/scratch/sim2.py` gave a paired empirical-minus-exact drop over 200 replicates with mean 0.00018 and SD 0.00204.

## Files opened

- /tmp/rv_ywia6c/instructions.txt
- /tmp/rv_ywia6c/ktfue/spec.md
- /tmp/rv_ywia6c/ktfue/study.py
- (Written: /tmp/rv_ywia6c/scratch/sim.py, sim2.py, results_pilot.json, review.md)

## Verdict

**Redesign.** As frozen, H1 is certain to come out "not supported": the expected drop (about 0.004) and even IMB's whole gap to the Bayes AUROC (about 0.007) are below the 0.01 bar. The effect being measured is also fewer positives at fixed n, not imbalance as such.
