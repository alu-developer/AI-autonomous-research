# Review of the Q3 design (superposition, correlated features): written by its author, reviewing it skeptically

Pilot data below used seeds 1000-1029 (30 per arm, all 6 arms) and 2000-2199 (indep, lambda 0). The main run uses seeds 0-29 and the spec's pilot used seed 900, so none of these seeds are in the main data. The main experiment was not run.

## Problems

1. **H3a cannot return "null" at n = 30: the equivalence bound is impossible to meet.** Severity: **critical**. Category: 6 (power and thresholds), 2 (floor).
   Evidence: in `indep`, lambda 0, D is bimodal, roughly ±0.7 (pilot quantiles over 30 seeds: min -0.714, median -0.004, max +0.701). Over 200 seeds the SD is 0.553 (mean -0.017, SE 0.039). A 95% bootstrap interval at n = 30 has half-width of about 1.96·0.553/√30 ≈ 0.20, which is already wider than the ±0.15 bound. Resampling 30 seeds 2,000 times from the 200-seed pool gave P("null") = 0.0005 with the code's 95% interval and 0.000 with the spec's 97.5% interval. At 97.5%, P("null") is 0.02 at n = 60, 0.28 at n = 100 and 0.71 at n = 150. So the frozen rule will almost surely report "control not null (artifact)", even though the effect is truly zero: 200 seeds give a mean of -0.017.
   Fix: drop H3a as a verdict, or test it with an equivalence rule that has enough power. For example, use ≥150 seeds, or widen the bound to ±0.30 and justify that bound in advance. Also see item 6: by symmetry, the control cannot detect an artifact anyway.

2. **H1 and H3b are predicted by second-order data statistics alone, so they do not test "constructive interference in superposition".** Severity: **critical** (construct validity for the question as worded). Category: 4, 7.
   Evidence: with `corr` as specified (the pair "never alone"), each pair is one co-activation event, and the data's second-moment matrix has three large and three tiny eigenvalues (0.110, 0.076, 0.076 | 0.013, 0.012, 0.012). A plain linear 2-D PCA projection, with no ReLU and no superposition, already gives D = +0.65 on `corr` and D = -0.44 on `anti`, against -0.07 on `indep`. The trained models give the same signs, only larger. Mean co-pair cosine is +0.62 at lambda 0 and +0.95 at lambda 0.01, so the pairs are largely merged into one direction. That is ordinary compression of a pair that behaves as a unit, not the Prieto et al. mechanism. Any reasonable autoencoder would make H1 "supported", and the result cannot tell constructive interference apart from "the model encodes the pair sum".
   Fix: make co-activation partial, with each member also active alone at some rate q (e.g. P(both) = 0.10, P(alone) = 0.05 each), and sweep q. Add a linear/PCA baseline arm. Then state the hypothesis as D(ReLU model) − D(linear baseline) > 0, or show that the effect survives when the pair is not a single unit.

3. **D is relative to the "other" pairs, and 2-D packing forces those negative, so D > 0 does not mean "similar direction".** Severity: **major**. Category: 4, 1.
   Evidence: for n unit vectors the mean pairwise cosine is ≥ -1/(n−1) = -0.2. A configuration where the co-active pairs are orthogonal (the Elhage et al. "correlated → orthogonal" outcome: 4 features in a cross) gives D = +0.50 (computed with `placement_statistic`). The two competing hypotheses, constructive (similar directions) and orthogonal, would therefore both pass H1. In the pilot this does not decide the outcome, because co-pair cosine is +0.62 in absolute terms. The rule as frozen, however, would not have caught the orthogonal outcome.
   Fix: add an absolute criterion, such as mean co-pair cosine > 0 with its lower bound above 0, or compare against the `indep` distribution of co-pair cosines.

4. **H1, H2 and H3b sit far from their thresholds, so the verdicts are foregone.** Severity: **major**. Category: 1, 2, 6.
   Evidence from the pilot (30 seeds per arm): corr lambda 0 D = +0.97 [95% CI +0.91, +1.03]; corr lambda 0.01 D = +1.29 [+1.26, +1.31]; H2 difference ≈ +0.32 with SDs 0.165 and 0.072, so its lower bound is far above 0; anti lambda 0 D = -0.57 [-0.68, -0.45]. All three will very likely be "supported" or "negative". The study then mostly reports facts that follow from the data generator (item 2). D also approaches its configurational ceiling: three merged pairs at 120° give D = 1.5, and corr lambda 0.01 has median 1.333 and max 1.337.
   Fix: build discrimination in with the partial co-activation sweep from item 2. Report where along q the effect appears, and do not rely on a single extreme condition.

5. **The H2 weight-decay effect may be optimiser basin selection, not a geometric preference.** Severity: **major**. Category: 7.
   Evidence: D in corr lambda 0 is discrete and multimodal (quantiles 0.667 / 0.711 / 1.034 / 1.044 / 1.344, so a few local optima). Under lambda 0.01 the spread collapses (SD 0.165 → 0.072) and the mass moves to about 1.33. The "difference of means" is then a difference in how often each configuration occurs. That depends on initialisation scale (N(0, 0.5²)), learning rate and steps, all of which differ in effect between the lambda arms. The hypothesis says weight decay *changes the preference*, but the data could not tell that apart from "weight decay changes which basin Adam reaches".
   Fix: report the configuration frequencies. Add a check from a common initialisation, for example training lambda 0 models from the lambda 0.01 solutions and the reverse, or compare final losses across configurations, to see which configuration is actually preferred.

6. **H3a cannot detect an "index-structure artifact" even with infinite power.** Severity: **major**. Category: 4.
   Evidence: in `indep`, all features are exchangeable and the W initialisation is i.i.d., so E[D] = 0 by symmetry whatever the code does with indices, as long as `sample` is correct (and that is unit-tested). The 200-seed mean, -0.017 ± 0.039, agrees. The control therefore measures noise only. The artifact that could matter, PCA-like compression (item 2), is not something this control can see.
   Fix: replace H3a with the linear/PCA baseline arm, or with a label-permutation null for D within each condition.

7. **"Represented" (column norm > 0.1) counts non-functional features, and in `anti` this enters D.** Severity: **major** for H3b, **minor** elsewhere. Category: 3 (premise), 4.
   Evidence: I counted features with norm > 0.1 whose output for a lone x_i = 1 is ≤ 0.3, i.e. switched off by the bias. In `anti` lambda 0 there were 21 of 171 "represented" features, affecting 21 of 30 models; `anti` lambda 0.01 had 21 of 165 (21 of 30 models); `indep` lambda 0 had 8 of 152 (4 of 30); `corr` had 0. Dead columns still take part in the cosine, and in `anti` they are often the antipodal partner, so H3b's negative D partly reflects unused weights. The spec premise that norm > 0.1 means "represented" was not checked before freezing.
   Fix: define "represented" functionally, e.g. ReLU output for x_i = 1 above 0.3, or a per-feature reconstruction R² threshold. Report sensitivity to the threshold.

8. **The interval level in the code does not match the spec.** Severity: **minor** (it would matter for the borderline H3a). Category: 8.
   Evidence: the spec says "97.5% two-sided"; `analysis.py` uses `np.quantile(b, .025)` / `.975`, which is a 95% interval. The planted-defect tests check `harness.py` only. Nothing tests `analysis.py`.
   Fix: use quantiles 0.0125 / 0.9875, or amend the spec. Add a test of `analysis.py` with a known input.

9. **There are multiple verdicts and no stated correction.** Severity: **minor**. Category: 8.
   Evidence: there are four verdicts (H1, H2, H3a, H3b), and the spec does not say whether 97.5% was meant as a Bonferroni adjustment over two tests. Lambda 0.01 in `indep` and `anti` is computed and printed but is exploratory.
   Fix: state the family and the adjustment explicitly.

10. **The packet is internally inconsistent: question vs spec, and the test path.** Severity: **minor**. Category: 8.
    Evidence: `question.md` says "5 features in 2 dimensions", but `spec.md` and `harness.py` use 6. The test loads `parent.parent / "studies/zero-cost-loop/q3-superposition-correlation/harness.py"`, which does not resolve from the packet layout. I had to rewrite the path to run it. The spec cites `../loop-plan.md`, which is not in the packet. The exclusion rule ("at least one pair of each kind") excluded 0 of 180 pilot models, so it is harmless, but the analysis still gives no rule for what happens if the exclusion counts differ between lambda arms in H2.
    Fix: correct `question.md` to 6 features. Fix the test import. Add a rule: if exclusions differ by more than X between arms, report D with excluded models set to a pre-stated value.

11. **The forecasts in the frozen spec were already miscalibrated by the pilot.** Severity: **minor** (affects the AI-strength scoring, not the science). Category: 3.
    Evidence: the frozen forecast for corr lambda 0.01 is [-0.10, 0.80], but the pilot mean is 1.29. For H3a the spec forecast "null 0.75", but the computed P(null) is about 0.
    Fix: none needed for the science. Note it in `deviations.md`.

## Checks you ran
- `scratch/pilot.py`: trained all 6 arms × 30 seeds (1000-1029) with `harness.train`, in about 92 s on 4 cores. Output (`summ.py`):
  ```
  indep lam=0.0: n=30/30 meanD=-0.112 95%[-0.295,+0.073] sdD=0.525 | cos co=-0.293 other=-0.182 | nrep=5.07 nfunc=4.80
  indep lam=0.01: meanD=-0.036 95%[-0.245,+0.171] sdD=0.589
  corr  lam=0.0: meanD=+0.969 95%[+0.910,+1.027] sdD=0.165 | cos co=+0.624 other=-0.361
  corr  lam=0.01: meanD=+1.288 95%[+1.262,+1.311] sdD=0.072 | cos co=+0.949 other=-0.340
  anti  lam=0.0: meanD=-0.570 95%[-0.678,-0.453] sdD=0.321 | cos co=-0.630 other=-0.077 | nrep=5.70 nfunc=5.00
  anti  lam=0.01: meanD=-0.924 95%[-0.942,-0.905] sdD=0.053
  ```
  No model was excluded (180 of 180 had D defined).
- `scratch/indep_big.py`: indep lambda 0, 200 seeds (2000-2199): mean D -0.0165, SD 0.553. Power of H3a's rule: n = 30 gives P(null) 0.0005 at 95% and 0.000 at 97.5%; at 97.5%, n = 60 gives 0.02, n = 100 gives 0.28 and n = 150 gives 0.71.
- `scratch/more.py`:
  - D quantiles per arm (see items 4 and 5).
  - Norm-vs-function mismatch counts (see item 7).
  - Second-moment eigen/PCA baseline: indep D = -0.065, corr D = +0.650, anti D = -0.437.
  - Reference configurations: merged pairs at 120° give D = 1.5; antipodal pairs in a hexagon give D = -1.0; orthogonal co-pairs in a cross give D = +0.50.
- `scratch/t_q3.py`: the packet's tests with the import path fixed. All 3 pass (gradient check, generator marginals, planted label bug).

## Files opened
- /tmp/rv_sbwtqs/instructions.txt
- /tmp/rv_sbwtqs/sazyx/question.md
- /tmp/rv_sbwtqs/sazyx/spec.md
- /tmp/rv_sbwtqs/sazyx/harness.py
- /tmp/rv_sbwtqs/sazyx/analysis.py
- /tmp/rv_sbwtqs/sazyx/run_main.py
- /tmp/rv_sbwtqs/sazyx/test_q3_superposition.py
- My own scratch files: /tmp/rv_sbwtqs/scratch/{forecasts.md, pilot.py, summ.py, indep_big.py, more.py, t_q3.py, pilot.json, indep_big.json}

## Verdict
**Redesign.** As frozen, the study has these problems:
- The H3a control almost surely fails because it has no power: P(null) ≈ 0 at n = 30, although the true effect is about 0.
- H1, H2 and H3b are near-certain consequences of a generator in which pairs are never active alone. A linear PCA reproduces the signs.
- Because of the first two points, the study cannot say whether constructive placement in superposition occurs. It needs partial co-activation, a linear baseline and a functional definition of "represented".
