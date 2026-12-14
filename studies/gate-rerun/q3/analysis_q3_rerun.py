"""Frozen analysis for the Q3 rerun (gate-rerun), v2 after design review round 1. Same statistic D as the original.
Primary: H1, H2, H3b, with Bonferroni-corrected intervals for 3 tests (two-sided 1 - 0.025/3 = 99.17%).
H3a is no longer a verdict: E[D] = 0 in `indep` by exchangeability (spec v2), so it is reported as an estimate and a
symmetry/code check (`verdicts` still returns its three-way label for the gate script, as 'check'). Secondary
(preregistered in v2): mean co-pair and other-pair cosines, share of models with co-pair cosine >= 0.999.
Bootstrap over seeds, 10,000 resamples, seed 20261214."""
import json, os, sys
import numpy as np

LEVEL_TAILS = (0.0125 / 3, 1 - 0.0125 / 3)
BAND = 0.15


def _get(recs, c, l):
    return np.array([r["D"] for r in recs if r["cond"] == c and r["lam"] == l and r["D"] is not None])


def _ci(v, rng, boot):
    idx = rng.integers(0, len(v), (boot, len(v)))
    b = v[idx].mean(1)
    return [float(v.mean()), float(np.quantile(b, LEVEL_TAILS[0])), float(np.quantile(b, LEVEL_TAILS[1]))]


def _cidiff(a, b, rng, boot):
    da = a[rng.integers(0, len(a), (boot, len(a)))].mean(1)
    db = b[rng.integers(0, len(b), (boot, len(b)))].mean(1)
    d = da - db
    return [float(a.mean() - b.mean()), float(np.quantile(d, LEVEL_TAILS[0])), float(np.quantile(d, LEVEL_TAILS[1]))]


def summarise(recs, boot=10000, seed=20261214):
    rng = np.random.default_rng(seed)
    out = {"D": {}, "n_used": {}}
    for c in ("indep", "corr", "anti"):
        for l in (0.0, 0.01):
            v = _get(recs, c, l)
            out["n_used"][f"{c}|lam={l}"] = int(len(v))
            if len(v): out["D"][f"{c}|lam={l}"] = _ci(v, rng, boot)
    out["H2_wd_effect_corr"] = _cidiff(_get(recs, "corr", 0.01), _get(recs, "corr", 0.0), rng, boot)
    c = out["D"]["corr|lam=0.0"]
    out["H1"] = "supported" if c[1] > 0 else ("opposite direction" if c[2] < 0 else "inconclusive")
    w = out["H2_wd_effect_corr"]
    out["H2"] = "supported" if w[1] > 0 else ("opposite direction" if w[2] < 0 else "inconclusive")
    i0 = out["D"]["indep|lam=0.0"]
    out["H3a_check"] = ("null" if (i0[1] > -BAND and i0[2] < BAND)
                  else "artifact" if (i0[1] > BAND or i0[2] < -BAND) else "inconclusive")
    a0 = out["D"]["anti|lam=0.0"]
    out["H3b"] = "negative" if a0[2] < 0 else ("positive" if a0[1] > 0 else "inconclusive")
    return out


def components(recs, min_norm=0.1):
    """Secondary (v2): mean cosine of co-active pairs, of other pairs, and share of models with co-pair cosine >= 0.999."""
    pairs = [(0, 1), (2, 3), (4, 5)]; allp = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    out = {}
    for c in ("indep", "corr", "anti"):
        for l in (0.0, 0.01):
            co_m, ot_m, ceil = [], [], []
            for r in recs:
                if r["cond"] != c or r["lam"] != l or r.get("W") is None: continue
                W = np.array(r["W"]); n = np.linalg.norm(W, axis=0); rep = n > min_norm
                cos = lambda i, j: float(W[:, i] @ W[:, j] / (n[i] * n[j]))
                co = [cos(i, j) for i, j in pairs if rep[i] and rep[j]]
                ot = [cos(i, j) for i, j in allp if (i, j) not in pairs and rep[i] and rep[j]]
                if co and ot:
                    co_m.append(np.mean(co)); ot_m.append(np.mean(ot)); ceil.append(min(co) >= 0.999)
            if co_m:
                out[f"{c}|lam={l}"] = {"co_pair_cos": float(np.mean(co_m)), "other_pair_cos": float(np.mean(ot_m)),
                                      "share_all_co_pairs_ge_0.999": float(np.mean(ceil)), "n": len(co_m)}
    return out


def verdicts(recs, boot=10000, seed=20261214):
    s = summarise(recs, boot, seed)
    return {h: s[h] for h in ("H1", "H2", "H3a_check", "H3b")}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    recs = [json.loads(l) for l in open(os.path.join(here, "results", "q3_rerun.jsonl"))]
    errors = [r for r in recs if r.get("error")]
    recs_ok = [r for r in recs if not r.get("error")]
    out = summarise(recs_ok)
    out["errors_per_cell"] = {f"{c}|lam={l}": sum(1 for r in errors if r["cond"] == c and r["lam"] == l) for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    out["excluded_D_none_per_cell"] = {f"{c}|lam={l}": sum(1 for r in recs_ok if r["cond"] == c and r["lam"] == l and r["D"] is None) for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    out["secondary_components"] = components(recs_ok)
    recs = recs_ok
    out["mean_represented"] = {f"{c}|lam={l}": float(np.mean([r["n_represented"] for r in recs if r["cond"] == c and r["lam"] == l]))
                               for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    out["mean_loss"] = {f"{c}|lam={l}": float(np.mean([r["loss"] for r in recs if r["cond"] == c and r["lam"] == l]))
                        for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    json.dump(out, open(os.path.join(here, "results", "analysis.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
