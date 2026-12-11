# Author forecasts (written before any pilot run of mine; Q3 superposition-correlation)

Key number per hypothesis = the across-seed mean of D (or the difference of means for H2) that analysis.py reports.
80% intervals are for that point estimate; verdict probabilities are for the frozen verdict rules.

Reasoning in brief: Elhage et al. (2022) toy-model results say correlated features tend to be placed
orthogonally and anti-correlated ones antipodally. In 2-D with 6 features, D is computed relative to the
other 12 pairs, whose mean cosine is pushed negative by packing (mean pair cosine >= -1/(n-1) = -0.2 for n=6
unit vectors, more negative for the "other" subset if co-pairs sit at ~0). So even "orthogonal" co-pairs
can give D > 0. Anti pairs should go antipodal -> strongly negative D.

| Hypothesis | key number | 80% interval | P(supported) | P(inconclusive) | P(opposite / other) |
|---|---|---|---|---|---|
| H1: D, corr, lam=0 | mean D | [0.00, 0.60] | 0.60 | 0.25 | 0.15 (opposite) |
| H2: D(corr,0.01) - D(corr,0) | diff of means | [-0.25, 0.25] | 0.20 | 0.60 | 0.20 (opposite) |
| H3a: D, indep, lam=0 inside [-0.15,0.15] | mean D (and CI) | [-0.10, 0.10] (mean); CI half-width [0.08, 0.25] | 0.45 ("null") | - | 0.55 ("control not null") |
| H3b: D, anti, lam=0 upper bound < 0 | mean D | [-0.90, -0.30] | 0.85 ("negative") | 0.12 | 0.03 ("positive") |

Exploratory: mean represented features (norm>0.1) at indep lam=0: 80% interval [4.0, 6.0]
(I expect the norm threshold to count weakly-used columns as represented at lam=0).
