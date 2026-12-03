# Q2 amendment 2 (2026-12-03): recompute with the review's bugs fixed

Machine-produced, single AI author, not human-reviewed. Written and committed **before** any amended data existed.

## Why
The retroactive blind design review (`../../design-review-test/results.md`) found:
- **N3 (critical).** MAJ and XOR3 are odd functions (f(-x) = -f(x)). For an odd network the gradient is even, so grad x input is odd and its mean over the symmetric input cube is exactly 0 for every bit. `gxi_signed` = |mean of grad x input| therefore has no signal on MAJ and XOR3; its AUROC there ranked numerical residue (scores at most 5e-4 against `gxi_abs` up to 8). Mechanism of the residue, checked on a non-main pilot seed (900): the bias gradients are zero by symmetry in exact arithmetic, but Adam divides by the root of their tiny squared values and turns floating-point noise into steps of full size, so biases drift to about 0.07 (MAJ) and the trained net is odd only up to 0.007 (vs 40 on AND). The original "fails worst on MAJ, not XOR" and the H3 "opposite direction" come from this residue.
- **N4 (major).** Intervals were 95% (2.5% tails), stated as 97.5%; H3 used 1,000 resamples instead of 10,000.

## What changes (everything else is the frozen spec, unchanged)
1. Re-run of `../run_main.py` with identical seeds and harness, also saving the raw per-bit scores and each net's oddness (`run_main_a2.py`). The original run stays in `../results/` unchanged; the re-run reports how many AUROCs it reproduces exactly.
2. ~~Analysis rule for N3: tolerance rule with TOL = 1e-3.~~ Replaced after review round 1, see below.
3. Interval level: primary 97.5% (1.25% tails) as stated in the spec; 95% alongside. H3 uses 10,000 resamples.
4. Verdicts re-derived by the frozen rules H1-H3.

## What is now post hoc
- ~~TOL rule and its prediction~~ (replaced after review round 1, see below). The analytic rule below was also chosen after seeing the original results and the review.
- With that, H1 becomes a statement about an exact symmetry (a method that is identically zero on odd functions), not an empirical finding about networks; H2 fails for the same reason. I will report them as such.
- Not fixed and still limits: the ceiling (4 of 5 methods at AUROC 1.0), the H3 spread driven by one method, H1/H2 having no "inconclusive" outcome. Original forecasts are not re-scored.

## Changes after blind review round 1 (2026-12-03, before any amended data; log: `../../amendment-2-review/design-review.md`)
The review showed the TOL rule above was wrong, so it is **replaced** (points 2 and the TOL prediction above no longer apply):
- The tolerance cut real signal on MIX (a relevant bit at 8.9e-4 of the largest score in the reviewer's pilot) and the XOR3 verdict flipped with TOL (pilot AUROC 0.50 at 1e-3, 0.70 at 1e-4, 0.84 at 1e-5). The XOR3 residue is not pure noise: it comes from a deterministic drift of the biases and correlates with the relevant bits.
- New rule: on MAJ and XOR3 the `gxi_signed` AUROC is set to its exact value 0.5, by the symmetry proof (odd f: grad f is even, x_i * d_i f is odd, its mean over the symmetric cube is 0, so all ten bits tie). AND and MIX, and all other methods, use the computed AUROC unchanged. Sensitivity: the uncorrected AUROC everywhere.
- Declared now, before the data: with this rule, H1, H2 and H3 are fixed in advance by the symmetry plus the ceiling (the other four methods at AUROC 1.0 in the original run and in the reviewer's pilot). H1 reduces to "permute > 0.9", H2 must fail, H3 must come out "not supported" (spread about 0.5 on MAJ and XOR3, near 0 on MIX). They will be reported as consequences of a proof and a ceiling, **not as empirical findings**. The re-run is still done to check reproducibility and to log the residue sizes.
- The reviewer's further point: for a smooth net, mean(x_i d_i f) over the cube measures curvature of the net off the cube, not the boolean function (it is exactly 0 for any multilinear f). So `gxi_signed` on AND and MIX also measures the extension, not the function. Stated as a limit. The decision sentence's "should not be used" branch applies: this tiny-boolean benchmark cannot discriminate the other four methods.
- Paths anchored to this folder; the analysis no longer crashes if a model is excluded and checks that exclusions match the original run.

## Changes after blind review round 2 (2026-12-03, before any amended data)
- The analysis writes `verdict_status`: "determined by the symmetry proof plus the ceiling; not empirical findings" next to H1-H3, and the results report states that H1 flips between the primary rule (supported) and the uncorrected sensitivity (not supported, because of the residue).
- Top-k exact recovery of `gxi_signed` on MAJ and XOR3 is reported as undefined under the primary rule (all bits tie).
- Precondition for the analytic value, fixed now: on every MAJ/XOR3 model, max gxi_signed / max gxi_abs < 1e-2 and oddness max|f(x) + f(-x)| < 0.1. A model that fails stays uncorrected and is listed.
