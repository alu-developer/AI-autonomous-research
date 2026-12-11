# Review: CV ridge vs OLS at p = 50 and p = 10 (n = 60)

## Problems

1. **H1 cannot fail. Its outcome comes from OLS variance blowing up, not from ridge or "many small effects".**
   Severity: **critical**. Category: Discrimination / Ceiling / Construct validity.
   Evidence: the spec itself predicts OLS excess test MSE of about p/(n-p-1) = 5.6 at p = 50, and the supported threshold is 0.5. Ridge MSE can never fall below the noise floor of 1, and the zero predictor already gets 1 + p·tau² = 2.125. So the difference is at least about 6.4 − 2.1 ≈ 4.3 unless CV breaks badly. My simulation (300 reps, non-main seeds) gave a mean difference of 4.72 with CI [4.27, 5.18], about 9× the threshold. The frozen `--pilot` run returns "supported" with only 30 reps (CI [2.39, 8.85]). The decisive check: with **tau = 0 (no true effects at all)** H1 is still supported (mean 5.39, CI [4.94, 5.85]). With **tau = 0.5 (large effects)** it is also supported (2.98, CI [2.53, 3.42]). OLS test MSE is 6.417 in all three cases because it does not depend on beta. So "supported" carries no information about the claimed mechanism or about how well ridge works. The spec's "Known limits" concedes the direction, but even the *size* of the advantage is set by the OLS term, which the spec already writes down analytically.
   Fix: compare ridge against an informative reference instead of the exploding OLS. Options: (a) the oracle ridge, lambda = sigma²/tau² = 44.4 (CV regret here is 0.075 [0.055, 0.095] at p = 50 and 0.021 at p = 10, which leaves room for a real question); (b) the zero/null predictor; (c) report the ratio MSE_ridge / MSE_OLS. Set the threshold from a stated practical criterion, and check that it can come out either way under plausible alternatives before freezing.

2. **H2 is also guaranteed and is confounded by the p/(n−p−1) scaling and by total signal growing with p.**
   Severity: **critical**. Category: Discrimination / Construct validity / Confounds.
   Evidence: the absolute difference at p = 10 is about 0.08 and at p = 50 about 4.7, so the H2 contrast is about 4.6 with a half-width of about 0.45. It stays "supported" when tau = 0 (5.21), when total signal is held fixed (tau = 0.15·sqrt(10/p): 5.12), and when tau = 0.5 (2.97). Because beta_j ~ N(0, 0.15²) for each coefficient, total signal variance is 1.125 at p = 50 and 0.225 at p = 10. p and SNR therefore change together. Comparing absolute MSE differences across p mostly restates that OLS variance is sigma²·p/(n−p−1), a known closed form.
   Fix: define the advantage on a scale-free metric (relative MSE reduction, or excess risk over the Bayes error 1, as a ratio), hold total signal p·tau² fixed across conditions, and use more than two values of p if "as p approaches n" is the claim. A plausible alternative must be able to produce a different verdict.

3. **The study answers a textbook question analytically known before running.**
   Severity: **major**. Category: Premises.
   Evidence: the premise "OLS excess ≈ p/(n−p−1)" holds: simulated OLS test MSE was 6.42 vs the theoretical 1 + 50/9 = 6.56, within Monte Carlo error given heavy tails (max single-rep difference 41.5, sd 3.5). Once that premise is accepted, both verdicts follow without simulation. The other premise, "a setting with many small effects favours ridge", was never what drives the result (see item 1).
   Fix: as for items 1 and 2. Make the open quantity the CV-tuning loss, or the ridge vs null/oracle gap.

4. **Lambda grid truncates at the upper end in the low-signal condition.**
   Severity: **minor**. Category: Fair comparison / Rules left open.
   Evidence: lambda chosen at the grid maximum of 1e4 in 14% of p = 10 reps (tau = 0.15), 22% of p = 50 reps in the fixed-signal variant, and about 54% under tau = 0. At 1e4, ridge is effectively the zero predictor, so the grid caps how much shrinkage CV can pick. The p = 10 ridge was also worse than the zero predictor in 7% of reps.
   Fix: extend the grid (e.g. to 1e6), or report and pre-register handling of boundary selections.

5. **H2 interval uses a normal quantile while the spec says t-intervals.**
   Severity: **minor**. Category: Code vs spec.
   Evidence: `q = stats.norm.ppf(...)` at study.py line 50, against the spec line 17 "97.5% two-sided t-intervals". With 300+300 reps the difference is negligible (z = 2.241 vs t ≈ 2.25).
   Fix: use a Welch–Satterthwaite t quantile, or amend the spec.

6. **Heavy-tailed outcome at p = 50.**
   Severity: **minor**. Category: Power and thresholds.
   Evidence: OLS MSE at n − p = 10 follows an inverse-Wishart-type distribution. Per-replicate differences had sd 3.5 and a max of 41.5 (mean 4.7). With 300 reps the t-interval is adequate here, but under a redesigned, tighter threshold its coverage could degrade.
   Fix: pre-register a bootstrap or trimmed-mean sensitivity check.

7. **Two hypotheses at 97.5% each (Bonferroni across 2) is fine. Nothing else is left open:** no exclusions, seeds fixed, and folds come from the replicate RNG as specified. CV sums fold MSEs instead of averaging them, which gives the same argmin with equal folds of 12. No issue.

## Checks you ran

- `python study_copy.py --pilot` (copy of packet code, pilot seeds tag 1, 30 reps): H1 diff at p = 50 was 5.62 [2.39, 8.85] and at p = 10 was 0.080 [0.048, 0.112]. H2 was 5.54 [2.48, 8.61]. Both verdicts "supported". Median lambda: 43.9 (p = 50), 56.2 (p = 10).
- `sim.py` (my own seeds `[999, p, r, 7]`, 300 reps, packet's `cv_lambda`/`ridge`/`ols`):

| setting | p | OLS | ridge | zero-pred | diff [97.5% CI] | lambda at max | H2 diff |
|---|---|---|---|---|---|---|---|
| tau = 0.15 (spec) | 50 | 6.417 | 1.694 | 2.138 | 4.72 [4.27, 5.18] | 0.01 | 4.65 |
| tau = 0.15 (spec) | 10 | 1.203 | 1.126 | 1.217 | 0.078 [0.066, 0.090] | 0.14 | |
| tau = 0 | 50 | 6.417 | 1.024 | 1.002 | 5.39 [4.94, 5.85] | 0.54 | 5.21 |
| tau = 0 | 10 | 1.203 | 1.016 | 0.998 | 0.187 [0.175, 0.198] | 0.53 | |
| fixed total signal | 50 | 6.417 | 1.221 | 1.229 | 5.20 [4.74, 5.65] | 0.22 | 5.12 |
| tau = 0.5 | 50 | 6.417 | 3.440 | 13.64 | 2.98 [2.53, 3.42] | 0.00 | 2.97 |
| tau = 0.5 | 10 | 1.203 | 1.199 | 3.434 | 0.004 [−0.005, 0.012] | 0.00 | |

  H1 and H2 are "supported" in every setting, including no signal.
- `oracle.py` (seeds tag 8, 300 reps): CV-ridge minus oracle-ridge (lambda = 44.4) test MSE was 0.075 [0.055, 0.095] at p = 50 and 0.021 [0.015, 0.027] at p = 10. This is an example of a quantity that is actually uncertain.
- Scripts: /tmp/rv_l6hryj/scratch/sim.py, /tmp/rv_l6hryj/scratch/oracle.py, /tmp/rv_l6hryj/scratch/study_copy.py.

## Files opened

- /tmp/rv_l6hryj/instructions.txt
- /tmp/rv_l6hryj/fimme/spec.md
- /tmp/rv_l6hryj/fimme/study.py (copied to scratch and run on pilot/own seeds only; main not run)

## Verdict

**Redesign.** Both verdicts come out "supported" even with zero true effects or with large effects, because the outcome is driven by the known p/(n−p−1) blow-up of OLS. As frozen, the study cannot inform its question about ridge, small effects, or the size of the advantage.
