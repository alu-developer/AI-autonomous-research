"""Q2 amendment-2 analysis (revised after review round 1, before any amended data). Same verdict rules as the frozen
../analysis.py, with these changes (see amendment.md):
(N3) on MAJ and XOR3, which are odd functions, gxi_signed is identically 0 in exact arithmetic (proof in amendment.md),
     so its AUROC is set to its exact value 0.5 (all bits tie). AND and MIX, and all other methods, are uncorrected.
     Sensitivity: the uncorrected AUROC everywhere (it ranks the numerical residue, which the review found carries rank
     information on XOR3).
(N4) intervals at the stated 97.5% level (1.25% tails) as primary, 95% alongside; H3 uses 10,000 resamples."""
import json, os, sys, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; os.chdir(HERE); sys.path.insert(0, str(HERE.parent))
import harness as h
SEED = 20261202; BOOT = 10000; ODD = {"MAJ", "XOR3"}
LEVELS = {"97.5": 0.0125, "95": 0.025}
TYPES = h.TYPES; METHODS = h.METHODS
recs = [json.loads(l) for l in open("results/q2.jsonl")]
ok = {t: [r for r in recs if r["type"] == t and not r["excluded"]] for t in TYPES}

RATIO_MAX, ODDNESS_MAX = 1e-2, 0.1   # precondition fixed before the data (round-2 review R2-7)
def near_odd(r):
    return max(r["scores"]["gxi_signed"]) / max(r["scores"]["gxi_abs"]) < RATIO_MAX and r["oddness"] < ODDNESS_MAX

def aurocs(r, analytic):
    out = dict(r["auroc"])
    if analytic and r["type"] in ODD and near_odd(r): out["gxi_signed"] = 0.5   # a model failing the precondition stays uncorrected and is listed
    return out

def analyse(analytic, alpha):
    rng = np.random.default_rng(SEED)
    A = {t: [aurocs(r, analytic) for r in ok[t]] for t in TYPES}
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
    out["top_k_exact"] = {f"{t}|{m}": ("undefined (all bits tie by proof)" if (analytic and m == "gxi_signed" and t in ODD)
                                       else float(np.mean([r["top_k_exact"][m] for r in ok[t]]))) for t in TYPES for m in METHODS}
    if analytic:
        out["verdict_status"] = "H1-H3 are determined by the symmetry proof plus the ceiling of the other four methods; not empirical findings"
    return out

orig = {(r["type"], r["seed"]): r for r in map(json.loads, open(HERE.parent / "results" / "q2.jsonl"))}
okall = [r for t in TYPES for r in ok[t]]
res = {"n_models": {t: len(ok[t]) for t in TYPES}, "n_excluded": {t: sum(1 for r in recs if r["type"] == t and r["excluded"]) for t in TYPES},
       "same_exclusions_as_original": all(orig[(r["type"], r["seed"])]["excluded"] == r["excluded"] for r in recs),
       "reproduces_original_auroc": {m: sum(orig[(r["type"], r["seed"])].get("auroc", {}).get(m) == r["auroc"][m] for r in okall) for m in METHODS} | {"of": len(okall)},
       "max_gxi_signed_over_max_gxi_abs": {t: float(max(max(r["scores"]["gxi_signed"]) / max(r["scores"]["gxi_abs"]) for r in ok[t])) for t in TYPES},
       "max_oddness": {t: float(max(r["oddness"] for r in ok[t])) for t in TYPES},
       "odd_type_models_failing_precondition": [f'{r["type"]}-{r["seed"]}' for t in ODD for r in ok[t] if not near_odd(r)],
       "primary": {lv: analyse(True, al) for lv, al in LEVELS.items()},
       "sensitivity_uncorrected": {lv: analyse(False, al) for lv, al in LEVELS.items()}}
json.dump(res, open("results/analysis_a2.json", "w"), indent=1); print(json.dumps(res, indent=1))
