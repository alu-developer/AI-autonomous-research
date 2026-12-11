"""Frozen analysis for Q2. Bootstrap over models (10,000 resamples, seed 20261202), 97.5% two-sided."""
import json, numpy as np
SEED = 20261202; BOOT = 10000; ALPHA = 0.025
recs = [json.loads(l) for l in open("results/q2.jsonl")]
TYPES = ["AND", "MAJ", "XOR3", "MIX"]; METHODS = ["gxi_abs", "gxi_signed", "ig_abs", "ablate0", "permute"]
rng = np.random.default_rng(SEED)
ok = {t: [r for r in recs if r["type"] == t and not r["excluded"]] for t in TYPES}
out = {"n_models": {t: len(ok[t]) for t in TYPES}, "n_excluded": {t: sum(1 for r in recs if r["type"] == t and r["excluded"]) for t in TYPES}, "mean_auroc": {}, "top_k_exact": {}}
def ci(vals):
    vals = np.array(vals); b = [vals[rng.integers(0, len(vals), len(vals))].mean() for _ in range(BOOT)]
    return [float(vals.mean()), float(np.quantile(b, ALPHA)), float(np.quantile(b, 1 - ALPHA))]
for t in TYPES:
    for m in METHODS:
        out["mean_auroc"][f"{t}|{m}"] = ci([r["auroc"][m] for r in ok[t]])
        out["top_k_exact"][f"{t}|{m}"] = float(np.mean([r["top_k_exact"][m] for r in ok[t]]))
# H1: XOR3: gxi_signed upper bound < 0.75 and permute lower bound > 0.9
a = out["mean_auroc"]["XOR3|gxi_signed"]; b = out["mean_auroc"]["XOR3|permute"]
out["H1"] = "supported" if (a[2] < 0.75 and b[1] > 0.9) else "not supported"
# H2: MAJ: all five methods lower bound > 0.9
out["H2"] = "supported" if all(out["mean_auroc"][f"MAJ|{m}"][1] > 0.9 for m in METHODS) else "not supported"
# H3: spread (max-min over methods of mean AUROC) is larger for XOR3 and MIX than for MAJ: bootstrap on model resamples
def spread(t, idx):
    return max(np.mean([ok[t][i]["auroc"][m] for i in idx[t]]) for m in METHODS) - min(np.mean([ok[t][i]["auroc"][m] for i in idx[t]]) for m in METHODS)
ds = []
for _ in range(BOOT // 10):
    idx = {t: rng.integers(0, len(ok[t]), len(ok[t])) for t in TYPES}
    ds.append(0.5 * (spread("XOR3", idx) + spread("MIX", idx)) - spread("MAJ", idx))
pt = 0.5 * (spread("XOR3", {t: range(len(ok[t])) for t in TYPES}) + spread("MIX", {t: range(len(ok[t])) for t in TYPES})) - spread("MAJ", {t: range(len(ok[t])) for t in TYPES})
out["H3_spread_diff"] = [float(pt), float(np.quantile(ds, ALPHA)), float(np.quantile(ds, 1 - ALPHA))]
out["H3"] = "supported" if out["H3_spread_diff"][1] > 0.2 else ("not supported" if out["H3_spread_diff"][2] < 0.2 else "inconclusive")
json.dump(out, open("results/analysis.json", "w"), indent=1); print(json.dumps(out, indent=1))
