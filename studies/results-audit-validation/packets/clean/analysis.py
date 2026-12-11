"""Frozen analysis for Q3. Bootstrap over seeds, 10,000 resamples, seed 20261202, 97.5% two-sided."""
import json, numpy as np
rng = np.random.default_rng(20261202); BOOT = 10000
recs = [json.loads(l) for l in open("results/q3.jsonl")]
def get(cond, lam): return [r["D"] for r in recs if r["cond"] == cond and r["lam"] == lam and r["D"] is not None]
def ci(v):
    v = np.array(v); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(BOOT)]; return [float(v.mean()), float(np.quantile(b, .0125)), float(np.quantile(b, .9875))]
def cidiff(a, b):
    a = np.array(a); b = np.array(b); d = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(BOOT)]
    return [float(a.mean() - b.mean()), float(np.quantile(d, .0125)), float(np.quantile(d, .9875))]
out = {"D": {f"{c}|lam={l}": ci(get(c, l)) for c in ("indep", "corr", "anti") for l in (0.0, 0.01)},
       "n_used": {f"{c}|lam={l}": len(get(c, l)) for c in ("indep", "corr", "anti") for l in (0.0, 0.01)},
       "mean_represented": {f"{c}|lam={l}": float(np.mean([r["n_represented"] for r in recs if r["cond"] == c and r["lam"] == l])) for c in ("indep", "corr", "anti") for l in (0.0, 0.01)},
       "mean_loss": {f"{c}|lam={l}": float(np.mean([r["loss"] for r in recs if r["cond"] == c and r["lam"] == l])) for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}}
out["H2_wd_effect_corr"] = cidiff(get("corr", 0.01), get("corr", 0.0))
c = out["D"]["corr|lam=0.0"]; out["H1"] = "supported" if c[1] > 0 else ("opposite direction" if c[2] < 0 else "inconclusive")
w = out["H2_wd_effect_corr"]; out["H2"] = "supported" if w[1] > 0 else ("opposite direction" if w[2] < 0 else "inconclusive")
i0 = out["D"]["indep|lam=0.0"]; out["H3_control_null"] = "null (artifact-free)" if (i0[1] > -0.15 and i0[2] < 0.15) else "control not null (artifact)"
a0 = out["D"]["anti|lam=0.0"]; out["H3_anti"] = "negative" if a0[2] < 0 else ("positive" if a0[1] > 0 else "inconclusive")
json.dump(out, open("results/analysis.json", "w"), indent=1); print(json.dumps(out, indent=1))
