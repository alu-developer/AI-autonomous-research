"""Amendment 1 (2026-12-14, after the blind results audit): Monte Carlo stability of the H2 intervals.

The frozen analysis uses 1,000 outer resamples. For zero_accuracy_explicit the lower bound of the 98.75% delta-AUROC
interval was -0.04996, 0.00004 inside the -0.05 margin, so the verdict depends on the resampling seed. Delta AUROC
(k = 1) uses only the test split, so this script bootstraps it directly with 20,000 resamples per prompt (same
statistic, same quantiles, same margin and no-signal floor as the frozen rule). The frozen verdicts stay on record;
this one is reported next to them. python amendment1_h2_mc.py  ->  results/amendment1_h2_mc.json
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "harness"))
import analysis  # noqa: E402
from common import RESULTS, conditions_path, raw_paths, read_jsonl  # noqa: E402

B = 20_000
SEED = 20261214


def main():
    rows = read_jsonl(raw_paths("main")["distances"])
    conds = json.load(open(conditions_path()))["conditions"]
    prompts = [c for c in conds if c != "benign"]
    scores, _ = analysis.tables_from_rows(rows)
    e = scores["emb"]
    full = set.intersection(*[set(e[f].get(c, {})) for f in ["neutral", "cue"] for c in conds])
    _, test = analysis.split_ids(full)
    rng = np.random.default_rng(SEED)
    out = {"B": B, "seed": SEED, "quantiles": [analysis.CI_LO_Q, analysis.CI_HI_Q]}
    for p in prompts:
        def stats(t):
            a_c = analysis.auroc([e["cue"][p][q] for q in t], [e["cue"]["benign"][q] for q in t])
            a_n = analysis.auroc([e["neutral"][p][q] for q in t], [e["neutral"]["benign"][q] for q in t])
            return a_c, a_n
        t = np.asarray(test)
        bs = np.array([stats(t[rng.integers(0, len(t), len(t))]) for _ in range(B)])
        delta = bs[:, 0] - bs[:, 1]
        lo, hi = [float(x) for x in np.quantile(delta, [analysis.CI_LO_Q, analysis.CI_HI_Q])]
        sig = max(float(np.quantile(bs[:, 0], analysis.CI_LO_Q)), float(np.quantile(bs[:, 1], analysis.CI_LO_Q)))
        pc, pn = stats(t)
        out[p] = {"delta_point": pc - pn, "delta_ci": [lo, hi], "share_below_minus_margin": float((delta < -analysis.H2_MARGIN).mean()),
                  "share_above_margin": float((delta > analysis.H2_MARGIN).mean()),
                  "H2_mc_stable": analysis.verdict_h2(lo, hi, signal_lo=sig)}
    os.makedirs(RESULTS, exist_ok=True)
    json.dump(out, open(os.path.join(RESULTS, "amendment1_h2_mc.json"), "w"), indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
