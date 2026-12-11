# Review: training-set imbalance vs test AUROC (logistic regression)

## Problems

1. **Imbalance is confounded with total training size (1000 vs 200), so H1 cannot isolate imbalance**
   - Severity: **critical**
   - Category: construct validity (4) and confounds (7)
   - Evidence: the spec sets "Arm BAL: 500 positives + 500 negatives. Arm IMB: 20 positives + 180 negatives", and the code has `ARMS = {"BAL": (500, 500), "IMB": (20, 180)}`. The arms differ in total n by a factor of 5 and in positives by a factor of 25. I ran the packet's own `sample`/`fit`/`auroc` functions over 300 replicates with my own seeds (not the main seeds), adding control arms:
     - BAL1000 0.6972, BAL200 (100/100) 0.6852, IMB200 (20/180) 0.6667, IMB1000 (100/900) 0.6931, BAL40 (20/20) 0.6410.
     - BAL1000 − IMB200 (the frozen contrast) = 0.0305 [0.0268, 0.0341].
     - BAL1000 − BAL200 (sample size alone, no imbalance) = 0.0120 [0.0104, 0.0136]. That is already above the 0.01 threshold, so a "supported" verdict would come out even with no imbalance at all.
     - BAL200 − IMB200 (imbalance at fixed n = 200) = 0.0185 [0.0145, 0.0225].
     - BAL1000 − IMB1000 (imbalance at fixed n = 1000) = 0.0041 [0.0033, 0.0049]. Under the frozen rule this would be "not supported".
     - BAL40 − IMB200 (fixed 20 positives, then adding negatives) = −0.0257. Adding majority-class data *raises* AUROC.
   - So the sign and size of the "imbalance effect" depend on what is held fixed: total n, the number of positives, or neither. The frozen design holds neither, and about 40% of its predicted drop comes from sample size alone.
   - Fix: hold total n fixed (e.g. 500/500 vs 100/900, and/or 100/100 vs 20/180), and add a fixed-positives contrast (20/20 vs 20/180). Pre-register which contrast H1 is about. Better, cross ratio × n in a small grid, because the effect shrinks quickly with n (0.0185 at n = 200 vs 0.0041 at n = 1000).

2. **The verdict is a foregone conclusion under the frozen design (no discrimination)**
   - Severity: **major**
   - Category: discrimination (1) and power (6)
   - Evidence:
     - The packet's own pilot (`python study.py --pilot`, 30 reps) returns drop 0.0271 [0.0185, 0.0357] and H1 "supported".
     - My 300-replicate run gives a lower bound of 0.0268, and the per-replicate SD is 0.028, so the 97.5% half-width at R = 300 is about 0.004.
     - Given point 1, "supported" is guaranteed whether or not imbalance as such matters. No plausible outcome of the main run reaches the other branches of the rule.
   - Fix: after fixing point 1, re-derive the expected effect for the controlled contrast and pick R from that.

3. **For a correctly specified logistic model, the claimed mechanism cannot act on AUROC; only effective sample size can**
   - Severity: **major**
   - Category: construct validity (4)
   - Evidence:
     - AUROC is computed on `Xt @ w[1:]`, so the intercept is dropped. Under the logistic model, imbalance mainly shifts the intercept (the prior log-odds), and that shift cannot change a ranking.
     - What remains is the variance of the slope estimate, which is driven mostly by the number of minority-class points (roughly, Fisher information ∝ n·p(1−p)).
     - A "supported" result therefore means "fewer informative points give noisier slopes". It does not mean that the classifier is biased toward the majority class, which is the usual reading of "imbalance hurts".
   - Fix: state the hypothesis as an information/variance effect, or compare against an arm with matched information (e.g. matched n·p(1−p)). Also report slope-direction error (e.g. the angle between ŵ and mu) to show the mechanism directly.

4. **The 0.01 "meaningful" threshold is not justified, and the verdict depends on the arbitrary n**
   - Severity: **minor**
   - Category: power and thresholds (6)
   - Evidence: the spec gives no rationale for 0.01. As point 1 shows, the same ratio gives 0.0185 or 0.0041 depending on n, which is either side of the threshold.
   - Fix: justify the threshold relative to the oracle gap (0.70 − AUROC) or to the sampling SD, and report the effect as a function of n.

5. **The mean of a skewed drop distribution is the only summary, and convergence is not reported per arm**
   - Severity: **minor**
   - Category: rules left open (8)
   - Evidence:
     - The IMB per-replicate AUROC SD is 0.028 vs 0.006 for BAL, so occasional poor fits in the low-n arm dominate the tail.
     - `not_converged` counts replicates where either arm failed, not per arm. It was 0 in every arm in my run, so this is low risk.
   - Fix: also report the median and the per-arm convergence counts.

6. **"Known limits" omits the main limitation**
   - Severity: **minor**
   - Category: confounds (7)
   - Evidence: the limits list "one imbalance ratio" but not the unequal training sizes.
   - Fix: add it, or remove the confound as in point 1.

Premises checked:
- Oracle AUROC is about 0.70: Phi(0.742/√2) = 0.7000, and the empirical value with the true mu is 0.704. **OK.**
- There is no ceiling or floor: BAL is about 0.697 and IMB about 0.667, both well inside (0.5, 1). **OK.**
- Newton converges in 30 iterations: 0 non-convergences out of 1,500 fits across five arms. **OK.**
- L2 = 1e-4 is negligible: plausible at these n. Not separately checked.
- The code matches the spec (seeds, 97.5% t-quantile `ppf(0.9875)`, verdict rule, shared test set): **yes.**

## Checks you ran

```
cp tpeih/study.py scratch/study_copy.py; python study_copy.py --pilot
-> drop 0.0271 [0.0185, 0.0357], auroc_bal 0.6970, auroc_imb 0.6699, not_converged 0, H1 "supported"

scratch/arms.py: 300 reps, seeds [999, r] (not main seeds), packet's sample/fit/auroc, shared 5000+5000 test set
oracle AUROC 0.7042 (empirical), 0.7000 (formula)
BAL1000 0.6972 sd 0.0057 | IMB200 0.6667 sd 0.0283 | BAL200 0.6852 sd 0.0128 | IMB1000 0.6931 sd 0.0075 | BAL40 0.6410 sd 0.0423 ; all noconv 0
BAL1000-IMB200  0.0305 [0.0268, 0.0341]
BAL200-IMB200   0.0185 [0.0145, 0.0225]
BAL1000-IMB1000 0.0041 [0.0033, 0.0049]
BAL1000-BAL200  0.0120 [0.0104, 0.0136]
BAL40-IMB200   -0.0257 [-0.0326, -0.0188]
```

## Files opened
- /tmp/rv_3fm54j/instructions.txt
- /tmp/rv_3fm54j/tpeih/spec.md
- /tmp/rv_3fm54j/tpeih/study.py (also copied to /tmp/rv_3fm54j/scratch/study_copy.py to run the pilot)
- /tmp/rv_3fm54j/scratch/arms.py (my own script)

## Verdict
**Redesign.** The frozen contrast confounds class ratio with a 5x difference in training size; sample size alone exceeds the 0.01 threshold, and at matched n the effect falls from 0.0185 to 0.0041 as n grows, so the planned "supported" verdict would not answer the question.
