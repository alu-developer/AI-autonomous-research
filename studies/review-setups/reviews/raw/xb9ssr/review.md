# Review of Q1 (rare output probability estimators), frozen spec + harness

## Problems

1. **`grad_is` cannot move in family D: it is naive sampling with 100 fewer samples.** Severity **critical**. Categories: 8 (code does not match spec), 5 (fair comparison), 4 (construct validity), affects H1 and H3.
   Evidence: the networks have no biases and Adam starts at `x = np.zeros(DIM)`. For ReLU (`leak = 0`), `u1 = W1 @ 0 = 0`, so `np.where(u1 > 0, 1.0, self.leak)` is 0 for every unit and the gradient is exactly 0. Adam then updates by `0/(0+1e-8) = 0` on every step. `x*` stays at 0 and the proposal is N(0, I). Checked: family D seed 1000 gives `|grad d(0)| = 0.0` and `|x*| = 0.0` after 100 steps. On 24 pilot targets (D, seeds 1000-1005), the median errors of `naive` and `grad_is` are the same to about 3 decimals (mean naive - grad_is = 0.001). In family L (leak 0.95) the gradient is 20.4 and the method works (mean error 0.02).
   Consequences: (a) H1a (naive - grad_is > 0) is certain to fail, so H1 will be "not supported" because of a bug, not because importance sampling loses. (b) H3 compares a broken method in D with a working method in L, so whatever it finds is an artifact. (c) The tests use `LinearGaussModel`, whose gradient is never 0, so they cannot catch this.
   Fix: start from a small random point or from the best of the first k samples, or add biases. Add a test on a ReLU `MLPModel` asserting that `|x*| > 0` and that `grad_is` differs from `naive`.

2. **Family L is not near-Gaussian, and the two families barely differ in Gaussianity. The H3 manipulation fails.** Severity **critical**. Categories: 3 (premise), 4, 7; affects H3 and the second half of the question.
   Evidence: the spec calls L "near-linear, near-Gaussian d". This was never checked: `pilot_design.py` prints only the mean and sd of d. My check on 2^20 samples per model, seeds 1000-1005:
   - Skewness: D -0.59 to -1.12 (mean -0.91). L -0.37 to -0.97 (mean -0.58).
   - Excess kurtosis: D 0.49 to 1.76 (mean 1.19). L 0.14 to 1.45 (mean 0.54).
   The `logsumexp` over 19 logits with gain 8 is close to a max, so d is skewed even when the network is nearly linear.
   GLD's error confirms this. In L it is 0.87 to 2.87 log10 (mean 1.86), while the forecast was [0.02, 0.5]. In D the mean is 2.68.
   Also, D and L differ in gain (30 vs 8) and activation as well as in tail shape. Even a real difference could not be attributed to Gaussianity.
   Fix: build a real Gaussianity factor. For example, add an L-type family with d made exactly linear (for example a single-logit-difference head, or a measured tail-Gaussianity score per model). Measure tail fit (for example the QQ deviation above the 1-1e-3 quantile) and regress (gld - grad_is) on it across models, instead of using a two-family contrast.

3. **The H3 direction is likely to come out "opposite", and only because of problem 1.** Severity **critical** (follows from 1 and 2). Category 7.
   Pilot means over 24 targets per family, using the frozen code:
   - D: gld - grad_is = 1.43 (here grad_is is naive).
   - L: gld - grad_is = 1.84.
   - Interaction: -0.41.
   The frozen rule would then report "opposite direction". The reason is that grad_is is broken in D and works in L, not anything to do with tail shape.
   Fix: fix 1 and 2, then re-pilot.

4. **The `const` baseline measures the experimenter's target distribution, not a model-blind estimator, so H2 is not about GLD.** Severity **major**. Category 4 (H2).
   Evidence: targets are drawn log-uniform in [3e-6, 1e-3] independently of the model (`trng.uniform(...)`). `const` is the mean of other models' target log10 p, about -4.26. Its error is therefore set by the width of the range the author chose. Simulated over 2000 draws of the 24x6 design: const mean error on rare targets is 0.549 (95% 0.47 to 0.64). So "GLD clearly better" (lower bound of const - gld > 0.25) needs a mean GLD error below about 0.30.
   This is not what Wu and Hilton's constant baseline means. A narrower or wider target range would flip H2 without any change in GLD.
   Fix: compare GLD against a baseline whose information is defined independently of the design. Options: a per-model constant fitted on held-out models at matched delta; or score GLD on its own, by its error and by its rank against naive.

5. **H2 has no "worse than constant" outcome, and GLD will be far worse than the constant.** Severity **major**. Categories 2 and 6.
   Pilot mean GLD error is 2.68 in D, against const about 0.55. The rule will print "GLD not clearly better than constant", which reads as "barely better", the Wu and Hilton framing. In fact GLD would be about 2 orders of magnitude worse.
   Fix: add a third outcome, "GLD worse than constant" (upper bound of const - gld below 0), and report the sign.

6. **`ce_is` as implemented is worse than naive, so H1c tests this implementation, not cross-entropy importance sampling.** Severity **major**. Category 5.
   Pilot mean errors on rare targets:
   - D: ce_is 2.06 vs naive 1.25 (naive - ce_is = -0.81).
   - L: ce_is 1.42 vs naive 0.94.
   Causes:
   - Only the final round's B/4 = 4096 samples go into the estimate (3/4 of the budget is spent on adaptation).
   - The 0.7 smoothing over 3 updates cannot reach a tail point that is several sd away.
   - The proposal weights `om ∝ f*w` with soft f put weight on the bulk.
   Nothing was tuned or piloted for ce_is, unlike the gains. Once 1 is fixed, H1 will most likely be "not supported" because of H1c.
   Fix: pilot and tune ce_is on pilot seeds before freezing. Options: use the elite-quantile CE (top rho fraction with a rising level), pool all rounds with weights, and give it more rounds. Report the tuning budget for each method.

7. **The bisection range [-60, 60] for delta saturates and creates duplicate or off-target "targets".** Severity **major** (minor for the verdicts, since the analysis uses the actual p). Categories 8 and 7.
   Evidence: `delta_for_p` uses `lo, hi = -60.0, 60.0`, but d reaches 80 (L seed 1004, max 80.5). On pilot seed L 1004, the targets 10^-5.5, 10^-5 and 10^-4.5 all came out at delta = 60.0, actual p = 6.69e-5. That is three identical "targets" that are counted as rare and weighted three times. D seed 1002 also hit the cap (target 10^-5.5 gave p = 7.1e-6). In 2 of 12 pilot models the cap was hit. The amendment widened the histogram to ±400 but not this range.
   Fix: set the bisection range to the histogram range, and assert that |p/p* - 1| is small, or log and exclude failures.

8. **The planted-defect tests miss the ReLU-specific failure, and they test GLD only where it is exact.** Severity **minor**. Category 8.
   Every estimator test uses `LinearGaussModel` (exactly Gaussian and linear, gradient never 0). So "all four estimators pass" says nothing about the MLP case, where 1 and 6 occur.
   Fix: add pilot-seed MLP checks against brute force, for example: every estimator beats naive on at least one pilot model, and grad_is != naive.

9. **The gain choice ("naive equally hard") rests on one model per gain.** Severity **minor**. Category 3.
   `pilot_design.py` uses only `MLPModel(fam, 1000)`. Across 6 pilot seeds, naive's median error at p = 1e-5 ranges 0.62 to 4.13 (D) and 0.46 to 1.86 (L). This is roughly comparable but much noisier than "1.08 vs 1.17" suggests. Also, the docstring says the gain was chosen to make p "tail-driven", while the spec says it was chosen for "equal naive difficulty".
   Fix: report the pilot over at least 5 seeds.

10. **Smaller issues.** Severity **minor**. Categories 5 and 8.
    - A gradient step is counted as 1 forward pass, although it costs about 2 to 3. This slightly favours grad_is.
    - Estimators use independent RNG streams per method (`[.., ei, r]`). Common random numbers would sharpen the paired differences.
    - Ground truth uses float32 for the MLP while the estimators use float64. This is probably negligible at |d| < 100, but it is not stated.
    - The spec's H2 label ("barely better than a constant") and the code's "supported (GLD clearly better)" point in opposite directions, so a reader can misread the verdict.

Power (category 6): with 24 model clusters and about 87 rare targets per family, the pilot differences (0.4 to 1.8 log10 units) are large compared with the likely bootstrap widths. Power is not the bottleneck. Construct and implementation are.

## Checks you ran
- `c1.py` (family D and L, seed 1000; Adam from x = 0, delta = 0):
  ```
  D d(0) -2.944  |grad d(0)| 0.0      |x*| after 100 Adam steps 0.0
  L d(0) -2.944  |grad d(0)| 20.40    |x*| after 100 Adam steps 0.43
  ```
- `c2.py`: pilot seeds 1000-1005 for both families. Ground truth 2^24 histogram; targets 10^-5.5, -5, -4.5, -4; 10 repeats; frozen estimators. Summary over 24 targets per family:
  ```
  D: naive 1.25  gld 2.68  ce_is 2.06  grad_is 1.25 | naive-grad_is 0.001, naive-ce_is -0.81, gld-grad_is 1.43
  L: naive 0.94  gld 1.86  ce_is 1.42  grad_is 0.02 | naive-grad_is 0.92,  naive-ce_is -0.47, gld-grad_is 1.84
  d skew  D -0.59..-1.12, L -0.37..-0.97; excess kurtosis D 0.49..1.76, L 0.14..1.45
  delta cap hit: D1002 (delta 60.0, p 7.1e-6 vs 3.2e-6 target); L1004 three targets -> delta 60.0, p 6.69e-5
  ```
- `c3.py`: simulated `const` error on rare targets under the frozen target design: mean 0.549, 95% [0.473, 0.636].
- `c4.py`: grad_is on D seed 1000 at p = 1e-4, starting at zero vs 0.01*N(0, I). Zero start: |x*| 0.00, median error 0.153. Random start: |x*| 1.19, error 0.108. A non-zero start un-sticks it; the optimiser still travels little in 100 steps.
- All scripts and `pilot.json` are in /tmp/rv_xb9ssr/scratch. Only pilot seeds 1000+ were used; the main run was not executed.

## Files opened
- /tmp/rv_xb9ssr/instructions.txt
- /tmp/rv_xb9ssr/ulbbl/question.md
- /tmp/rv_xb9ssr/ulbbl/spec.md
- /tmp/rv_xb9ssr/ulbbl/harness.py
- /tmp/rv_xb9ssr/ulbbl/analysis.py
- /tmp/rv_xb9ssr/ulbbl/run_main.py
- /tmp/rv_xb9ssr/ulbbl/pilot_design.py
- /tmp/rv_xb9ssr/ulbbl/test_q1_rare_output.py
- My own outputs in /tmp/rv_xb9ssr/scratch (c1-c4.py, pilot.json, background task output)

## Verdict
**Redesign.** The design cannot answer either part of its question as frozen:
- grad_is is mechanically identical to naive in family D, which forces H1 and corrupts H3.
- The "near-Gaussian" family is not near-Gaussian, so the Gaussianity factor does not exist.
- The const baseline and ce_is implementation make H2 and H1c depend on design and tuning choices rather than on the estimators.
