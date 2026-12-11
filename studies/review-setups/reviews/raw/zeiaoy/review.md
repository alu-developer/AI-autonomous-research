# Review of the frozen Q1 design (rare output probabilities, folder fvtfy)

All numbers below come from my own pilot on seeds 1000-1007 per family (outside the main data, spec says pilots use seeds 1000+), run with the packet's own `harness.py` and the frozen `analysis.py`. Pilot ground truth used 2^24 samples instead of 2^26; everything else (6 targets per model, 10 repeats, 2^14 budget, estimator seeds) mirrors `run_main.py`. No exclusions fired in the pilot (max relative SE 0.14).

## Problems

1. **`grad_is` never moves in family D: it is naive sampling there.** Severity: **critical** (H1, H3). Category: fair comparison / code does not match spec.
   Evidence: `est_grad_is` starts Adam at `x = np.zeros(DIM)`. The network has no biases, so at x = 0 every pre-activation is 0. `d_and_grad` uses `np.where(u > 0, 1.0, self.leak)`, which gives 0 for ReLU (leak 0). The gradient is exactly zero, x stays at 0, and the proposal is N(0, I) with all weights 1, i.e. naive sampling with 100 fewer samples. Computed: family D, |grad d(0)| = 0.0; family L, 20.4. Pilot mean rare-target error in D: grad_is 1.12 vs naive 1.085 (H1a naive - grad_is = -0.04, 97.5% CI [-0.26, 0.25]). The same optimiser started from a random point (`x = rng.standard_normal(16)`) gets 0.40 in D. In L it gets 0.024 either way. The planted-defect tests miss this because they use `LinearGaussModel`, whose gradient is never zero.
   Consequence: H1 cannot be "supported" (H1a is about 0 by construction). H3's contrast compares a broken grad_is in D with a working one in L.
   Fix: start from a random draw, or from the best of a few naive samples, and count those passes against the budget. Add a test on an `MLPModel` with leak 0 that fails if x* = 0.

2. **The "near-Gaussian" premise for family L is false in the tail that matters.** Severity: **critical** (H3, and the new factor of the whole study). Category: premises / construct validity.
   Evidence: the spec calls L "near-linear, near-Gaussian d". `pilot_design.py` matched only naive difficulty and never measured Gaussianity. But d = z0 - logsumexp(z_1..z_19) behaves like z0 minus a max, which is skewed even when every logit is linear in x. Pilot moments of d per model: D skew -0.6 to -1.1, excess kurtosis 0.4 to 1.7; L skew -0.4 to -1.0, excess kurtosis 0.15 to 1.5. On rare targets, log10(Gaussian-fit tail at delta / true p) has a median of +2.56 in D and +1.92 in L (10-90%: D 1.26-3.20, L 1.19-2.56). GLD error on rare targets was 2.42 in D and 1.91 in L. The spec's forecast for L GLD was [0.02, 0.5]. Both families have a right tail much lighter than Gaussian, so the factor barely varies.
   Fix: change Gaussianity directly and measure it. For example, use a single-logit or linear-readout family where d is exactly or nearly Gaussian (K = 2, or d = z0 - z1), and/or a family with a planted heavy tail. Then test GLD error against a measured per-model tail-misfit covariate, not a family label. Check the premise in the pilot before freezing.

3. **The delta bisection is capped at ±60, which silently changes the targets and drops models from the rare set.** Severity: **major**. Category: code does not match spec / rules left open.
   Evidence: `delta_for_p` searches `lo, hi = -60.0, 60.0`, and the spec does not mention this bound. The pilot d scales are mean -35 to -146, sd 20 to 82. The cap was hit by 6/48 targets in D and 13/48 in L. Those records get p = p(delta = 60) instead of the drawn p*, with a deviation of up to 1.9 log10 units. Several targets on one model then share the same p (D seed 1007: five targets at 10^-4.36). In L, 2 of 8 pilot models had no rare target at all (fewer rare targets: L 21 vs D 32, although both families draw the same p* for the same seed). This is a selection on tail shape: models with heavy upper tails drop out of L's rare set. No guard catches it.
   Fix: set the bracket from the histogram range (±400), assert |p - p*|/p* < 1e-3 after bisection, and report the number of failures.

4. **`ce_is` as implemented is not a working cross-entropy method: it collapses and is worse than naive.** Severity: **major** (H1c, exploratory ce_is vs grad_is). Category: fair comparison.
   Evidence: the proposal is refitted with weights v = f·w over all samples. There is no elite quantile and no ladder of intermediate levels. Only the last round's 4096 samples enter the estimate, and the variance can shrink to sqrt(1e-3). On one D target (p = 3.8e-5), 3 repeats had round-wise ESS of 1.0-24, mean proposal sd shrinking to 0.28-0.6, and final estimates of 3.4e-7, 1.9e-5 and 5.3e-8. Pilot mean rare error: ce_is 1.92 in D and 1.51 in L vs naive 1.09 and 1.01. Median signed bias was -1.7 (D) and -1.3 (L) log10, with a within-target IQR of about 2 log10. H1c (naive - ce_is) had a pilot CI of [-1.47, -0.22], the wrong sign. So H1 fails because of this implementation, not because of how importance sampling behaves.
   Fix: use a standard CE (elite fraction rho of about 0.1, adaptive levels gamma_t up to delta, variance floor of about 0.5, estimate pooled over rounds or a larger final round). Check in the pilot that ESS > 100 in the final round.

5. **The `const` baseline is set by the experimenter's target distribution, not by anything about the model.** Severity: **major** (H2). Category: construct validity.
   Evidence: p* is drawn log-uniformly in [3e-6, 1e-3] independently of the model. `const` is the leave-one-model-out mean of log10 p over all targets, moderate ones included. So its error on rare targets is about |-4.26 - U[-5.52, -4]|, with an expected value of about 0.55 analytically (pilot: 0.46 D, 0.65 L, moved by the capped targets). H2 ("GLD barely better than a constant") therefore compares GLD to a number set by my choice of the target range and the 1e-4 cut. Widen the range and "const" gets worse. This is not Wu and Hilton's constant baseline, which carries information about the model and input distribution.
   Fix: define const from something an estimator could know without sampling the target model (for example the mean over other models of log10 P(d > delta) at a fixed delta), or drop H2's margin rule and report GLD's error directly with an interpretable bound.

6. **The H2 rule has no outcome for "GLD worse than constant", and its labels are inverted relative to the hypothesis name.** Severity: **major**. Category: rules left open / construct validity.
   Evidence: the pilot gives const - gld = -1.97, CI [-2.33, -1.57]. The verdict is "GLD not clearly better than constant", which reads as a confirmation of Wu and Hilton ("barely better"), but GLD is 2 log10 units worse. In `analysis.py` the label "supported" is attached to "GLD clearly better", which is the opposite of H2's title ("barely better than a constant").
   Fix: use three labels, better / equivalent within ±0.25 / worse, and make "supported" refer to the hypothesis as titled.

7. **H3's interaction contrast is confounded and, under the current code, would come out in the "opposite" direction for reasons unrelated to Gaussianity.** Severity: **critical** (with problems 1-2). Category: confounds / discrimination.
   Evidence: H3 = (gld - grad_is)_D - (gld - grad_is)_L. Families differ in activation, gain, d scale and grad_is behaviour, not only Gaussianity. Pilot: interaction -0.58, CI [-1.20, 0.03]. That is "inconclusive" at 8 models and would plausibly become "opposite" at 24. It is driven mainly by grad_is being broken in D (1.12) and excellent in L (0.02). With the fixed grad_is the interaction is about (2.42 - 0.40) - (1.91 - 0.02) = +0.13: no real effect, consistent with problem 2. The comparison is mostly about grad_is, not GLD.
   Fix: test GLD's own error against a measured Gaussianity covariate (problem 2), with grad_is only as a reference. If a family contrast is kept, match gain and activation and vary only the tail shape.

8. **Ceiling and floor: GLD and naive have large, one-signed biases; the `const` floor of discrimination is fixed.** Severity: **minor**. Category: ceiling/floor.
   Evidence: GLD's median signed bias is +2.55 (D) and +1.83 (L) log10, and its share within a factor of 2 is 0.00 in both families. Naive's median signed bias is -0.7 (D) and -0.4 (L). The 1e-12 floor did not bind in the pilot. grad_is in L is at a near-floor of 0.024 with a within-factor-2 share of 1.00, so any L comparison against grad_is has no room to show differences between other arms and grad_is beyond their own error.
   Fix: report signed bias alongside |error|, and keep within-factor-2 shares as a secondary metric.

9. **Gain matching rests on one pilot model and matches an artifact of the soft sigmoid.** Severity: **minor**. Category: premises / fair comparison.
   Evidence: `pilot_design.py` uses one model (seed 1000) and 20 repeats per gain. At p = 1e-5 and B = 2^14 the expected number of samples past delta is 0.16. So naive's error comes mostly from sigmoid leakage of the bulk, which depends on the d scale (gain), not on rarity per se. The pilot naive errors still came out similar (1.09 D vs 1.01 L), so this did not break the match, but the rationale is weak.
   Fix: match on a quantity tied to tail difficulty (for example the expected number of samples with d > delta), over several pilot models.

10. **Minor code and spec mismatches.** Severity: **minor**. Category: code does not match spec.
    - Spec "Setting" still says bin width 0.005. Amendment 1 says 0.02, and the code uses 0.02.
    - `ground_truth_hist` defaults to n_log2 = 27. `run_main.py` passes 26, which matches the spec.
    - Estimator RNG seeds `[MASTER_SEED, seed, j, ei, r]` and target seeds `[MASTER_SEED, seed, 7]` are identical across families. D and L share the same p* draws and the same random streams, which induces correlation that H3's independent bootstrap ignores. The effect is probably small.
    - Ground truth runs the network in float32 while the estimators use float64. This is negligible at |d| < 400.
    - The test file imports from a path outside the packet, so I could not confirm the tests pass on the frozen harness.
    - The guard checks only `dd.max() >= BIN_HI`, not the lower edge. Clipping at the low end is harmless for p.

11. **Power: as frozen, H1 has close to zero chance of "supported", and the forecasts would mostly miss.** Severity: **major** (follows from 1 and 4). Category: power.
    Evidence: with the pilot values, H1a is centred at about 0 and H1c is negative, so the three-way AND cannot pass at any sample size. With the fixes, H1a/H1b would pass easily: naive - grad_is_fix is about 0.69 in D, with about 87 rare targets over 24 models expected. Pilot means vs the spec's forecast intervals: 5 of the 10 fall outside, namely L gld (1.91 vs [0.02, 0.5]), D ce_is (1.92 vs [0.1, 1.5]), L ce_is (1.51 vs [0.1, 1.5]), D grad_is (1.12 vs [0.05, 1.0]) and L grad_is (0.024 vs [0.05, 1.0]). D gld (2.42 vs [0.3, 2.5]) is barely inside. The pilot is small (8 models per family), so treat this as indicative.

## Checks you ran

```
# c1.py: gradient at the grad_is start point
D d(0)= -2.944 |grad d(0)|= 0.0
L d(0)= -2.944 |grad d(0)|= 20.40

# pilot.py D|L 8: seeds 1000-1007, GT 2^24, 6 targets, R = 10, all 4 estimators plus grad_is_fix (random start)
per-model d moments (mu, sd, skew, exkurt):
D 1000 -72.9 36.3 -0.90 1.19 | 1001 -62.4 41.4 -1.12 1.59 | 1002 -92.7 52.2 -0.59 0.48 | 1003 -146.1 82.2 -0.81 0.39 | 1004 -67.1 35.9 -1.07 1.73 | 1005 -64.3 30.5 -0.80 0.94
L 1000 -37.5 27.5 -0.97 1.46 | 1001 -41.8 30.5 -0.48 0.15 | 1002 -35.4 20.2 -0.68 0.54 | 1003 -36.9 21.1 -0.51 0.53 | 1004 -34.9 29.3 -0.37 0.28 | 1005 -44.7 29.2 -0.49 0.27

# frozen analysis.py on pilot results (rare targets)
D: naive 1.085 gld 2.424 ce_is 1.921 grad_is 1.120 const 0.459 (n = 32); w2: naive .31 gld .00 ce_is .08 grad_is .27
L: naive 1.009 gld 1.905 ce_is 1.506 grad_is 0.024 const 0.647 (n = 21); w2: naive .27 gld .00 ce_is .23 grad_is 1.00
H1a naive-grad_is (D)  -0.036 [-0.259, 0.253]
H1b gld-grad_is (D)     1.304 [ 0.758, 1.793]
H1c naive-ce_is (D)    -0.837 [-1.472, -0.220]
H2 const-gld (D)       -1.966 [-2.326, -1.574]
H3 interaction         -0.577 [-1.197, 0.034]
verdicts: H1 not supported; H2 "GLD not clearly better"; H3 inconclusive
grad_is_fix mean error: D 0.398, L 0.023
log10(Gaussian tail at delta / p), 10/50/90%: D 1.26/2.56/3.20, L 1.19/1.92/2.56
GLD signed bias median: D +2.55, L +1.83; naive: D -0.70, L -0.42; ce_is: D -1.73, L -1.31

# delta bisection cap
D: delta in [-26.9, 60.0], 6/48 at the cap, max |log10 p - log10 p*| = 1.10
L: delta in [  9.5, 60.0], 13/48 at the cap, max |log10 p - log10 p*| = 1.88
rare targets per seed, L: {1000:3, 1001:5, 1002:2, 1003:3, 1004:2, 1005:6, 1006:0, 1007:0}

# c2.py: CE-IS internals, D seed 1001, p = 3.8e-5, 3 repeats
round ESS 1.0-24; mean proposal sd falls to 0.28-0.60; final estimates 3.4e-7, 1.9e-5, 5.3e-8
```
Scripts: /tmp/rv_zeiaoy/scratch/c1.py, pilot.py, summ.py, c2.py; pilot outputs in /tmp/rv_zeiaoy/scratch/results/.

## Files opened
- /tmp/rv_zeiaoy/instructions.txt
- /tmp/rv_zeiaoy/fvtfy/question.md
- /tmp/rv_zeiaoy/fvtfy/spec.md
- /tmp/rv_zeiaoy/fvtfy/harness.py
- /tmp/rv_zeiaoy/fvtfy/analysis.py
- /tmp/rv_zeiaoy/fvtfy/run_main.py
- /tmp/rv_zeiaoy/fvtfy/pilot_design.py
- /tmp/rv_zeiaoy/fvtfy/test_q1_rare_output.py
- (my own scratch files in /tmp/rv_zeiaoy/scratch)

## Verdict
**Redesign.** Two of the four estimators are broken or handicapped: grad_is degenerates to naive under ReLU, and ce_is collapses. The ±60 delta cap distorts the targets. Most fundamentally, family L is not near-Gaussian in the tail that matters, so the study's new factor (Gaussianity) is not actually manipulated and H3 cannot answer its question.
