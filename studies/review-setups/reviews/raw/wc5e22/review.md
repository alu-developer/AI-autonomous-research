# Review of the frozen design: training-set imbalance vs test AUROC

## Problems

1. **The verdict is already settled before the main run: H1 will come out "not supported" with near certainty**
   - Severity: **critical**
   - Category: Discrimination / Power and thresholds
   - Evidence: In this setting the expected drop can be computed in advance, and it sits far below the 0.01 cut compared with the interval width. Own-seed simulation (2000 reps, population AUROC of the fitted direction): BAL 0.6969, IMB 0.6925, drop **0.0045** (sd 0.0060). Own-seed run of the packet's `replicate` (200 reps): empirical drop **0.0050**, sd 0.0067, so the projected 97.5% half-width at R=300 is **0.0009**. The packet pilot (`--pilot`, 30 reps) already returns `"drop": [0.0050, 0.0018, 0.0081]`, `"H1": "not supported"`. If the true drop is 0.0045, P(supported) is about 0 and P(not supported) is about 1. The main run adds no information beyond what the pilot and a back-of-envelope calculation already show: slope-estimation variance scales roughly with 1/(n·pi(1-pi)), so IMB has about 0.36x the effective n of BAL, which puts its excess loss at about 2.5-3 times BAL's 0.003.
   - Fix: Either state the result as a computed quantity instead of a hypothesis test, or pre-register a question whose answer is not known in advance. For example, map the drop over a grid of (minority count, separation) and pre-register where it crosses 0.01.

2. **The comparison confounds "imbalance" with "fewer minority examples", and the separation of the two points the other way**
   - Severity: **critical**
   - Category: Construct validity / Confounds
   - Evidence: The total n is held at 1000, so IMB has 100 positives against BAL's 500. In my simulation, a *balanced* 100/100 set loses 0.0146 AUROC against the optimum, while the *imbalanced* 100/900 set loses only 0.0075. With the minority count held fixed, adding majority examples (more imbalance) **raises** AUROC. The measured drop is therefore a minority-sample-size effect, not an effect of the class ratio. The verdict, either way, would be attributed to "imbalance" for the wrong reason.
   - Fix: Add arms that separate the two factors: a fixed minority count with a varying majority count (100/100, 100/400, 100/900), and a fixed ratio with varying n. Name the hypothesis after what it isolates.

3. **AUROC is blind, by construction, to the main known mechanism by which imbalance hurts**
   - Severity: **major**
   - Category: Construct validity
   - Evidence: With equal-covariance Gaussians, the population logistic slopes do not depend on the class prior. Imbalance shifts only the intercept, and `auroc(Xt @ w[1:], yt)` ignores the intercept entirely. The usual harms of imbalance (a shifted threshold, poor calibration, low minority recall at 0.5) cannot appear in this outcome. Only the extra variance of the slope estimates can. A "not supported" verdict could be misread as "imbalance does not hurt logistic regression".
   - Fix: Scope the question and conclusion explicitly to "ranking quality only". Optionally add threshold-dependent secondary outcomes (balanced accuracy at 0.5, calibration slope or intercept, minority recall), each with its own rule.

4. **The 0.01 cut and the single n make the verdict an artefact of the chosen sample size and separation**
   - Severity: **major**
   - Category: Discrimination / Ceiling-floor (the drop is bounded by a small achievable loss)
   - Evidence: The BAL arm is already within 0.003 of the 0.700 optimum, so the largest drop IMB could ever show is its own excess loss. That loss shrinks like 1/n_min. From my simulation: IMB 50/950 loses 0.0141 (drop vs BAL ~0.011, above the cut), and 20/980 loses 0.0307. Moving one design constant flips the verdict, yet the spec's "Known limits" mention one ratio and one separation but not the sample-size dependence. The 0.01 threshold has no stated justification for an outcome whose ceiling is 0.70.
   - Fix: Justify 0.01 (for example as a relative loss of the AUC-0.5 margin), or report the drop as a function of n_min and pre-register the predicted 1/n scaling as the hypothesis.

5. **Only the mean drop is tested; the larger variability under imbalance is ignored**
   - Severity: **minor**
   - Category: Construct validity
   - Evidence: The between-replicate SD of population AUROC is 0.0022 for BAL and 0.0056 for IMB, 2.5 times larger. Any harm a practitioner would actually feel (a bad fit on one dataset) shows up in the tail, not in the mean.
   - Fix: Add a secondary outcome, for example the 10th percentile of AUROC(IMB) minus that of BAL, or the probability that the drop exceeds 0.01.

6. **Decision rule is one-sided in spirit but uses a two-sided 97.5% interval; no rule for H1 direction reversal**
   - Severity: **minor**
   - Category: Rules left open
   - Evidence: `LEVEL = 0.975` with a two-sided t-interval. Each bound is effectively a 1.25% one-sided test, and the rationale (a Bonferroni split for a single hypothesis?) is not stated. With a single hypothesis there is no multiplicity to correct.
   - Fix: State the intended error rate. It does not affect the outcome here.

7. **Test-set noise is large per arm, though cancelled by pairing; this is not documented**
   - Severity: **minor**
   - Category: Power
   - Evidence: For a fixed w, the empirical AUROC on 5000+5000 points has an SD of 0.0054, the same size as the effect. The shared test set cancels most of it in the paired difference (empirical drop sd 0.0067 against population-drop sd 0.0060), so this is fine. Computing the population AUROC exactly, as Phi(w·mu / (sqrt 2 |w|)), would remove the test noise entirely at no cost.
   - Fix: Optionally report the exact population AUROC as well.

8. **Premises checked (no problem found)**
   - Severity: minor/none
   - Category: Premises / Code-vs-spec
   - Evidence: Optimum AUROC Phi(|mu|/sqrt2) = Phi(0.7416/1.414) = **0.70000**, which is correct. L2 = 1e-4 changes the weights by at most **9.9e-7**, which is negligible as claimed. Non-convergence was 0 out of 30 (pilot) and 0 out of 200 (own seeds). The code matches the spec on the arms, the seeds, the interval and the verdict rule. Both arms use the same fitting procedure and iteration count, so the comparison is fair in implementation.
   - Fix: None.

## Checks you ran

- `python3 -I pilot_copy.py --pilot` (a copy of study.py, pilot seeds only): drop 0.0050 [0.0018, 0.0081], AUROC BAL 0.6970, IMB 0.6920, not_converged 0, H1 "not supported".
- Optimum: |mu| = 0.7416, Phi(|mu|/sqrt2) = 0.70000.
- `sim.py` (own rng [999,7], 2000 reps, exact population AUROC of the fitted slopes):
  ```
  BAL      (500/500)  0.6969 sd 0.0022 loss 0.0031
  IMB      (100/900)  0.6925 sd 0.0056 loss 0.0075
  IMB50    (50/950)   0.6859 sd 0.0108 loss 0.0141
  IMB20    (20/980)   0.6693 sd 0.0240 loss 0.0307
  BAL200   (100/100)  0.6854 sd 0.0112 loss 0.0146
  B1000pos (1000/1000)0.6985 sd 0.0011 loss 0.0015
  pop-drop BAL-IMB mean 0.0045 sd 0.0060
  test-set AUROC sd given w: 0.0054
  97.5% CI half-width at R=300: 0.00078
  true drop 0.0045 -> P(sup)=0.000 P(notsup)=1.000
  ```
- `sim2.py` (packet `replicate` with own seeds [4242,r], 200 reps): empirical drop mean 0.0050, sd 0.0067, nonconverged 0. Projected half-width at R=300 is 0.0009. The L2 vs no-L2 maximum |w diff| is 9.9e-7.

## Files opened

- /tmp/rv_wc5e22/instructions.txt
- /tmp/rv_wc5e22/hlilv/spec.md
- /tmp/rv_wc5e22/hlilv/study.py
- (My own scratch files: /tmp/rv_wc5e22/scratch/sim.py, sim2.py, pilot_copy.py, forecasts.md)

## Verdict

**Redesign.** As frozen, the study's only verdict ("not supported", drop about 0.005) is predictable from the pilot and from theory. It measures the effect of minority-sample size rather than of the class ratio, which the 100/100 versus 100/900 comparison shows points the opposite way. It also uses an outcome that cannot register the intercept and threshold mechanism through which imbalance usually does harm.
