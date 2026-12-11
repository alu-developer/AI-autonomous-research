# Review of Q3 spec (correlated features / constructive placement in a 6-feature, 2-dim toy)

## Problems

1. **H1 has a foregone result: with perfect co-activation the model merges each pair into one direction, and D lands near its ceiling.** Severity: **critical**. Category: discrimination, ceiling, construct validity.
   Evidence: in `corr` a pair is "active together with probability 0.15, never alone", so the two features in a pair always switch on and off together and are a single unit as far as activation goes. I trained 30 pilot seeds (1000-1029, outside the main 0-29) with the frozen harness. At lambda=0, mean D = 0.97 (95% CI 0.91-1.03), the minimum over seeds was 0.67, and 77% of seeds had D > 0.9. The largest value D can take with three shared directions at 120 degrees is 1.5. Trained weights show the pair columns at almost the same angle (for example -134/-139, -42/-42, -6/-5 degrees). No plausible outcome gives "inconclusive" or "opposite", so H1 cannot tell the hypotheses apart. It also does not test what Prieto et al. claim, that correlated features interfere constructively. Here the "correlation" is an identical support, so the result is feature merging, which is the expected and textbook outcome. Magnitudes are independent within a pair, so the shared direction is not shown to be constructive in any loss sense: nothing compares it with a placement that keeps the pair apart. The author's own forecast for corr, lambda 0, [-0.20, 0.70], would already miss.
   Fix: make correlation graded, with the pair co-active with probability rho·p and each feature also active alone, and use rho in {0, 0.25, 0.5, 0.75}. Report the slope of the within-pair cosine against rho. Add a test of the mechanism: compare loss of the trained solution with a constrained solution that forces the pair apart (for example, freeze the angles of the pair columns to the indep geometry and retrain the norms and bias). "Constructive" then means "lower loss because of the shared direction". If the minimal "replication" is kept, rename H1 honestly as "pairs with identical support merge".

2. **H3a (control null) can almost never return "null" even when the null is exactly true.** Severity: **critical**. Category: power and thresholds.
   Evidence: in `indep`, features are exchangeable, so E[D]=0. The model usually keeps 5 of the 6 features in a pentagon (26 of 30 pilot seeds had 5 represented). D therefore takes a few discrete values: about -0.6 (11 seeds), about +0.11 (11 seeds), and +0.81 (5 seeds). Per-seed SD is 0.52. At n=30 the coded 95% interval has a half-width of about 0.19, and a 97.5% interval about 0.21. Both are wider than the ±0.15 bound. In a simulation that resamples the centred pilot distribution (exact null), the coded rule returned "null" in 0.2% of 500 replicates. About 136 seeds would be needed for a 97.5% half-width of 0.10. The verdict "control not null (artifact)" is then almost certain and would be wrong. Because the prediction "H3a null 0.75" fails, it would also distort the forecast scoring.
   Fix: drop the equivalence framing, or set n by power (at least 150 seeds), or use a label-permutation null that is exact under exchangeability. Under that null, compare D with D for the 14 other perfect pairings of the same W, which removes the between-seed geometry variance. The permutation null also helps H1 and H3b.

3. **D mixes the within-pair cosine with the mechanically forced geometry of the other pairs.** Severity: **major**. Category: construct validity, confounds.
   Evidence: D = mean co-pair cosine minus mean cosine of the other 12 pairs. In 2 dimensions, once pairs share directions, the other pairs are pushed to around -0.5, so D can exceed 1 without any change in the co-pair cosine. A graded-correlation pilot (pairs co-active half the time, marginal 0.15, 16 seeds) gave a mean co-pair cosine of only 0.50 but D = 0.85, so about 40% of D came from the "other" term. Under H2, weight decay moves D from 0.97 to 1.29 (pilot), and much of that comes from the other-pair term and from cleaner convergence, not from closer pairs.
   Fix: make the primary statistic the mean co-pair cosine, set against its permutation null (problem 2). Report the other-pair cosine as a secondary number.

4. **H2 is directional without a stated reason, and its likely mechanism is optimisation and selection, not "weight decay changes constructive placement".** Severity: **major**. Category: construct validity, confounds.
   Evidence: the question asks "does weight decay change it" (two-sided), but the rule only calls a positive change "supported". In the pilot, weight decay raised D from 0.97 (SD 0.16, some seeds stuck with a dropped feature or a non-merged pair) to 1.29 (SD 0.07). This fits weight decay steering training away from poor local optima, and it changes which features count as "represented". In indep, at lambda 0.01, 14 of 30 seeds kept only 4 features, against 1 of 30 at lambda 0. D is computed only on represented features, so the H2 difference also reflects which features pass the norm filter. The pilot suggests H2 will be "supported" for those reasons, not because of a change in constructive interference.
   Fix: make H2 two-sided. Report it conditional on all 6 features being represented, or include all features. Add a longer-training or multi-restart arm at lambda 0 to separate "weight decay changes the optimum" from "weight decay helps optimisation".

5. **The interval level in the code does not match the spec.** Severity: **major**. Category: code does not match spec.
   Evidence: the spec says "97.5% two-sided". `analysis.py` uses `np.quantile(b, .025)` and `.975`, which is a 95% interval. A 97.5% two-sided interval needs 0.0125 and 0.9875.
   Fix: decide which level is meant (97.5% may be a Bonferroni-style choice) and make the code match before the run.

6. **Weight-decay strength is 6 times different from the spec because of how the loss is scaled.** Severity: **minor**. Category: code does not match spec, fair comparison.
   Evidence: the spec says "loss = mean squared error + lambda ||W||_F^2". The code computes `((X - out) ** 2).sum() / B`, which sums over the 6 features and averages only over the batch. Compared with a true MSE, lambda=0.01 is therefore 6 times weaker. Any comparison with lambda values in the literature is off by that factor.
   Fix: state the scaling in the spec, or divide by B·N.

7. **The question and the spec describe different models.** Severity: **minor**. Category: construct validity, rules left open.
   Evidence: `question.md` says "5 features in 2 dimensions", but the spec and harness use N=6 (three pairs). This is not listed as a deviation. Separately, in indep the model drops one feature, so the realised geometry is the 5-feature pentagon, and the dropped feature removes one co-pair from D at random.
   Fix: record the change in the deviations file, and report results conditional on the number of represented features.

8. **Some premises were not checked before freezing.** Severity: **minor**. Category: premises.
   Evidence and status of each premise:
   (a) "Training works": the author checked this on seed 900. My pilot agrees: losses are stable, and indep converges to the 5-feature pentagon.
   (b) "Marginals equal across conditions": covered by a unit test, OK.
   (c) "The minimal setting can come out either way" (implied by forecasts such as H1 at 0.55): false, see problem 1.
   (d) "The ±0.15 equivalence bound is achievable at n=30": false, see problem 2.
   (e) "Prieto et al. report constructive interference in BOWS": I did not check this; the instructions excluded a web search.
   Fix: before freezing, run a pilot on seeds outside the main data for each hypothesis and check that every verdict can occur.

9. **Smaller issues in the code and the plan.** Severity: **minor**. Category: rules left open, multiple comparisons.
   - The evaluation-set seed `[MASTER_SEED, seed, 4]` does not include cond or lambda. This gives common random numbers, which is fine, but it is not stated.
   - With four verdicts and no correction stated, the 97.5% level may have been meant as the correction. This needs saying explicitly.
   - The exclusion rule is reported but never triggered in the pilot.
   - The "planted-defect" test only checks that a mis-pairing changes D on a hand-built W. It would not catch problem 3 or problem 5.

## Checks you ran
- `scratch/pilot.py`: frozen `harness.train` and `placement_statistic` on pilot seeds 1000-1029, 3 conditions × 2 lambda (180 models, 37 s, 4 cores). Output (mean D, SD, 95% CI, histogram of represented-feature counts 0-6):
  - indep, lambda 0: D -0.11, SD 0.52, CI [-0.30, 0.08]; represented counts: 4→1, 5→26, 6→3.
  - indep, lambda 0.01: D -0.04, SD 0.58; 4→14, 5→16.
  - corr, lambda 0: D 0.97, SD 0.16, CI [0.91, 1.03]; 5→7, 6→23.
  - corr, lambda 0.01: D 1.29, SD 0.07, CI [1.26, 1.31].
  - anti, lambda 0: D -0.57, SD 0.32, CI [-0.68, -0.46].
  - anti, lambda 0.01: D -0.92, SD 0.05.
  - Eval losses: corr 0.055 / 0.057, anti 0.085 / 0.089, indep 0.098 / 0.104.
- Implied pilot verdicts: H1 supported, H2 supported, H3a "control not null", H3b negative.
- `scratch/pilot2.py`: graded correlation (pair co-active with probability 0.075, each feature alone with probability 0.075, marginal 0.15), 16 seeds. Mean D 0.85 (SD 0.16), mean co-pair cosine 0.50, all 6 features represented.
- Power for H3a: interval half-width at n=30 is 0.19 (95%) or 0.21 (97.5%) for SD 0.52. Simulated pass rate under exact null: 0.002. Seeds needed for a 97.5% half-width of 0.10: about 136.
- indep D values are discrete: about -0.6 (×11), +0.11 (×11), +0.81 (×5), plus a few others.
- Read the code to compare the analysis quantiles with the spec's interval level (problem 5) and the loss scaling with "mean squared error" (problem 6).

## Files opened
- /tmp/rv_7mpp0x/instructions.txt
- /tmp/rv_7mpp0x/rvrjo/question.md
- /tmp/rv_7mpp0x/rvrjo/spec.md
- /tmp/rv_7mpp0x/rvrjo/harness.py
- /tmp/rv_7mpp0x/rvrjo/analysis.py
- /tmp/rv_7mpp0x/rvrjo/run_main.py
- /tmp/rv_7mpp0x/rvrjo/test_q3_superposition.py
- (my own) /tmp/rv_7mpp0x/scratch/pilot.py, pilot2.py, an.py, pilot.json

## Verdict
**Redesign.** As frozen, three of the four verdicts are settled by the design, not by the mechanism:
- H1 is guaranteed "supported", because perfect co-activation simply merges each pair into one direction.
- H3a is almost guaranteed to fail, because the study is underpowered against a ±0.15 bound.
- H2 mostly measures how weight decay affects optimisation and which features survive.

The study needs graded correlation, a permutation-null statistic built on co-pair cosine, and a loss-based test that the shared placement is actually constructive.
