# Q3 rerun: results

Status: machine-checked, not reviewed by a human expert. Checks: step 3 gate (`gate_q3.py`; v1 `gate_results_v1.json`, v2 `gate_results_v2.json`), step 4 tests (`tests/`, incl. a symmetry identity test on real models), step 6 blind design review, 2 rounds (`design-review.md`), step 8 verdicts by the frozen script (`analysis_q3_rerun.py`, `results/analysis.json`), step 9 blind results audit (`results-audit.md`: results stand, 4 minor). Not checked: anything outside the 6-feature, 2-dimension toy; whether the effects are "constructive interference" rather than merging. Cost: 0 EUR (1,100 models, 142 s on 4 CPU cores).

## Short answer
All preregistered verdicts are decisive, but they were decisive in the original study too, except H3a, and H3a was settled by a symmetry proof that the design review found, not by the gate or by more data. The gate, applied as written, asked for 6,000 seeds for a world that cannot exist; the design review caught that before any main data. This rerun is no evidence that the gate improves outcomes.

## Verdicts (Bonferroni over 3, 99.17% intervals; v2.1 spec)
| Hypothesis | Result | Original (30 seeds, 97.5%) |
|---|---|---|
| H1 co-active features placed closer (corr, lambda 0) | **supported**, D = 0.924 [0.875, 0.970] | supported, 0.948 |
| H2 weight decay increases D (corr) | **supported**, +0.332 [0.281, 0.384] | supported, +0.311 |
| H3b anti-correlated features placed apart (anti, lambda 0) | **negative**, D = -0.586 [-0.673, -0.486] | negative, -0.744 |
| H3a check (indep, lambda 0; not a verdict) | passes: -0.013 [-0.074, 0.050], contains 0 | "control not null", [-0.318, 0.140] |

Preregistered secondaries (v2/v2.1): H2 is "mainly merging" by the frozen rule (co-pair cosine +0.341 [0.285, 0.399], other-pair +0.009 [-0.005, 0.024]); the audit notes the rule is close to automatic, so read it as a description. Share of corr models with every represented co-pair at cosine >= 0.999: 3% at lambda 0, 61% at lambda 0.01 (51% if all three pairs must be represented). Sensitivity, nets with all 6 features represented (75 and 88 of 100): H1 0.996 [0.957, 1.030], H2 +0.264 [0.220, 0.309].
Exploratory (audit, not preregistered): the H2 size depends on the 0.1 norm threshold (+0.52 at 0.02); direction holds at every threshold tried.

## Forecasts vs outcome
v2 forecasts: H1 0.99, H2 0.97, H3b 0.99, H3a check null 0.97: all came out as forecast. Co-pair cosine corr lambda 0.01, 80% interval [0.85, 0.97]: 0.903, covered. v1 forecast "H3a artifact 0.30" was impossible (symmetry).

## Reliability (evidence-based)
- **Verdict numbers: high.** Recomputed exactly by a blind auditor; bounds far from thresholds; 0 errors; 1,100 models.
- **Meaning ("correlated features get constructive placement"): low.** The co-active pairs are always active together, so the effect is mostly the two features merging into one direction (both reviews and the audit). Unchanged from the original limit.
