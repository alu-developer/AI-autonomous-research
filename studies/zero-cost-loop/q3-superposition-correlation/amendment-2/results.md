# Q3 amendment 2: intervals at the stated level (re-analysis only; machine-produced, not human-reviewed)

**Yes, Q3's interval statement needed correcting.** The spec, `analysis.py` and `results.md` say "97.5% two-sided", but the code takes the 2.5% and 97.5% quantiles, i.e. 95% intervals (review finding N4). No re-run is needed: `analysis_a2.py` is the frozen analysis with the level as a parameter, run on the original `../results/q3.jsonl`. At 95% it reproduces the original `analysis.json` exactly. The other Q3 review findings (summed loss, H1/H2 measuring merging of always-co-active pairs, H3a unreachable with 30 seeds) are not changed here; they remain in the erratum in `../results.md`.

| D (co-active minus other pairs) | 95% (as originally reported) | 97.5% (stated level) |
|---|---|---|
| indep, lambda 0 | -0.089 [-0.290, 0.111] | -0.089 [-0.318, 0.140] |
| indep, lambda 0.01 | 0.120 [-0.071, 0.292] | 0.120 [-0.100, 0.313] |
| corr, lambda 0 | 0.948 [0.892, 1.002] | 0.948 [0.883, 1.009] |
| corr, lambda 0.01 | 1.258 [1.230, 1.286] | 1.258 [1.225, 1.290] |
| anti, lambda 0 | -0.744 [-0.809, -0.674] | -0.744 [-0.816, -0.664] |
| anti, lambda 0.01 | -0.895 [-0.936, -0.824] | -0.895 [-0.939, -0.806] |
| H2: corr, lambda 0.01 minus 0 | 0.311 [0.249, 0.373] | 0.311 [0.241, 0.380] |

Verdicts at 97.5%: identical to the original (H1 supported, H2 supported, H3a not met, H3b negative). The intervals widen slightly; no verdict is near its bound except H3a, which was already not met and is further from being met.
