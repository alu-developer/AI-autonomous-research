"""Amendment 1 analysis for Q2: frozen analysis.py with 97.5% intervals and 10,000 H3 resamples (as the spec says). Verdicts by the frozen rules plus a reading label per hypothesis (crosscheck-plan.md, revised). Writes results/analysis_v2.json."""
import json, numpy as np
SEED = 20261202; BOOT = 10000; ALPHA = 0.0125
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
for _ in range(BOOT):
    idx = {t: rng.integers(0, len(ok[t]), len(ok[t])) for t in TYPES}
    ds.append(0.5 * (spread("XOR3", idx) + spread("MIX", idx)) - spread("MAJ", idx))
pt = 0.5 * (spread("XOR3", {t: range(len(ok[t])) for t in TYPES}) + spread("MIX", {t: range(len(ok[t])) for t in TYPES})) - spread("MAJ", {t: range(len(ok[t])) for t in TYPES})
out["H3_spread_diff"] = [float(pt), float(np.quantile(ds, ALPHA)), float(np.quantile(ds, 1 - ALPHA))]
out["H3"] = "supported" if out["H3_spread_diff"][1] > 0.2 else ("not supported" if out["H3_spread_diff"][2] < 0.2 else "inconclusive")
# Reading labels computed from the numbers (amendment-2 round-2 minor 4). gxi_signed is zero by symmetry on odd functions (MAJ, XOR3), so its
# AUROC there ranks numerical residue; the other four methods are "at ceiling" if every type's lower bound is above 0.98.
OTHERS = [m for m in METHODS if m != "gxi_signed"]
ceiling = all(out["mean_auroc"][f"{t}|{m}"][1] > 0.98 for t in TYPES for m in OTHERS)
h1_via_signed = not (out["mean_auroc"]["XOR3|gxi_signed"][2] < 0.75) and out["mean_auroc"]["XOR3|permute"][1] > 0.9
h2_via_signed = all(out["mean_auroc"][f"MAJ|{m}"][1] > 0.9 for m in OTHERS) and not out["mean_auroc"]["MAJ|gxi_signed"][1] > 0.9
out["other_methods_at_ceiling"] = ceiling
out["reading"] = {"H1": "not applicable: decided by gxi_signed on XOR3, uninformative by symmetry" if h1_via_signed else "decided by permute or by a non-degenerate gxi_signed result; read with care",
                  "H2": "not applicable: fails only through gxi_signed on MAJ, uninformative by symmetry" if h2_via_signed else "not set by gxi_signed alone; read with care",
                  "H3": "not applicable: spread set by gxi_signed and the ceiling of the other four methods" if ceiling else "other methods not all at ceiling; read with care"}
out["frozen_rule_output"] = {k: out.pop(k) for k in ("H1", "H2", "H3")}
json.dump(out, open("results/analysis_v2.json", "w"), indent=1); print(json.dumps(out, indent=1))
