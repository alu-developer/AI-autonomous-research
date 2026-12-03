"""Q2 amendment-2 analysis. Same verdict rules as the frozen ../analysis.py, with three fixes (see amendment.md):
(N3) a gxi_signed score below TOL * max_i gxi_abs of the same model is numerically zero and is set to exactly 0 before the
AUROC (so it ties); (N4) intervals at the stated 97.5% level (1.25% tails) as primary, 95% reported alongside;
H3 uses 10,000 resamples like every other interval. Sensitivity: TOL in 1e-2, 1e-4, 1e-5, and the uncorrected AUROC."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import harness as h
SEED = 20261202; BOOT = 10000; TOL = 1e-3
LEVELS = {"97.5": 0.0125, "95": 0.025}
TYPES = h.TYPES; METHODS = h.METHODS
recs = [json.loads(l) for l in open("results/q2.jsonl")]
ok = {t: [r for r in recs if r["type"] == t and not r["excluded"]] for t in TYPES}

def aurocs(r, tol):
    out = dict(r["auroc"])
    if tol is not None:
        s = np.array(r["scores"]["gxi_signed"]); s[s < tol * max(r["scores"]["gxi_abs"])] = 0.0
        out["gxi_signed"] = h.auroc(list(s), r["rel"])
    return out

def analyse(tol, alpha):
    rng = np.random.default_rng(SEED)
    A = {t: [aurocs(r, tol) for r in ok[t]] for t in TYPES}
    def ci(vals):
        vals = np.array(vals); b = [vals[rng.integers(0, len(vals), len(vals))].mean() for _ in range(BOOT)]
        return [float(vals.mean()), float(np.quantile(b, alpha)), float(np.quantile(b, 1 - alpha))]
    out = {"mean_auroc": {f"{t}|{m}": ci([a[m] for a in A[t]]) for t in TYPES for m in METHODS}}
    a = out["mean_auroc"]["XOR3|gxi_signed"]; b = out["mean_auroc"]["XOR3|permute"]
    out["H1"] = "supported" if (a[2] < 0.75 and b[1] > 0.9) else "not supported"
    out["H2"] = "supported" if all(out["mean_auroc"][f"MAJ|{m}"][1] > 0.9 for m in METHODS) else "not supported"
    def spread(t, idx):
        means = [np.mean([A[t][i][m] for i in idx[t]]) for m in METHODS]; return max(means) - min(means)
    ds = []
    for _ in range(BOOT):
        idx = {t: rng.integers(0, len(ok[t]), len(ok[t])) for t in TYPES}
        ds.append(0.5 * (spread("XOR3", idx) + spread("MIX", idx)) - spread("MAJ", idx))
    full = {t: range(len(ok[t])) for t in TYPES}
    pt = 0.5 * (spread("XOR3", full) + spread("MIX", full)) - spread("MAJ", full)
    out["H3_spread_diff"] = [float(pt), float(np.quantile(ds, alpha)), float(np.quantile(ds, 1 - alpha))]
    out["H3"] = "supported" if out["H3_spread_diff"][1] > 0.2 else ("not supported" if out["H3_spread_diff"][2] < 0.2 else "inconclusive")
    return out

res = {"n_models": {t: len(ok[t]) for t in TYPES}, "n_excluded": {t: sum(1 for r in recs if r["type"] == t and r["excluded"]) for t in TYPES},
       "reproduces_original_auroc": None, "primary": {}, "sensitivity": {}}
orig = {(r["type"], r["seed"]): r for r in map(json.loads, open("../results/q2.jsonl"))}
res["reproduces_original_auroc"] = {m: sum(orig[(r["type"], r["seed"])]["auroc"][m] == r["auroc"][m] for r in recs) for m in METHODS} | {"of": len(recs)}
res["max_gxi_signed_over_max_gxi_abs"] = {t: float(max(max(r["scores"]["gxi_signed"]) / max(r["scores"]["gxi_abs"]) for r in ok[t])) for t in TYPES}
res["min_relevant_gxi_signed_over_max_gxi_abs"] = {t: float(min(min(r["scores"]["gxi_signed"][i] for i in r["rel"]) / max(r["scores"]["gxi_abs"]) for r in ok[t])) for t in TYPES}
res["max_oddness"] = {t: float(max(r["oddness"] for r in ok[t])) for t in TYPES}
for lv, al in LEVELS.items():
    res["primary"][lv] = analyse(TOL, al)
for tol in (1e-2, 1e-4, 1e-5, None):
    o = analyse(tol, LEVELS["97.5"])
    res["sensitivity"][f"tol={tol}"] = {k: o[k] for k in ("H1", "H2", "H3", "H3_spread_diff")} | {f"{t}|gxi_signed": o["mean_auroc"][f"{t}|gxi_signed"] for t in TYPES}
json.dump(res, open("results/analysis_a2.json", "w"), indent=1); print(json.dumps(res, indent=1))
