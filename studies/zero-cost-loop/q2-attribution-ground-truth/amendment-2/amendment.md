# Q2 amendment 2 (2026-12-03): recompute with the review's bugs fixed

Machine-produced, single AI author, not human-reviewed. Written and committed **before** any amended data existed.

## Why
The retroactive blind design review (`../../design-review-test/results.md`) found:
- **N3 (critical).** MAJ and XOR3 are odd functions (f(-x) = -f(x)). For an odd network the gradient is even, so grad x input is odd and its mean over the symmetric input cube is exactly 0 for every bit. `gxi_signed` = |mean of grad x input| therefore has no signal on MAJ and XOR3; its AUROC there ranked numerical residue (scores at most 5e-4 against `gxi_abs` up to 8). Mechanism of the residue, checked on a non-main pilot seed (900): the bias gradients are zero by symmetry in exact arithmetic, but Adam divides by the root of their tiny squared values and turns floating-point noise into steps of full size, so biases drift to about 0.07 (MAJ) and the trained net is odd only up to 0.007 (vs 40 on AND). The original "fails worst on MAJ, not XOR" and the H3 "opposite direction" come from this residue.
- **N4 (major).** Intervals were 95% (2.5% tails), stated as 97.5%; H3 used 1,000 resamples instead of 10,000.

## What changes (everything else is the frozen spec, unchanged)
1. Re-run of `../run_main.py` with identical seeds and harness, also saving the raw per-bit scores and each net's oddness (`run_main_a2.py`). The original run stays in `../results/` unchanged; the re-run reports how many AUROCs it reproduces exactly.
2. Analysis rule for N3: a `gxi_signed` score below TOL x (largest `gxi_abs` score of the same model) counts as numerically zero and is set to exactly 0 before the AUROC, so such bits tie. TOL = 1e-3, chosen before the re-run; sensitivity at 1e-2, 1e-4, 1e-5 and with no correction. All other methods are unchanged.
3. Interval level: primary 97.5% (1.25% tails) as stated in the spec; 95% alongside. H3 uses 10,000 resamples.
4. Verdicts re-derived by the frozen rules H1-H3.

## What is now post hoc
- The tolerance rule and TOL were chosen after the review and after seeing the original results. Prediction written before the re-run: on MAJ and XOR3 every `gxi_signed` score falls below TOL, so its AUROC is exactly 0.5 there; on AND and MIX nothing changes for relevant bits.
- With that, H1 becomes a statement about an exact symmetry (a method that is identically zero on odd functions), not an empirical finding about networks; H2 fails for the same reason. I will report them as such.
- Not fixed and still limits: the ceiling (4 of 5 methods at AUROC 1.0), the H3 spread driven by one method, H1/H2 having no "inconclusive" outcome. Original forecasts are not re-scored.
