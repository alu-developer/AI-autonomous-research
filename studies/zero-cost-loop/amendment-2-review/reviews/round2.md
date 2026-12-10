# Blind review, round 2 (reviewer output, 2026-12-03; formatting lightly condensed, content unchanged)

Reviewer saw the packet including `previous-review/` (round-1 review and responses), not the author's reasoning.

## Problems
1. **Q1 H3: the pilot leans towards "supported", but the support comes from GLD failing slightly less badly in L, and L is no more Gaussian than D.** major; construct validity, alternative explanations. Amended pipeline on pilot seeds D/L 1000-1005 (6 targets each, ground truth 2^24, 10 repeats): H3 interaction 0.44, 97.5% CI [0.02, 0.93], 95% [0.08, 0.86], "supported" at both levels. Components (rare means): GLD D 2.71, L 1.94; grad_is D 0.35, L 0.03. In L, GLD (1.94) is worse than naive (1.23) and const (0.59). Shape of d (2^18 samples, seeds 1000-1002): skew D −0.58 to −1.11, L −0.49 to −0.97; excess kurtosis D 0.45-1.52, L 0.17-1.44; 99.99% quantile in z units D 1.98-2.59, L 2.46-2.58 (Gaussian 3.72). Fix: declare that "supported" means only "gap differs between families", guard "if GLD does not beat naive and const in L, H3 says nothing about Gaussian extrapolation", report shape diagnostics.
2. **Q1 H1a/H1b post-hoc reading has no stated decision rule.** major; rules left open. Pilot 97.5%: H1a [0.62, 1.68], H1b [2.09, 2.70], H1c [−1.07, −0.03]. Fix: "grad_is wins in D if both lower bounds > 0 at 97.5%"; report H1c as opposite direction if upper < 0.
3. **Q1 H2 rule cannot tell "barely better" from "far worse".** minor; construct validity. Pilot const − gld = −2.12 [−2.39, −1.83]. Fix: add a "GLD worse than constant" branch or report the sign.
4. **Q1 H3 components are means only, with no intervals.** minor; code vs spec. Fix: bootstrap each component.
5. **Q2 primary output prints "H1: supported" for a constant replaced by proof.** minor; reporting. Q2 pilot (seeds 900-907): primary H1 supported, H2 not supported, H3 not supported (−0.245 [−0.25, −0.234]); uncorrected sensitivity H1 not supported (XOR3 0.851). Fix: label the verdicts as non-empirical; state the flip.
6. **Q2 primary top-k for gxi_signed on MAJ/XOR3 still ranks the residue.** minor. Fix: mark undefined.
7. **Q2 analytic replacement has no precondition check that nets are near-odd.** minor; premises. Pilot max oddness MAJ 0.014, XOR3 0.0055 (AND 42.6, MIX 28.3); max ratio MAJ 1.5e-4, XOR3 2.7e-4. Fix: threshold in advance (ratio < 1e-2, oddness < 0.1).
8. **Stale TOL text in the Q2 amendment and run_main_a2 docstring.** minor. Fix: strike through.
9. **Q1 abort-and-amend leaves partial records a resumed run would reuse.** minor. Fix: abort deletes results/ or new folder.

Round-1 items checked and adequately handled: R1-7 paths, R1-8 exclusion crash, N2 bisection (72 pilot targets all hit within 0.01 log10), exclusion premise (max relative SE 0.091 D, 0.141 L at 2^24), grad_is budget, interval parameterisation. Responses to R1-4 and R1-1 adequate as declarations.

## Checks run
pytest 5 passed. Q1 amended pipeline on seeds 1000-1005, N_LOG2=24: rare means D naive 1.34, gld 2.71, ce_is 1.96, grad_is 0.35, const 0.59; L naive 1.23, gld 1.94, ce_is 1.60, grad_is 0.03, const 0.59; verdicts H1 not supported, H2 "not clearly better", H3 supported; floor hits out of 210: D naive 2, ce_is 3, grad_is 1; L ce_is 8. Q2 run on seeds 900-907: 0 exclusions, AUROC reproduced 32/32.

## Files opened
packet/question.md; packet/previous-review/{design-review.md, round1.md}; packet/q1/{spec.md, harness.py, run_main.py, analysis.py}; packet/q1/amendment-2/{amendment.md, harness_a2.py, run_main_a2.py, pilot_a2.py, analysis_a2.py}; packet/q2/{spec.md, harness.py, analysis.py, run_main.py}; packet/q2/amendment-2/{amendment.md, run_main_a2.py, analysis_a2.py}; packet/tests/test_amendment2.py

## Verdict
Run after fixes. No new computational bug; write down before the data the H1a/H1b rule, the H3 guard, the H2 "worse than constant" branch, and non-empirical labels on the Q2 verdicts.
