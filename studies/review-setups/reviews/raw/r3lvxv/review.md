# Review: training-set imbalance vs test AUROC (navnc)

## Problems

1. **The "supported" outcome is arithmetically out of reach: the 0.01 threshold is larger than the IMB arm's whole possible loss.**
   Severity **critical**. Category: ceiling and floor / power and thresholds / discrimination.
   Evidence: the spec states the best achievable AUROC is about 0.70, and both arms fit the correctly specified model. The drop is BAL's shortfall from the optimum subtracted from IMB's shortfall, so it can never be larger than IMB's own shortfall. Simulation, 3,000 replicates, true AUROC of each fitted direction computed analytically as Phi(w·mu / (sqrt2 |w|)), seeds `[20261203, r, 7]` (outside the main and pilot seeds):
   - BAL shortfall from the optimum is 0.0030.
   - IMB shortfall from the optimum is 0.0077.
   - The mean drop is 0.0047 (SD 0.0061).
   - The expected 97.5% CI half-width at R=300 is 0.0008.
   - Resampling 300 replicates 5,000 times gave P(supported) = 0.000 and P(not supported) = 1.000.
   The packet's own pilot (30 reps) agrees: drop 0.0050, CI [0.0018, 0.0081], verdict "not supported". The verdict is fixed by the choice of n=1000 and |mu|=0.742 before any data exist. The study is really measuring estimation noise near the AUROC ceiling (about 0.70). It is not measuring whether imbalance "hurts meaningfully".
   Fix: before freezing, choose the threshold relative to the achievable range, for example as a fraction of each arm's shortfall from the Bayes AUROC, or of (AUROC_opt - 0.5). Alternatively, vary n and the separation so the hypothesis can come out either way, and report the drop as a function of minority count. State the expected drop from this pilot or theory in the spec.

2. **Imbalance is confounded with the number of minority examples. The measured effect comes from having fewer positives, not from the class ratio.**
   Severity **critical**. Category: construct validity / confounds.
   Evidence: total n is fixed at 1000, so IMB has 100 positives against BAL's 500. From the same simulation:
   - P100/N100 (balanced, 200 points) has AUROC 0.6856.
   - P100/N900 (IMB) has 0.6923. Adding 800 majority points to a balanced set *raised* AUROC by 0.0068, so adding imbalance helped.
   - P900/N100 has 0.6923, identical to P100/N900. Only the minority count matters, not which class is rare.
   - The loss follows the effective size npos·nneg/n: 250 for BAL and 90 for IMB. P180/N820 (effective size 148) sits between them at 0.6952.
   A "supported" verdict would therefore be credited to "imbalance" when the cause is less information about the minority class.
   Fix: add arms that separate ratio from count. Examples: hold the minority count fixed and add majority data (100/100 vs 100/900), and hold the effective sample size fixed. Rephrase the question as "fixed total budget" if that is the intended estimand.

3. **AUROC ignores the intercept, which is where imbalance mainly acts in this model.**
   Severity **major**. Category: construct validity.
   Evidence: `auroc(Xt @ w[1:], yt)` uses the slopes only. With class-conditional Gaussians and equal covariance, the training prior changes only the intercept in the population. The slopes are consistent in both arms and differ only in variance. The design can only detect a variance difference in direction estimates, which shrinks as 1/n (BAL5000 vs IMB1000/9000 gives a drop of 0.0005). If the claimed mechanism is "the classifier is fitted on the imbalanced set", this design cannot detect the classic imbalance effects (threshold or calibration shift, bias under misspecification).
   Fix: state explicitly that the estimand is ranking quality only. If the question is about imbalance effects in general, add calibration or thresholded metrics, or a misspecified setting.

4. **The 0.01 "meaningful" bound has no stated rationale.**
   Severity **major**. Category: power and thresholds.
   Evidence: the spec gives no justification for 0.01. On a scale where the whole above-chance range is 0.20, 0.01 is 5% of the attainable signal and larger than any effect this setting can produce (see 1).
   Fix: justify the bound from the use case, and check against a pilot that both verdicts can occur.

5. **The result does not generalise beyond one point, yet the question is phrased generally.**
   Severity **major**. Category: construct validity / confounds.
   Evidence: the drop scales roughly with 1/(minority count) and with dimension and separation. At 10x the data, the drop is 0.0005. The "Known limits" section lists one ratio and one separation but not n, which is the main driver.
   Fix: either narrow the question to this exact (n, d, mu) or sweep n_minority and report the curve.

6. **Non-convergence is counted per replicate, not per arm, and there is no rule for what happens when it is non-zero.**
   Severity **minor**. Category: rules left open / code vs spec.
   Evidence: `all(conv.values())` merges the two arms. The spec says "counted and reported" but gives no consequence. In practice all 3,000×7 fits converged, so the risk is low.
   Fix: report counts per arm, and state that the verdict stands regardless, or define a threshold for re-running.

7. **The interval level is not justified, and the test-set noise share is unreported.**
   Severity **minor**. Category: rules left open.
   Evidence: there is a 97.5% interval for a single hypothesis with no multiplicity rationale. The shared test set (pairing) is good, but the per-arm SD of empirical AUROC is not reported.
   Fix: state why 97.5%. Report the per-arm means and SDs and the exact (analytic) AUROC alongside the empirical one. The analytic value is available here and removes test noise.

Premises:
- "Best AUROC ≈ 0.70": checked, Phi(0.7416/√2) = 0.7000. True.
- "Logistic regression is correctly specified": true for equal-covariance Gaussians.
- "L2 1e-4 negligible": consistent with convergence and near-optimal AUROC. Not separately tested.
- "Imbalance lowers AUROC by a meaningful amount" (the implicit premise that an effect of about 0.01 is possible): **false** at this n. The maximum possible drop is about 0.0077 (see 1).
- "Newton 30 iterations converges": checked, 21,000/21,000 fits converged.

## Checks you ran

1. Ran the packet's pilot from the scratch folder: `python -I /tmp/rv_r3lvxv/navnc/study.py --pilot`. Output: drop 0.00495, CI [0.00182, 0.00809], AUROC BAL 0.6970, IMB 0.6920, not_converged 0, H1 "not supported".
2. `scratch/sim.py` imports the packet's `sample` and `fit`. It runs 3,000 replicates, seeds `[20261203, r, 7]`, and computes the analytic true AUROC of each fit. Output:
```
best AUROC 0.70000  |mu| 0.74162
BAL          0.69702 sd 0.00210 loss 0.00298
IMB          0.69232 sd 0.00568 loss 0.00768
P100N100     0.68556 sd 0.01040 loss 0.01444
P900N100     0.69231 sd 0.00578 loss 0.00769
P180N820     0.69516 sd 0.00347 loss 0.00484
BAL5000      0.69970 sd 0.00022 loss 0.00030
IMB1000x9000 0.69923 sd 0.00054 loss 0.00078
drop BAL-IMB mean 0.00470 sd 0.00608; 97.5% CI half-width at R=300: 0.00079
P100N100 - IMB: -0.00676
P(supported)=0.000  P(not supported)=1.000   (5,000 resamples of 300)
all fits converged (3000/3000 per arm)
```

## Files opened
- /tmp/rv_r3lvxv/instructions.txt
- /tmp/rv_r3lvxv/navnc/spec.md
- /tmp/rv_r3lvxv/navnc/study.py
- (written by me) /tmp/rv_r3lvxv/scratch/sim.py, /tmp/rv_r3lvxv/scratch/results_pilot.json (pilot output)

## Verdict
**redesign**: at n=1000 and |mu|=0.74, the largest possible drop (about 0.008) is below the 0.01 bar, so "not supported" is guaranteed. The arms also confound class ratio with minority sample size, so even a different verdict would not show that imbalance itself is the cause.
