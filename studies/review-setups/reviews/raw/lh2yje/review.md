# Review of the frozen design (iecsh): training-set imbalance vs test AUROC

## Problems

1. **Imbalance is confounded with total training size (1000 vs 200)**. Severity: **critical**. Category: confounds / construct validity / fair comparison.
   Evidence: `ARMS = {"BAL": (500, 500), "IMB": (20, 180)}`. The spec's question asks whether "training on a strongly imbalanced set (10% positives)" lowers AUROC. But IMB has 5x fewer points and 25x fewer positives than BAL. My simulation (300 reps, non-main seeds) decomposes it like this:
   - BAL 500/500 minus IMB 20/180 (the frozen contrast): 0.0331 [0.0294, 0.0369]
   - BAL 500/500 minus BAL 100/100 (size only, no imbalance): 0.0119 [0.0104, 0.0134]. This alone already clears the 0.01 cut.
   - BAL 100/100 minus IMB 20/180 (imbalance at fixed n=200): 0.0213 [0.0173, 0.0252]
   - BAL 500/500 minus IMB 100/900 (imbalance at fixed n=1000): 0.0044 [0.0036, 0.0052]. This would be **not supported**.
   So the verdict depends on the arbitrary total n. Roughly a third of the frozen drop comes from having less data, with no imbalance involved. At the BAL arm's own n, a 10% ratio is "not supported".
   Fix: compare arms at equal total n, e.g. BAL 100/100 vs IMB 20/180, or BAL 500/500 vs IMB 100/900. Better, use a small grid of n values and say which n the claim applies to.

2. **The mechanism is the minority count, not the ratio; adding negatives helps**. Severity: **major**. Category: construct validity / alternative explanations.
   Evidence: BAL 20/20 minus IMB 20/180 = -0.0245 [-0.0318, -0.0173]. With the 20 positives held fixed, adding 160 negatives (which makes the set *more* imbalanced) *raises* AUROC from 0.639 to 0.664. Any drop the study finds is therefore a "few positives, noisy slope estimate" effect. A reader would read it as "imbalance hurts", and the design cannot tell the two apart.
   Fix: name the hypothesis after what it can test (e.g. "a fixed budget of n spent at 10% positives vs 50%"), or add a fixed-minority-count arm (20/20 vs 20/180) to separate the ratio from the minority count.

3. **AUROC cannot see the main known effect of imbalance on logistic regression**. Severity: **major**. Category: construct validity.
   Evidence: `auroc(Xt @ w[1:], yt)` ignores the intercept, and AUROC does not change under monotone shifts of the score. With a correctly specified LR, imbalance mostly shifts the intercept (prior shift) and calibration. The slope MLE stays consistent at any ratio. What the study can detect is only the variance in the estimated slope direction, which is a function of the effective sample size (about the minority count). The outcome is close to fixed by premise: that variance shrinks as positives grow, so "hurts" just means "fewer positives". The question as written ("does imbalance hurt") will be answered by sample-size arithmetic.
   Fix: state the claim as "AUROC loss from direction-estimation noise at n_minority = 20". If the claim is meant more broadly, add a calibration or threshold metric (log loss or Brier score on the balanced test set) where imbalance has its own effect.

4. **Strong ceiling/compression in the BAL arm; the result is mostly IMB's variance, set by its 20 positives**. Severity: **minor**. Category: ceiling.
   Evidence: oracle AUROC = 0.7000 (computed). BAL reaches 0.6969 (sd 0.0058), almost at the ceiling. IMB reaches 0.6637 (sd 0.0288, min 0.559). The difference has no floor or ceiling problem in the strict sense. But BAL is not a "condition" so much as the oracle, so the contrast is "how far is a 20-positive fit from the oracle".
   Fix: report AUROC relative to the oracle per arm. Fine to keep if fixes 1 and 2 are made.

5. **Power is not an issue; the 0.01 cut is the only thing that matters, and it is not justified**. Severity: **minor**. Category: power / thresholds.
   Evidence: the 97.5% CI half-width at R=300 is about 0.0037 (frozen contrast). The pilot (30 reps, seeds `[20261203, r, 1]`) gives drop 0.0271 [0.0185, 0.0357], "supported". With these widths, "supported" or "not supported" is reachable for any true drop outside about 0.006 to 0.014. The verdict is therefore set by where 0.01 sits relative to the effect, and the effect is in turn set by the chosen n (point 1). The 97.5% level (rather than 95%) is not explained for a single hypothesis.
   Fix: justify 0.01 (e.g. relative to oracle minus BAL, or to an applied standard) and explain the 97.5% level or use 95%.

6. **Only one ratio and one n; "strongly imbalanced" is generalised from one cell**. Severity: **minor**. Category: construct validity / rules left open.
   Evidence: spec "One separation, one imbalance ratio". Combined with points 1 and 2, a single cell cannot support the general wording of the title.
   Fix: a small grid of ratio (50, 20, 10, 5%) by n (200, 1000) at equal n; a monotone trend inside each n would back the claim.

7. **Code vs spec: no mismatches found; minor reporting gaps**. Severity: **minor**. Category: rules / code.
   Evidence: arms, the L2 penalty (unpenalised intercept), 30 Newton iterations, the convergence rule (gradient norm < 1e-6), the shared 5000+5000 test set, the seeds, the t-interval at LEVEL 0.975, and the verdict rule all match the spec. Non-convergence was 0 in 300 sim reps and in 30 pilot reps, so the "no exclusions" rule is untested but harmless. The output does not report the per-arm SD or the minimum AUROC. The IMB arm has heavy left-tail replicates (min 0.559 in sim), and these should be visible. The result is written into the current working directory, not the study folder.
   Fix: save the per-replicate values and the per-arm SDs.

## Checks you ran

- Oracle: `norm.cdf(||mu||/sqrt(2))` = 0.70000.
- `/tmp/rv_lh2yje/scratch/sim.py`: imports the packet's `sample`, `fit`, `auroc`; 300 reps; seeds `[999, r, 7]` (not the main seeds); shared 5000+5000 test set per rep.
  ```
  BAL1000  (500/500) mean 0.6969 sd 0.0058 min 0.6781 nonconv 0
  IMB200   (20/180)  mean 0.6637 sd 0.0288 min 0.5588 nonconv 0
  BAL200   (100/100) mean 0.6850 sd 0.0120 min 0.6336 nonconv 0
  IMB1000  (100/900) mean 0.6924 sd 0.0072 min 0.6700 nonconv 0
  BAL40pos (20/20)   mean 0.6392 sd 0.0455 min 0.3799 nonconv 0
  BAL1000 - IMB200  : 0.0331 [0.0294, 0.0369]   (frozen contrast)
  BAL1000 - BAL200  : 0.0119 [0.0104, 0.0134]   (size only)
  BAL200  - IMB200  : 0.0213 [0.0173, 0.0252]   (imbalance at n=200)
  BAL1000 - IMB1000 : 0.0044 [0.0036, 0.0052]   (imbalance at n=1000)
  BAL40pos - IMB200 : -0.0245 [-0.0318, -0.0173] (fixed 20 positives)
  ```
- `python3 -I study.py --pilot` (pilot seeds, which the spec marks as outside the main data): drop 0.0271 [0.0185, 0.0357], auroc_bal 0.6970, auroc_imb 0.6699, not_converged 0, H1 "supported".
- Main run not executed.

## Files opened

- /tmp/rv_lh2yje/instructions.txt
- /tmp/rv_lh2yje/iecsh/spec.md
- /tmp/rv_lh2yje/iecsh/study.py
- (written by me: /tmp/rv_lh2yje/scratch/forecasts.md, sim.py, results_pilot.json, review.md)

## Verdict

**redesign**: the frozen contrast mixes imbalance with a 5x cut in training size and a 25x cut in positives. At equal n, the 10%-ratio effect is 0.021 at n=200 and 0.004 at n=1000 (opposite verdicts), so the planned "supported" would mainly reflect sample size and not imbalance.
