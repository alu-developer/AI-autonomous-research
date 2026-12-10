# Q3 results (machine-computed from `results/q3.jsonl` by the frozen `analysis.py`; not human-reviewed)

> **Erratum (2026-12-03, from the retroactive blind design review, `../design-review-test/results.md`; machine-produced, not human-reviewed).** The intervals are 95%, not 97.5%. The loss sums over the 6 features, not the mean squared error the spec names, so lambda = 0.01 acts like a 6x larger penalty on the mean scale. With perfectly co-active pairs, H1 and H2 measure pairs merging into one direction (reviewers confirmed this in pilots); H3a could not pass with 30 seeds. Numbers were not recomputed.
>
> **Amendment 2 (2026-12-03):** intervals recomputed at the stated 97.5% level from the same data: `amendment-2/results.md`. All verdicts unchanged.



30 seeds per cell, none excluded. D = mean cosine of co-active pairs minus mean cosine of other pairs. Intervals: 97.5% bootstrap over seeds.

| Condition | lambda 0 | lambda 0.01 |
|---|---|---|
| indep (control) | -0.089 [-0.290, 0.111] | 0.120 [-0.071, 0.292] |
| corr (pairs always co-active) | **0.948** [0.892, 1.002] | **1.258** [1.230, 1.286] |
| anti (pairs never co-active) | **-0.744** [-0.809, -0.674] | -0.895 [-0.936, -0.824] |

Mean represented features (out of 6): 4.4-5.8; mean loss 0.055 (corr, 0) to 0.106 (indep, 0.01).

## Verdicts by the frozen rules
- H1 (correlated features placed more alike at lambda 0): **supported** (D = 0.95).
- H2 (weight decay raises D in `corr`): **supported** (+0.31 [0.25, 0.37]).
- H3a (control is null, interval inside [-0.15, 0.15]): **not met**: the control's interval [-0.29, 0.11] is too wide to show zero within the limit. The point estimate is near zero (-0.09) and the interval contains zero, so there is no sign of an index artifact, but by my own rule I cannot claim the control passed.
- H3b (anti-correlated pairs placed apart): **supported** (D = -0.74).

## Exploratory (no verdict)
Mean cosine of co-active pairs: 0.60 (corr, lambda 0; 48% of pairs above 0.9), 0.91 (corr, lambda 0.01; 88% above 0.9), against -0.25 and -0.20 in the control. In `anti` the pair members sit at cosine -0.78 and -0.91, i.e. nearly opposite.

## What this says (narrow)
1. In this minimal toy, features that are always active together are put in nearly the same direction, more so with weight decay; features that are never active together are put in nearly opposite directions. This is the direction of the 2026 claim (Prieto et al.), reproduced in the smallest possible setting.
2. It does not distinguish "constructive interference between separate features" from "two always-co-active features effectively sharing one direction". With perfect co-activation the second reading is likely, so the miniature supports the direction of the effect but not the mechanism in the paper's richer setting.
3. The effect is much larger than I expected (see the forecast scoring).
