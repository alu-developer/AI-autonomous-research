# Independent recompute check of Q1 and Q2 (2026-12-11)

Status: machine-checked, not reviewed by a human expert. Checks: frozen plan with 2 blind design-review rounds (`q1-rare-output/crosscheck-design-review.md`); verdicts by script. Not checked: no separate results audit (the canonical recomputation in `amendment-2/` is the one to audit). Cost: 0 EUR.

On 2026-12-03 two threads recomputed Q1 and Q2 after the design-review bugs, without knowing of each other. The canonical recomputation is `q1-rare-output/amendment-2/` and `q2-attribution-ground-truth/amendment-2/` (PR 6). The second one, from a separate frozen plan and separate code (`*/crosscheck-plan.md`, `analysis_v2.py`, `run_main_v2.py`), is kept as an independent reproduction.

**Result: the two agree exactly on every headline number.**

| Quantity | Canonical `amendment-2` | Cross-check |
|---|---|---|
| Q1 H1a | 1.88 [1.29, 2.65] | 1.88 [1.29, 2.65] |
| Q1 H1b | 1.61 [1.21, 1.99] | 1.61 [1.21, 1.99] |
| Q1 H1c | -1.24 [-1.70, -0.83] | -1.24 [-1.70, -0.83] |
| Q1 H2 | -1.41 [-1.79, -0.97] | -1.41 [-1.79, -0.97] |
| Q1 H3 | -0.13 [-0.57, 0.26] | -0.13 [-0.57, 0.26] |
| Q1 rare mean log10 error, family D (naive / gld / ce_is / grad_is / const) | 2.11 / 1.84 / 3.35 / 0.23 / 0.44 | same |
| Q1 rare targets per family; excluded; at bracket | 103; 0; 0 | 103; 0; 0 |
| Q2 XOR3 gxi_signed | 0.824 [0.743, 0.889] | 0.824 [0.743, 0.889] |
| Q2 H3 | -0.173 [-0.270, -0.080] | -0.173 [-0.270, -0.080] |

Extra check: the estimators unchanged between the original run and the recompute give identical results on the targets the original bracket did not clip (85 in family D, 126 in L; 0 differences; `q1-rare-output/results_v2/compare_v1_v2.json`).

Meaning: Q1's reversal (gradient importance sampling is best) and Q2's "verdicts follow from a symmetry proof plus a ceiling" are reproduced by independent code. Lesson for the framework: two threads did the same work; check `main` and project memory before starting a recomputation.
