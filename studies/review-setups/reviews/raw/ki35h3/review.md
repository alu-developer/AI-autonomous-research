# Review of the Q1 pre-registration (rare output probabilities, four estimators, two families)

All numbers below come from my own runs on the pilot seeds 1000-1007. The spec marks these seeds as outside the main data. I did not run the main experiment.

## Problems

1. **`grad_is` cannot move in family D: in a bias-free ReLU net the gradient at x = 0 is exactly zero, so "gradient IS" turns into naive sampling.**
   Severity: **critical**. Categories: premises, discrimination, fair comparison, code/spec mismatch with intent.
   Evidence: the spec says "100 Adam steps ... from x = 0", and the code does `x = np.zeros(DIM)`. The network has no biases, so u1 = W1·0 = 0. The ReLU derivative is `np.where(u > 0, 1.0, self.leak)`, which is 0 for family D. So grad d(0) = 0, and the Adam update is grad = sigmoid(·)·0 − 0 = 0 on every step. My check: family D gives `|grad d(0)| = 0.0` and `x* norm after 100 Adam steps from 0: 0.0`. Family L gives |grad| = 20.4. The proposal is therefore N(0, I), the weights are 1, and the result is naive sampling with 16,284 instead of 16,384 samples. On pilot targets in D, `grad_is` scored exactly the same as `naive` (mean 1.72 vs 1.72 log10 error over 18 rare targets; per model, e.g. 0.96/0.97, 1.89/1.89, 3.05/3.06). The same estimator started from x0 = 1e-3·N(0, I) scored **0.32**.
   Consequences for the verdicts:
   - H1a (naive − grad_is > 0) is ≈ 0 by construction, so H1 cannot be supported.
   - H1b and H3 compare GLD with what is in fact naive sampling in D and real IS in L.
   - The planted-defect tests did not catch this because they use only `LinearGaussModel`, whose gradient is nonzero at 0.
   Fix: start from a small random point, or from the best of the first few naive samples. Better still, count a short naive warm-up against the budget. Add a test that runs `est_grad_is` on a ReLU `MLPModel` and asserts that x* moves away from 0.

2. **The "near-Gaussian d" manipulation fails: family L's d is about as skewed as family D's.**
   Severity: **critical** (H3). Categories: premises, construct validity.
   Evidence: the spec states that family L is "near-linear, near-Gaussian d". The leaky slope 0.95 does make z0 Gaussian: skew ≈ 0.00, excess kurtosis ≈ 0.00 over 8 pilot models. But d = z0 − logsumexp(z_1..z_19) behaves like z0 minus the max of 19 Gaussians, which is strongly skewed.

   | Pilot models 1000-1007 | Family D | Family L |
   |---|---|---|
   | Skew of d | −0.60 to −1.13 | −0.36 to −0.97 |
   | Excess kurtosis of d | 0.51 to 1.75 | 0.15 to 1.49 |
   | GLD mean error, rare targets | 2.69 | 1.85 |
   | GLD median signed error | +2.6 | +1.9 |

   The skew is negative, so the right tail is lighter than a Gaussian and GLD overestimates by about two orders of magnitude in both families. The spec's forecast for GLD in L, [0.02, 0.5], is off by a factor of about 4 to 90. As built, the two families do not differ in the factor H3 is named after. They do differ in activation, gain and (because of problem 1) whether grad_is works.
   Fix: make the Gaussian factor real and measured.
   - Option A: use a two-class logit difference d = z0 − z1. In L this gives skew |≤0.04| and excess kurtosis ≤0.02; in D, skew −0.57 to +0.22 and kurtosis 0.27 to 0.72.
   - Option B: vary the leak slope over several levels.
   Either way, record a per-model tail-mismatch statistic, for example log of the empirical tail mass over the Gaussian-fit tail mass at the target delta. Then test H3 as a regression of (gld − grad_is) on that statistic, not as a two-family contrast.

3. **H3 would currently return "opposite direction", because of problems 1 and 2 and not because of Gaussianity.**
   Severity: **critical**. Categories: construct validity, confounds.
   Evidence: plugging the pilot means into the frozen rule gives (gld − grad_is)_D − (gld − grad_is)_L = (2.69 − 1.72) − (1.85 − 0.02) = **−0.86**. The spread between models is small next to this, so the result would be confidently "opposite". With grad_is fixed, the same contrast is (2.69 − 0.32) − (1.85 − 0.02) = **+0.54**, which leans "supported". That sign flip comes entirely from the grad_is implementation. GLD is bad in both families in either case. Even after the fix, the family contrast mixes up Gaussianity, ReLU vs leaky, gain 30 vs 8, and how hard IS is (single vs multiple modes).
   Fix: apply the fixes in 1 and 2. Also report gld − truth by itself for H3. The question is about GLD's dependence on tail shape, and differencing against grad_is adds a second estimator's family dependence to the contrast.

4. **The `const` baseline only measures the experimenter's chosen target range, so H2 does not test Wu and Hilton's claim.**
   Severity: **major**. Categories: construct validity, discrimination.
   Evidence: targets are drawn log-uniformly in [3e-6, 1e-3], independent of the model, and delta is solved to hit them. So const = mean log10 p of the other models ≈ −4.26 for every model. Its expected error on rare targets is fixed by design: I computed **0.545** (10^6 draws), whatever the networks do. In Wu and Hilton, the constant was fitted on real token-level variation, so it was an informative baseline there. Here it has no information content.

   On top of that, the pilot puts GLD at 2.69 in D, so const − gld ≈ **−2.1**. The rule then prints "GLD not clearly better than constant (upper bound below margin)". That label hides that GLD is about two orders of magnitude *worse* than a constant. The rule has no "worse" outcome at all.

   Fix: drop or redefine the constant baseline. One option is a model-agnostic predictor fitted on independent models as a function of delta or a model feature; another is to just report it as descriptive. Add a third verdict outcome, "GLD worse than constant" (upper bound < 0).

5. **`ce_is` is handicapped by its implementation and loses to naive sampling even where a single Gaussian proposal is near-optimal.**
   Severity: **major**. Category: fair comparison (H1c and the exploratory ce_is vs grad_is comparison).
   Evidence:

   | Pilot, rare targets | Family D | Family L |
   |---|---|---|
   | ce_is mean error | 2.44 | 1.45 |
   | naive mean error | 1.72 | 1.10 |
   | ce_is median signed error | −1.66 | −1.43 |

   In family L, mean-shift IS (`grad_is`) reaches 0.02, so a good diagonal-Gaussian CE should do well there too. Instead ce_is systematically underestimates. Likely causes, from reading the code (not confirmed by a dedicated run):
   - Only the final quarter of the budget (4,096 samples) enters the estimate.
   - The first-round update weights samples by the soft f, without an elite quantile or multilevel schedule. A few samples dominate, the scale s collapses towards the 1e-3 floor (damped only by smoothing 0.7), and the likelihood-ratio weights become degenerate.

   H1c ("naive − ce_is > 0") would then be "not supported" because of this implementation, not because CE-IS does poorly on this problem.
   Fix: use a standard multilevel CE (elite fraction ρ = 0.1, raise the level until it reaches delta, a floor on s such as 0.3). Combine all rounds' samples with weights (or at least use the final proposal with most of the budget). Tune both IS methods on pilot seeds under the same tuning budget and report that tuning.

6. **Predicted outcome of the frozen design: all three verdicts are fixed by artefacts.**
   Severity: **critical** (summary of 1-5). Category: discrimination.
   Evidence: pilot means on 6 models × 3 rare targets per family give these frozen-rule outcomes:

   | Hypothesis | Computation | Frozen-rule outcome |
   |---|---|---|
   | H1 | naive − grad_is ≈ 0, naive − ce_is = −0.72 | "not supported" |
   | H2 | const − gld ≈ −2.1 | "GLD not clearly better" |
   | H3 | contrast ≈ −0.86 | "opposite direction" |

   None of these would say anything about importance sampling, Gaussian extrapolation, or tail shape. The author's verdict probabilities (0.65 / 0.35 / 0.70) and forecast intervals were set without any pilot of the estimators themselves. The design pilot measured only naive-sampling error.
   Fix: add a pre-freeze pilot of all estimators on the pilot seeds as a required step. Re-freeze after fixing 1, 2, 4 and 5.

7. **The truth noise floor is about the same size as the best estimator's error.**
   Severity: **minor**. Category: ceiling/floor.
   Evidence: `grad_is` in L has a mean error of 0.02 log10 (pilot truth at 2^23 samples). At 2^26 samples and p = 3e-6, I expect a relative SE of about 0.05–0.08 (pilot 2^22: 0.13–0.23, divided by 4), which is 0.02–0.035 log10. So measured errors of good estimators in L are mostly truth noise. Paired differences are only slightly compressed, but any "IS is near-perfect" claim, and the exploratory ce_is vs grad_is comparison in L, sit at the floor. The exclusion rule (relative SE > 0.15) also removes the rarest targets selectively.
   Fix: compute truth with 2^28 samples, or with a high-precision IS ground truth checked against the histogram. Report the truth SE next to every error.

8. **The "equally hard for naive" premise was checked on one pilot model.**
   Severity: **minor**. Category: premises.
   Evidence: `pilot_design.py` uses one model (seed 1000) and 20 repeats at p = 1e-5. Over 6 pilot models × 3 rare levels, naive scores 1.72 in D vs 1.10 in L, which is not equal. The gap matters little to the verdicts, which do not use naive across families, but the spec's justification for the gain choice is weaker than stated.
   Fix: pilot over at least 8 models and the full target range.

9. **Rules and code details.**
   Severity: **minor**. Category: rules left open / code.
   - The floor of 1e-12 in the score makes naive's score depend on an arbitrary floor whenever it returns ≈ 0. Medians reduce this but do not remove it.
   - A gradient call is counted as one forward pass, while a backward pass costs about 2–3×. The effect is small (100 of 16,384).
   - H1 is an intersection-union test (fine). H1-H3 have no correction across hypotheses: 97.5% intervals are used per test but three separate verdicts are reported. This should be stated.
   - `ground_truth_hist` runs the MLP in float32 while the estimators use float64. I expect this to be harmless at |d| ≲ 200, but it is untested.
   - The test `test_estimators_correct_on_moderate_case` uses only a linear model, so it cannot detect ReLU-specific failures (see 1).

   Fix: add MLP-based estimator tests on pilot seeds, plus a "no-move" assertion for gradient IS.

## Checks you ran

```
# check2.py: gradient at x=0, where grad_is's Adam ends up, Gaussianity of z0 and d, const baseline
D d(0)= -2.944  |grad d(0)|= 0.0
L d(0)= -2.944  |grad d(0)|= 20.40
D x* norm after 100 Adam steps from 0: 0.0
L x* norm after 100 Adam steps from 0: 0.43
D d skew [-0.91 -1.13 -0.6 -0.96 -1.07 -0.8 -0.74 -0.64]  d exkurt [1.23 1.64 0.51 1.2 1.75 0.98 0.69 0.91]
L d skew [-0.97 -0.48 -0.67 -0.52 -0.36 -0.49 -0.65 -0.55]  d exkurt [1.49 0.15 0.53 0.57 0.27 0.26 0.85 0.53]
L z0 skew ~0.00, z0 exkurt ~0.00 (all 8 models)
const center -4.26; expected const score on rare targets 0.545; share of targets rare 0.60

# check1.py (truth 2^22, 6 repeats, pilot seeds 1000-1001): median |log10 err|
D 1000 p=1e-5: naive=0.97 gld=2.89 ce_is=3.12 grad_is=0.96
D 1001 p=3e-6: naive=3.06 gld=3.53 ce_is=1.77 grad_is=3.05
L 1000 p=1e-5: naive=1.56 gld=2.42 ce_is=1.50 grad_is=0.01

# check3.py (truth 2^23, pilot seeds 1000-1005, log10 p in {-4.25,-4.75,-5.25}, 5 repeats; frozen estimators + grad_is from x0=1e-3*N(0,I))
D mean |err| (18 rare targets): naive 1.72  gld 2.69  ce_is 2.44  grad_is 1.72  grad_is_x0rand 0.32
D median signed err:            naive -1.12 gld +2.6  ce_is -1.66 grad_is -1.12 grad_is_x0rand -0.11
L mean |err|:                   naive 1.10  gld 1.85  ce_is 1.45  grad_is 0.02  grad_is_x0rand 0.02
L median signed err:            naive -0.55 gld +1.91 ce_is -1.43 grad_is 0.00
max rel SE of truth: D 0.17, L 0.15 (at 2^23)

# check4.py: two-class d = z0 - z1 (proposed fix for problem 2), skew / excess kurtosis
D: (-0.25,0.63) (0.22,0.27) (-0.08,0.44) (-0.34,0.61) (-0.57,0.72) (-0.07,0.44)
L: (-0.04,0.01) (0.00,-0.01) (0.02,0.02) (0.02,0.00) (0.01,0.02) (0.00,0.00)
```

Scripts: `/tmp/rv_ki35h3/scratch/check1.py`, `check2.py`, `check3.py` (raw rows in `check3.json`), `check4.py`.

## Files opened
- /tmp/rv_ki35h3/instructions.txt
- /tmp/rv_ki35h3/aboul/question.md
- /tmp/rv_ki35h3/aboul/spec.md
- /tmp/rv_ki35h3/aboul/harness.py
- /tmp/rv_ki35h3/aboul/analysis.py
- /tmp/rv_ki35h3/aboul/run_main.py
- /tmp/rv_ki35h3/aboul/pilot_design.py
- /tmp/rv_ki35h3/aboul/test_q1_rare_output.py

## Verdict
**Redesign.** The pilot shows that the frozen design would return "not supported", "GLD not clearly better" and "opposite direction". All three verdicts would come from artefacts: a zero-gradient start that turns gradient IS into naive sampling in ReLU nets, a "Gaussian" family whose d is not Gaussian, an uninformative constant baseline, and a degenerate CE-IS. None of them would come from the mechanisms the hypotheses name.
