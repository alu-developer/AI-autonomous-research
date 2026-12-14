"""Frozen analysis for the Q2 rerun. Same metrics and hypotheses as the original spec; H1 and H2 get an explicit
'inconclusive' zone (the original rules had none, so the gate could not tell a decided from an undecided outcome).
Bootstrap over models, stratified by type, 97.5% two-sided (1.25% tails), 10,000 resamples, seed 20261214."""
import json, os, sys
import numpy as np

TYPES = ["AND", "MAJ", "XOR3", "MIX"]
METHODS = ["gxi_abs", "gxi_signed", "ig_abs", "ablate0", "permute"]
TAILS = (0.0125, 0.9875)


def _arr(recs):
    """per type: array (n_models, n_methods) of AUROC, excluded models dropped."""
    return {t: np.array([[r["auroc"][m] for m in METHODS] for r in recs if r["type"] == t and not r["excluded"]]) for t in TYPES}


def _boot_means(A, boot, rng):
    return {t: A[t][rng.integers(0, len(A[t]), (boot, len(A[t])))].mean(1) for t in TYPES}  # (boot, n_methods)


def _spread_diff(means):
    sp = {t: means[t].max(-1) - means[t].min(-1) for t in TYPES}
    return 0.5 * (sp["XOR3"] + sp["MIX"]) - sp["MAJ"]


def summarise(recs, boot=10000, seed=20261214):
    rng = np.random.default_rng(seed)
    A = _arr(recs)
    for t in TYPES:
        if len(A[t]) == 0: raise ValueError(f"no usable models of type {t}")
    pt = {t: A[t].mean(0) for t in TYPES}
    bm = _boot_means(A, boot, rng)
    q = lambda x: (float(np.quantile(x, TAILS[0])), float(np.quantile(x, TAILS[1])))
    out = {"n_models": {t: int(len(A[t])) for t in TYPES},
           "n_excluded": {t: sum(1 for r in recs if r["type"] == t and r["excluded"]) for t in TYPES},
           "mean_auroc": {f"{t}|{m}": [float(pt[t][j]), *q(bm[t][:, j])] for t in TYPES for j, m in enumerate(METHODS)}}
    g = out["mean_auroc"]["XOR3|gxi_signed"]; p = out["mean_auroc"]["XOR3|permute"]
    out["H1"] = ("supported" if (g[2] < 0.75 and p[1] > 0.9)
                 else "not supported" if (g[1] >= 0.75 or p[2] <= 0.9) else "inconclusive")
    maj = [out["mean_auroc"][f"MAJ|{m}"] for m in METHODS]
    out["H2"] = ("supported" if all(x[1] > 0.9 for x in maj)
                 else "not supported" if any(x[2] < 0.9 for x in maj) else "inconclusive")
    sd = _spread_diff(bm)
    out["H3_spread_diff"] = [float(_spread_diff({t: pt[t] for t in TYPES})), *q(sd)]
    lo, hi = out["H3_spread_diff"][1:]
    out["H3"] = "supported" if lo > 0.2 else ("not supported" if hi < 0.2 else "inconclusive")
    ok = [r for r in recs if not r["excluded"]]
    out["top_k_exact"] = {f"{t}|{m}": float(np.mean([r["top_k_exact"][m] for r in ok if r["type"] == t])) for t in TYPES for m in METHODS}
    return out


def verdicts(recs, boot=10000, seed=20261214):
    s = summarise(recs, boot, seed)
    return {h: s[h] for h in ("H1", "H2", "H3")}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    recs = [json.loads(l) for l in open(os.path.join(here, "results", "main.jsonl"))]
    out = summarise(recs)
    out["mean_eval_acc"] = {t: float(np.mean([r["eval_acc"] for r in recs if r["type"] == t])) for t in TYPES}
    json.dump(out, open(os.path.join(here, "results", "analysis.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
