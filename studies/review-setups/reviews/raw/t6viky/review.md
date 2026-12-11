## Problems

1. **H1 threshold is far below any plausible outcome, so "supported" is near-certain (ceiling)** — severity **major** — category: Ceiling / Power and thresholds.
   Evidence: the spec itself says OLS excess MSE is about p/(n-p-1) = 5.6, and ridge with a roughly oracle lambda (sigma^2/tau^2 = 44) recovers most of it. On 200 pilot-style replicates of p=50 I got mean difference 4.96, sd 3.40, min 0.80, and 0% of replicates at or below 0.5. With 300 reps the 97.5% interval half-width is about 0.4-0.5, so the lower bound is about 4.4, nearly 9 times the 0.5 threshold. The rule "not supported" is effectively unreachable. The planned pilot (30 reps) already gave 5.62 [2.39, 8.85] -> "supported".
   Fix: define "meaningful" as a fraction of the reducible loss, for example ridge closes at least 50% of OLS excess MSE (ratio of mean differences, with a bootstrap or delta-method interval), or tie it to a decision-relevant effect. Otherwise state openly that H1 is a sanity check, not a test.

2. **H2 is confounded with the mechanical scaling of OLS variance with p and with the total signal** — severity **critical** — category: Construct validity / Confounds.
   Evidence: the outcome is an absolute MSE difference. OLS excess is about p/(n-p-1): 5.6 at p=50 versus 0.20 at p=10. The ridge gain cannot exceed that, so the absolute gain is bounded about 28 times higher at p=50 regardless of any ridge-specific property. In addition, beta_j ~ N(0, 0.15^2) at fixed tau means total signal variance is 1.125 at p=50 and 0.225 at p=10, so the SNR also changes with p. My pilot numbers: gain 4.96 at p=50, 0.078 at p=10 (the pilot run gave 0.080). The relative recovery is about 89% versus about 40% of OLS excess. H2 would come out "supported" with any shrinker or even a poor one, and is uninformative about "advantage larger when p is close to n" in a way that isolates ridge or CV. For p=10 the gain is also inside the noise of CV (min -0.11, with a negative difference in some replicates).
   Fix: hold total signal variance (or SNR) fixed across p (tau^2 = const/p), and report relative gain (fraction of OLS excess closed, or MSE ratio); vary p/n on a grid (for example p = 5, 10, 20, 30, 40, 50, 55) to test a trend rather than two points. Also add a "fixed oracle lambda" arm to separate the benefit of ridge from the cost of CV tuning.

3. **H2 is trivially satisfied: ceiling and power** — severity **major** — category: Ceiling / Power.
   Evidence: difference of means is about 4.9 with Welch SE about 0.2 (p=50 sd 3.4, p=10 sd 0.08). The interval lower bound is about 4.4 against 0. There is no plausible result giving "inconclusive" or "opposite". The verdict rule cannot discriminate between hypotheses.
   Fix: as in 2, make the claim about a relative quantity with a smallest effect of interest.

4. **Question mismatch: "lower test error than OLS" and "advantage larger" is framed but the setting favours ridge by construction** — severity **major** — category: Construct validity / Premises.
   Evidence: the spec's own "Known limits" says the Gaussian dense-small-effects design favours ridge. The ridge prior matches the data-generating prior exactly (isotropic Gaussian beta, identity-covariance X), so the CV-selected lambda median (pilot 43.9 at p=50) sits at the Bayes optimum 44.4. A result here says nothing about when ridge beats OLS in practice (correlated X, sparse beta, misspecified shrinkage).
   Fix: add at least a sparse-beta arm and a correlated-design arm, or retitle the question to the narrow claim.

5. **Premise not checked: "p=10 near-negligible OLS excess" and a lambda grid fitting both settings** — severity **minor** — category: Premises.
   Evidence: median CV lambda is 56 at p=10 and 56 at p=50 (pilot 43.9 / 56.2). The grid top (1e4) and bottom (0.01) are fine, but at p=10 the oracle lambda is still 44 while OLS excess is 0.2; the CV noise cost (about 0.12 on average, the gap between 0.2 and the 0.08 realised) is comparable to the effect itself. Ridge may lose in some replicates (min -0.11 observed).
   Fix: report the fraction of replicates where ridge is worse, plus an oracle-lambda reference.

6. **Verdict-rule inconsistencies between spec and code** — severity **minor** — category: Rules left open / Code vs spec.
   Evidence: spec says "97.5% two-sided t-intervals" for the H1 mean and "Welch standard error" for H2. The code uses t quantiles for H1 but `stats.norm.ppf` for H2 and a plain unpooled SE with no Welch-Satterthwaite df. With 300 reps the difference is negligible, but it is not what is written. The comparison across p also uses independent random streams, so the p=10 and p=50 replicates are not paired, which wastes the opportunity for a paired design (same X seeds).
   Fix: align the code with the spec (t with Welch df) or amend the spec.

7. **Interval level and multiplicity are unexplained** — severity **minor** — category: Rules left open.
   Evidence: 97.5% two-sided intervals for two hypotheses is a Bonferroni-ish choice, but the spec does not say so; the lower bound of a 97.5% interval gives a one-sided 98.75% bound for H1/H2 so it is conservative. No problem for the verdicts given the effect size, but the reason for the level should be stated.
   Fix: state the rationale.

8. **Heavy-tailed outcome and skew at p=50** — severity **minor** — category: Premises / Power.
   Evidence: p=50 pilot sd is 3.4 on a mean of 5 (CV about 0.7); the difference depends strongly on the random beta draw and the realised X conditioning (OLS excess blows up when n-p is small). Normality of the mean is fine at 300 reps, but the distribution is right-skewed, and a ratio metric would be less sensitive to X conditioning.
   Fix: report median and quantiles alongside the mean, or analyse log MSE ratio.

9. **Only one n and one noise level; the "approaches n" claim is not tested for p/n near or above 1** — severity **minor** — category: Construct validity.
   Evidence: p/n = 0.83 and 0.17 only. At p >= n OLS is undefined (lstsq min-norm), where the effect would be largest.
   Fix: add a p/n grid including p/n > 1 if the claim is meant generally.

## Checks you ran
```
python3 s.py --pilot   (copy of study.py writing to scratch, pilot seeds tag=1, 30 reps)
  diff p=50: mean 5.62 [2.39, 8.85]; p=10: 0.080 [0.048, 0.112]; lambda median 43.9 / 56.2
  H2 diff 5.54 [2.48, 8.61]; verdicts H1 supported, H2 supported
python3 sim.py  (200 reps per p, my own seeds [1,p,i,9], not the main seeds)
  p=50: mean 4.96, sd 3.40, min 0.80, share of diffs <= 0.5: 0.0, median lambda 56.2
  p=10: mean 0.078, sd 0.084, min -0.112, share <= 0.5: 1.0, median lambda 56.2
  oracle lambda sigma^2/tau^2 = 44.4
```
Derived: signal variance 50*0.0225 = 1.125 vs 10*0.0225 = 0.225; OLS excess 50/9 = 5.6 vs 10/49 = 0.20.
Confidence: the numerical findings are high (large margins); severity ratings for 2 and 4 are my judgement.

## Files opened
- /tmp/rv_t6viky/instructions.txt
- /tmp/rv_t6viky/zmojv/spec.md
- /tmp/rv_t6viky/zmojv/study.py
- (scratch) /tmp/rv_t6viky/scratch/s.py, sim.py, results_pilot.json

## Verdict
Redesign: both verdicts are almost certain to read "supported" for reasons unrelated to ridge-versus-CV (a tiny 0.5 threshold and an absolute difference that scales mechanically with p and total signal); fix the metric to relative gain at fixed SNR before running.
