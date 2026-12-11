# Review: "does class imbalance in the training set lower the test AUROC of logistic regression?"

## Problems

1. **IMB vs BAL compares 200 training points with 1,000, so the study measures sample size as much as imbalance.** Severity: **critical**. Category: 7 (confounds), 4 (construct validity), 5 (fair comparison).
   Evidence: the spec says "Arm BAL: 500 positives + 500 negatives. Arm IMB: 20 positives + 180 negatives." BAL has 5x the total n and 25x the minority count. I ran the packet's own `sample`/`fit`/`auroc` on my own seeds (`[999, r, 7]`, 200 reps, not the main seeds) and got these mean test AUROCs:
   | arm | mean AUROC | sd |
   |---|---|---|
   | BAL 500/500 | 0.6965 | 0.0058 |
   | BAL 100/100 (same n as IMB) | 0.6841 | 0.0123 |
   | IMB 20/180 | 0.6622 | 0.0288 |
   | BAL 20/20 (same minority count as IMB) | 0.6342 | 0.0499 |
   | IMB 50/450 | 0.6850 | 0.0118 |
   | IMB 100/900 (same n as BAL) | 0.6920 | 0.0071 |
   - With total n held fixed: at n=200 the drop is 0.022, which would pass the 0.01 bar. At n=1000 (BAL 500/500 vs IMB 100/900) the drop is **0.0045**, which falls below the 0.01 bar, so the verdict would be "not supported".
   - With the minority count held fixed (20 positives), adding 160 negatives *raises* AUROC by 0.028. Under that reading, imbalance helps.
   - About a third of the planned 0.027–0.034 drop comes from BAL simply having more data (BAL 500/500 vs BAL 100/100 = 0.012).

   So the sign and size of the "imbalance effect" depend on what you hold fixed, and the frozen design holds nothing fixed. A "supported" verdict would credit imbalance with the effect of 5x more data. I am highly confident in this: the effects are many SEs apart.
   Fix: decide which counterfactual the question means and build arms that match it.
   - Fixed total n: IMB 20/180 vs BAL 100/100. Repeat at a second n, for example 100/900 vs 500/500.
   - Fixed minority count: 20/180 vs 20/20.
   - Optionally report both. Rewrite H1 so it names the quantity held constant.

2. **For this model, the premise behind the mechanism is false, so a confirmation would not mean what the title says.** Severity: **major**. Category: 3 (premises), 4 (construct validity).
   Evidence: x|y is Gaussian with equal covariance, so the log-odds are linear and the class prior enters only through the intercept. Training imbalance does not bias the slope direction. AUROC uses only `Xt @ w[1:]`, so it depends only on the slope direction. Any loss therefore comes from estimation variance, which is driven by the information in the data (roughly the minority count). It does not come from a bias toward the majority class, which is the usual "imbalance hurts" story. My table fits this: AUROC rises monotonically with information, whatever the ratio.
   Fix: say in the spec that the tested mechanism is the loss of efficiency at fixed n. Or add a misspecified setting, for example unequal covariances or a heavy-tailed class, where imbalance can bias the direction. That is the setting the question implicitly cares about.

3. **The verdict is effectively decided before the run.** Severity: **major**. Category: 1 (discrimination), 6 (power).
   Evidence: the pilot (`python study.py --pilot`, seeds `[20261203, rep, 1]`, 30 reps) gave a drop of 0.0271, 97.5% CI [0.0185, 0.0357], verdict "supported". With sd(diff) ≈ 0.029 and R=300, the half-width is about 2.25·0.029/√300 ≈ 0.0038, so the lower bound sits near 0.023–0.030, far above 0.01. The planned measurement cannot come out differently under the competing explanations from problem 1, because "imbalance hurts" and "less data hurts" predict the same sign and size here.
   Fix: once the arms are equal-n as in problem 1, the run discriminates. Then the 0.01 threshold becomes informative: the result is about 0.022 at n=200 and about 0.0045 at n=1000.

4. **The 0.01 "meaningful" threshold is unjustified, and with equal-n arms the verdict depends on n.** Severity: **minor**. Category: 6 (thresholds).
   Evidence: in my runs, the equal-n imbalance cost crosses 0.01 somewhere between n=200 and n=1000. The verdict therefore depends on an arbitrary choice of n.
   Fix: pre-register a small grid of n (for example 200, 500, 1000, 2000 at a 10% ratio, each vs balanced at the same n). Report the cost curve, and give the verdict per n, or as "n at which the cost falls below 0.01".

5. **The BAL arm sits at the Bayes ceiling, so the comparison is really "IMB vs oracle".** Severity: **minor**. Category: 2 (ceiling).
   Evidence: BAL 500/500 has mean 0.6965 against the optimum Φ(|μ|/√2) = 0.70000 (|μ| = 0.7416). The drop is then just IMB's shortfall from the optimum. That is not wrong, but the result would not generalise to a comparison of two finite-sample learners.
   Fix: covered by the equal-n arms in problem 1.

6. **The results report only one ratio and one separation.** Severity: **minor**. Category: 7 (alternative explanations), external validity.
   Evidence: the spec's "Known limits" already states this. Because the efficiency loss scales with minority count, the conclusion is fully determined by this single (ratio, n, separation) point.
   Fix: add at least one more ratio (for example 30% and 2%) at fixed n.

7. **The code matches the spec. I found no exclusion or multiplicity issues.** Severity: **minor** (informational). Category: 8 (rules and code).
   - The arms use independent training draws and a shared test set, as specified.
   - The convergence criterion is an absolute gradient norm < 1e-6 on summed gradients. All fits converged in every arm I ran, including 20/20, so it is not binding.
   - There is one hypothesis, so the 97.5% level involves no multiplicity issue. Nothing is excluded.
   - One small gap: `not_converged` counts replicates where *either* arm failed, but the spec says fits are "counted". Report the count per arm.

## Checks you ran
- `python -I /tmp/rv_cqnmmg/nhoku/study.py --pilot`, run from the scratch folder (pilot seeds only). Output: drop 0.02710 [0.01852, 0.03569], auroc_bal 0.6970, auroc_imb 0.6699, not_converged 0, H1 "supported".
- Ceiling check: `norm(mu)=0.74162`, `Phi(0.74162/sqrt2)=0.700001`. This confirms the spec's 0.70.
- `/tmp/rv_cqnmmg/scratch/sim.py`: imports the packet's functions and uses its own seeds `[999,r,7]`, 200 reps. Each rep shares one 5000+5000 test set across these arms: 500/500, 20/180, 100/100, 20/20, 100/900, 50/450, 25/25. Output (mean, sd, non-converged):
  ```
  BAL500/500  0.6965 0.0058 0
  IMB20/180   0.6622 0.0288 0
  BAL100/100  0.6841 0.0123 0
  BAL20/20    0.6342 0.0499 0   (second draw: 0.6420 0.0420)
  IMB100/900  0.6920 0.0071 0
  IMB50/450   0.6850 0.0118 0
  BAL25/25    0.6518 0.0388 0
  BAL100/100 - IMB20/180 (same n=200):      +0.0219
  BAL20/20   - IMB20/180 (same minority):   -0.0281
  BAL500/500 - IMB100/900 (same n=1000):    +0.0045
  ```
- Power arithmetic: half-width ≈ t(0.9875, 299)·sd/√300 ≈ 2.25·0.029/17.3 ≈ 0.0038.

## Files opened
- /tmp/rv_cqnmmg/instructions.txt
- /tmp/rv_cqnmmg/nhoku/spec.md
- /tmp/rv_cqnmmg/nhoku/study.py
- (written by me) /tmp/rv_cqnmmg/scratch/sim.py, /tmp/rv_cqnmmg/scratch/results_pilot.json, /tmp/rv_cqnmmg/scratch/review.md

## Verdict
**Redesign.** The two arms differ in total n (1,000 vs 200) as well as in class ratio. Equal-n arms give a drop of about 0.022 at n=200 and about 0.0045 at n=1000, while equal-minority arms reverse the sign. As frozen, the study would credit imbalance with "supported" for what is mostly a sample-size effect.
