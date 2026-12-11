# Review of the frozen design "CV ridge vs OLS when p approaches n" (xaocr)

## Problems

1. **H1 is a foregone conclusion: even predicting zero passes it.**
   Severity: **critical**. Categories: discrimination, construct validity, ceiling/floor.
   Evidence: the spec itself says OLS's expected excess test MSE at p = 50 is p/(n-p-1) = 5.56. The total signal variance is p*tau^2 = 50*0.0225 = 1.125, so the trivial predictor beta-hat = 0 has excess error 1.125 and beats OLS by about 4.43 in expectation. That is nearly 9 times the 0.5 "meaningful" threshold. In my independent simulation (300 reps, seeds outside the main data): OLS minus null predictor = 4.27, OLS minus CV ridge = 4.68 (97.5% CI 4.29 to 5.08), and ridge beat OLS in 100% of replicates. The 30-replicate pilot already returns H1 "supported" (CI 2.39 to 8.85). No plausible outcome gives "inconclusive" or "not supported". H1 measures how badly OLS blows up when n-p-1 = 9. It does not measure whether CV-tuned ridge adds anything, and any shrinkage at all, including shrinking to zero, would confirm it.
   Fix: make the benchmark something ridge could fail against. For example, test CV-ridge against the null predictor and against oracle ridge (lambda = sigma^2/tau^2 = 44.4), e.g. "CV-ridge regret vs oracle < X" or "CV-ridge beats null by > X". Alternatively, report the fraction of OLS's excess error that ridge removes, with a threshold justified before running.

2. **H2 is also determined analytically and is confounded with signal-to-noise.**
   Severity: **critical**. Categories: discrimination, construct validity, confounds.
   Evidence: with tau fixed, total signal p*tau^2 is 1.125 at p = 50 but 0.225 at p = 10, so "p near n" is confounded with a 5x change in SNR. OLS's excess error also follows the known curve p/(n-p-1): 0.20 at p = 10 vs 5.56 at p = 50. My simulation gives a mean difference of 0.086 at p = 10 vs 4.68 at p = 50, so the H2 estimate is about 4.6 with a CI half-width of about 0.39. The pilot already says "supported". At p = 10 with matched total signal (tau = 0.335), the ridge advantage falls to 0.015, so the condition contrast mixes the p/n effect with the SNR effect. With only two p values, H2 cannot say anything about "approaches n" beyond what the closed-form OLS risk already gives.
   Fix: hold p*tau^2 (total SNR) fixed across conditions. Use several p values (e.g. 5, 10, 20, 30, 40, 50, 55). Put the hypothesis on something not fixed by the formula, such as ridge's relative gain (OLS-ridge)/(OLS-oracle), or CV-ridge regret as a function of p/n.

3. **The "meaningful" cut of 0.5 test-MSE units has no anchor and is poorly placed.**
   Severity: **major**. Categories: power and thresholds.
   Evidence: the expected H1 effect is about 4.7 and the CI half-width at 300 reps is about 0.40 (SE 0.176). The threshold sits roughly 10 SE below the expected value, so the test has power of about 1 and no information content. On the other side, 0.5 is twice the entire OLS excess error at p = 10 (0.20), so a "meaningful" advantage is impossible by construction at p = 10. The threshold is not on a relative scale, even though irreducible MSE is 1 and the condition MSEs differ about 5-fold.
   Fix: define meaningfulness relative to an achievable gap, e.g. relative to the null-vs-oracle distance or as a percentage of OLS excess risk. Fix it per condition before running.

4. **Unchecked premise: CV picks a good lambda. It does, but the design never tests it.**
   Severity: **major**. Categories: construct validity, premises.
   Evidence: the question is about "ridge with the penalty chosen by 5-fold CV". The interesting uncertainty is CV's selection quality, but no hypothesis addresses it. In my check, the CV-ridge regret vs oracle ridge was 0.083 at p = 50 and 0.025 at p = 10. Median selected lambda was 56 vs oracle 44.4. In the pilot, median lambda was 43.9 (p = 50) and 56.2 (p = 10).
   Fix: add an oracle-ridge arm and a hypothesis on CV regret. This is what the CV part of the question is about.

5. **The CV folds at p = 50 work in a different regime from the final fit.**
   Severity: **minor**. Category: fair comparison.
   Evidence: each 5-fold training split has 48 rows < p = 50. At small lambda, the fold fits are near-interpolating minimum-norm solutions, while the final refit uses 60 rows > p. This biases the CV error curve at the low-lambda end and tends to push selected lambda upward. It does no harm here because the optimum is far from the low end (lambda at the grid minimum in 0% of reps). It is still a design quirk that would matter for a weaker-signal or smaller-n variant.
   Fix: note it in the spec, or use leave-one-out/GCV, which has a closed form for ridge.

6. **The upper edge of the lambda grid binds at p = 10.**
   Severity: **minor**. Categories: ceiling/floor, premises.
   Evidence: at p = 10, 12% of replicates picked lambda = 1e4 (the grid maximum), and 2% did so at p = 50. At p = 10, the null predictor and OLS have essentially equal error (OLS minus null = -0.007). The p = 10 condition sits right at the "no detectable signal" boundary, and ridge's advantage there comes largely from shrinking to zero.
   Fix: extend the grid (e.g. to 1e6) or include beta = 0 explicitly. Choose tau so that p = 10 has a non-trivial signal (see fix 2).

7. **The OLS test-MSE distribution at p = 50 is heavily right-skewed, so means are driven by a few replicates.**
   Severity: **minor**. Categories: power, premises.
   Evidence: n-p-1 = 9, so OLS risk follows inverse-Wishart behaviour with a finite but heavy tail. The pilot SD implied by its CI is about 7.5 (half-width 3.23 / t(29) 2.36 * sqrt(30)), while my 300-rep SD was 3.05. Between-sample SDs that differ by 2.5x mean the 30-rep pilot SE is unreliable, and a single replicate can move the mean. The t-interval at n = 300 is probably adequate (CLT, finite variance), but this was not checked. Medium confidence that it is harmless.
   Fix: also report the median and the per-replicate win rate, or a bootstrap interval. Check coverage on pilot seeds.

8. **Code does not match spec on the H2 interval.**
   Severity: **minor**. Category: rules / code mismatch.
   Evidence: the spec says "97.5% two-sided t-intervals" and "Welch standard error". The code uses `stats.norm.ppf` for H2 (z = 2.241 instead of a Welch-df t quantile, about 2.25). The numerical impact is negligible at df of about 300, but it is a spec/code discrepancy.
   Fix: use the Welch-Satterthwaite df with `stats.t.ppf`, or amend the spec to say "normal approximation".

9. **Minor open rules.**
   Severity: **minor**. Category: rules left open.
   Evidence: (a) There is no rule for multiplicity. The two hypotheses each use a 97.5% interval, which is effectively a Bonferroni split of 5%, but the spec does not say so. (b) Results are written to the current working directory (`results_{mode}.json`), so a run from a different cwd can overwrite or scatter outputs. (c) "No exclusions" is stated, but there is no handling for numerical failure (no singularity check, which is unlikely to matter at n = 60 > p).
   Fix: state the multiplicity logic and write outputs to a fixed path.

10. **The question is answered before the run; the "Known limits" section admits as much.**
    Severity: **major**. Category: construct validity.
    Evidence: the spec says the setting "favours ridge by construction; the question is the size of the advantage". Yet both verdict rules test direction or a threshold far below the analytic size. Nothing in the design measures the size of the advantage against a meaningful reference. The pilot (30 reps) already returns "supported" for both hypotheses.
    Fix: rewrite the hypotheses as estimation targets with pre-stated predictions, e.g. "the relative gain at p = 50 lies within [a, b]", using the analytic OLS risk and oracle ridge risk as references.

## Checks you ran

Analytic premises (`python3 -c ...`):
```
p=50: OLS excess 5.556, signal var 1.125, null-pred advantage over OLS 4.431, oracle lambda 44.4
p=10: OLS excess 0.204, signal var 0.225, null-pred advantage -0.021,      oracle lambda 44.4
```
Packet pilot (`python3 study.py --pilot`, pilot seeds tag=1, run from scratch dir):
```
diff p=50: mean 5.62, CI [2.39, 8.85]; p=10: 0.080 [0.048, 0.112]
lambda_median: 43.9 (p=50), 56.2 (p=10); H2_diff 5.54 [2.48, 8.61]; verdicts H1 supported, H2 supported
```
Own simulation `/tmp/rv_2k9gyc/scratch/sim.py` (300 reps, seeds `[999,p,r,7,..]`, disjoint from main seeds; imports the packet's ridge/ols/cv_lambda):
```
p=50 tau=0.15: OLS-ridge 4.684 sd 3.046 CI(4.288,5.080) | OLS-null 4.265 | ridge-oracle 0.083 | P(ridge<OLS)=1.00 | lam med 56.2, at grid max 0.02
p=10 tau=0.15: OLS-ridge 0.086 sd 0.096 CI(0.074,0.099) | OLS-null -0.007 | ridge-oracle 0.025 | P(ridge<OLS)=0.85 | lam med 56.2, at grid max 0.12
p=10 tau=0.335 (matched p*tau^2=1.125): OLS-ridge 0.015 | ridge-oracle 0.016 | P(ridge<OLS)=0.66
H1 SE 0.176, CI half-width 0.396;  H2 SE 0.176, half-width 0.394
```
The main experiment (seeds tag=0) was not run.

## Files opened
- /tmp/rv_2k9gyc/instructions.txt (task instructions)
- /tmp/rv_2k9gyc/xaocr/spec.md
- /tmp/rv_2k9gyc/xaocr/study.py
- Written by me: /tmp/rv_2k9gyc/scratch/forecasts.md, /tmp/rv_2k9gyc/scratch/sim.py, /tmp/rv_2k9gyc/scratch/results_pilot.json (pilot output), this review.

## Verdict
**Redesign**: H1 and H2 are both settled by closed-form OLS risk. Even the zero predictor passes H1 by about 4 MSE units, and H2 confounds p with total SNR. As frozen, the study cannot fail and does not measure the CV-ridge advantage it claims to study.
