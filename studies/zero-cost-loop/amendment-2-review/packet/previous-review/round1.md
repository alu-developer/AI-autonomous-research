# Blind review, round 1 (verbatim reviewer output, 2026-12-03)

## Problems

1. **Q2: after the fix, all three verdicts are fixed in advance by the symmetry and the ceiling, so the re-run cannot answer Q2.** Severity **critical**. Category: discrimination, ceiling, construct validity.
   Evidence: in my pilot (seeds 900-911, 12 models per type, 0 excluded), every method other than `gxi_signed` had mean AUROC exactly 1.000 on all four types. With TOL = 1e-3, `gxi_signed` is exactly 0.500 on MAJ and on XOR3, with no variance across models. So: H1 reduces to "permute > 0.9" (pilot 1.0); H2 must come out "not supported"; H3 spreads are MAJ 0.500, XOR3 0.500, MIX 0.033, difference 0.5·(0.5+0.033) − 0.5 = −0.23 with almost no bootstrap variance, so H3 must come out "not supported" (before the fix it was −0.41).
   The amendment admits this for H1 and H2 ("becomes a statement about an exact symmetry"). It does not say it for H3. It still says "verdicts re-derived by the frozen rules" as though they carried empirical content. The H3 name ("discriminates only on interaction-heavy functions") is now decided by MAJ being an odd function, which has nothing to do with interactions.
   Deeper construct issue: for any multilinear function on the uniform ±1 cube, mean(x_i ∂_i f) = 0 exactly, because x_i ∂_i f = Σ_{S∋i} f̂(S)χ_S. For a smooth net, the same quantity equals ½·E[∫ ∂²_ii f dt], the average curvature along bit i. So `gxi_signed` measures how the tanh network bends off the cube, on AND and MIX too. Oddness only makes this exactly zero.
   Fix: do not present the Q2 verdicts as findings. Report the analytic result and state that the tiny-boolean benchmark cannot discriminate the other four methods (all at 1.0), the "should not be used" branch of the decision sentence. If an empirical Q2 is wanted, redesign (non-uniform inputs, held-out inputs, more relevant bits, noise).

2. **Q2: the TOL rule also changes AND and MIX, and the amendment's own prediction already fails on MIX.** Severity **major**. Category: code vs spec, construct validity.
   Evidence: smallest relevant-bit ratio on MIX in the pilot 8.9e-4 (seed 909), below TOL, so a relevant bit is zeroed. Irrelevant-bit maxima: median 1.4e-3, range 6.4e-4 to 4.9e-2. MIX mean AUROC 0.972 (no correction), 0.967 at 1e-3, 0.936 at 1e-2.
   Fix: apply the zeroing only to MAJ and XOR3, or replace the threshold with the analytic value (0.5 by proof for odd functions, uncorrected elsewhere).

3. **Q2: the XOR3 "residue" is not noise. It carries rank information, and the H1 verdict depends on TOL.** Severity **major**. Category: construct validity, rules left open.
   Evidence: pilot XOR3 uncorrected `gxi_signed` AUROC 0.841; 0.704 at TOL 1e-4, 0.841 at 1e-5, 0.500 at 1e-3 or 1e-2. The residue comes from deterministic bias drift (largest |b1| 0.13; oddness up to 0.013) correlated with the relevant bits. On MAJ uninformative (0.496). TOL 1e-3 is only about 2× above the largest XOR3 residue (5.2e-4); lognormal fit gives about 21% chance that at least one of 40 main XOR3 models exceeds TOL.
   Fix: remove the source (symmetrised computation, plain GD, larger Adam ε) or adopt the analytic route; report that H1 flips with TOL.

4. **Q1: H1 is decided by a degenerate `ce_is`, not by "importance sampling vs naive".** Severity **critical** for H1. Category: fair comparison, construct validity.
   Evidence (pilot D seeds 1000-1007, 3 rare targets each, 10 repeats, amended harness), mean median-log10 error in D: naive 1.68, gld 2.58, ce_is 2.29, grad_is 0.60. naive − ce_is = −0.61, 97.5% CI [−1.12, −0.11] over 8 models (resampled to 24: [−0.91, −0.32]). In L, ce_is 2.12 vs naive 1.21. Cause: the CE update uses f·w-weighted samples instead of an elite quantile; weight ESS 1.0-1.7 in round 0; σ collapses (1.0 → 0.16 on D-1002); 10 estimates on D-1002 from 10^−5.9 to 10^−12 against true 10^−5.3.
   Fix: standard multilevel CE (elite ρ = 0.1, adaptive level, variance floor, ESS guard), or declare now that H1 is read as H1a/H1b with H1c reported separately; add an "inconclusive" branch.

5. **Q1 H3: likely inconclusive, and the interaction is mostly about grad_is behaving differently by family.** Severity **major**. Category: power, construct validity.
   Evidence: pilot gld − grad_is: D 1.97, L 1.84; interaction 0.14, 97.5% CI [−0.54, 0.69] with 8 models (about [−0.25, 0.48] at 24). GLD poor in L too (1.86).
   Fix: keep the narrowed reading; report the two components separately; add a genuinely Gaussian family if Gaussianity is to be tested.

6. **Q1: the grad_is fix works mechanically but leaves a very unstable estimator in D.** Severity minor to major. Category: premises.
   Evidence: start |x0| 2.9-4.5; Adam end points |x*| 2.1-5.1, final objective −2.5 to −20.5 (multi-modal, 100 steps do not converge); 0-0.3% of proposal samples in the event; top weight carries 13-99% of the total; D-1001 at p = 5e-6: 5 of 10 repeats below the 1e-12 floor. Still beats naive on average in the pilot (naive − grad_is = 1.08, CI [−0.09, 2.17] over 8 models; about [0.42, 1.74] at 24).
   Fix: report floor-hit counts and within-factor-2 shares as primary descriptives; optionally multi-start (a new design choice).

7. **Both run scripts write to cwd-relative paths.** Severity **major** (conditional). Category: code vs spec.
   Evidence: Q1 `run_main_a2.py` run from `q1/` would find every original key and skip everything; Q2 `run_main_a2.py` run from `q2/` would overwrite the original results. Analysis scripts also cwd-dependent.
   Fix: anchor every path to `Path(__file__).parent`.

8. **Q2 analysis_a2 crashes if any model is excluded.** Severity minor. Category: code vs spec. `reproduces_original_auroc` loops over excluded records without `"auroc"`. Fix: loop over non-excluded records only, check exclusions match.

9. **Q1: delta_for_p now raises, but there is no rule for what happens then.** Severity minor. Cannot trigger for p* in [3e-6, 1e-3] (pilot deltas −19.7 to 82.5). Fix: say "abort and amend".

10. **Q1: the tests do not cover the failure the fix is for.** Severity minor. The grad_is test uses LinearGaussModel, where the old code also worked. Fix: add a D-model test; add a MIX TOL test.

11. **Q1 interval level: the primary level was chosen after the original results.** Severity minor. Defensible; H2 robust either way (pilot const ≈ 0.54 vs gld 2.58).

## Checks you ran
Scratch code in the session scratchpad `reviewer/` folder (not kept in the repo).
- Q2 pilot, frozen harness, seeds 900-911 × 4 types (about 3 min): 0 excluded; all non-`gxi_signed` methods AUROC 1.000 everywhere. `gxi_signed` mean AUROC by TOL (None / 1e-2 / 1e-3 / 1e-4 / 1e-5): MAJ 0.496 / 0.5 / 0.5 / 0.490 / 0.496; XOR3 0.841 / 0.5 / 0.5 / 0.704 / 0.841; MIX 0.972 / 0.936 / 0.967 / 0.972 / 0.972; AND 1.0 at every TOL. Largest per-model ratio: MAJ 1.5e-4, XOR3 5.2e-4.
- Q1 pilot, amended harness, D and L seeds 1000-1007, targets 10^{−5.3, −4.8, −4.3}, ground truth 2^24, 10 repeats: D naive 1.68, gld 2.58, ce_is 2.29, grad_is 0.60; L naive 1.21, gld 1.86, ce_is 2.12, grad_is 0.022. All targets hit; deltas up to 82.5.
- Cluster bootstrap at 97.5% over pilot models: D naive − grad_is 1.08 [−0.09, 2.17]; gld − grad_is 1.97 [1.37, 2.44]; naive − ce_is −0.61 [−1.12, −0.11]; H3 interaction 0.14 [−0.54, 0.69].
- ce_is per-round diagnostics and grad_is internals as quoted above.

## Files opened
packet/question.md; packet/q1/{spec.md, harness.py, analysis.py, run_main.py}; packet/q1/amendment-2/{amendment.md, analysis_a2.py, harness_a2.py, pilot_a2.py, run_main_a2.py}; packet/q2/{spec.md, harness.py, analysis.py, run_main.py}; packet/q2/amendment-2/{amendment.md, analysis_a2.py, run_main_a2.py}; packet/tests/test_amendment2.py

## Verdict
**Q1: run after fixes. Q2: redesign** (or report as an analytic result without verdicts). Q1: the N1, N2 and N4 fixes are correct and match the code, but H1 will be decided by a degenerate CE sampler, H3 is probably underpowered and confounded, and the scripts need path anchoring. Q2: after the fix, every verdict is fixed by an exact symmetry plus a ceiling, and the TOL rule spills over into MIX.
