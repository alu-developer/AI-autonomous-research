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
    out["H3a_check_contains_0"] = bool(i0[1] <= 0 <= i0[2])  # v2.1 primary form of the check (review round 2)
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


def sensitivity_6feature(recs, boot=10000, seed=20261215):
    """v2.1 sensitivity (review round 2, problem 5): H1/H2 on models with all 6 features represented."""
    six = [r for r in recs if r.get("n_represented") == 6]
    rng = np.random.default_rng(seed)
    c0, c1 = _get(six, "corr", 0.0), _get(six, "corr", 0.01)
    return {"n": {"corr|0.0": int(len(c0)), "corr|0.01": int(len(c1))},
            "H1_D_corr_lam0": _ci(c0, rng, boot) if len(c0) else None,
            "H2_effect": _cidiff(c1, c0, rng, boot) if len(c0) and len(c1) else None}


def merging_rule(recs, boot=10000, seed=20261216):
    """v2.1 preregistered reading rule for H2 (review round 2, problem 4): per-model mean co-pair and other-pair cosines
    in corr; differences lambda 0.01 minus 0 with 99.17% intervals. 'H2 is mainly merging' if the co-pair change has
    lower bound > 0 and the other-pair change's interval lies within [-0.1, 0.1]; otherwise 'not mainly merging'."""
    pairs = [(0, 1), (2, 3), (4, 5)]; allp = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    def comp(l):
        co_m, ot_m = [], []
        for r in recs:
            if r["cond"] != "corr" or r["lam"] != l or r.get("W") is None: continue
            W = np.array(r["W"]); n = np.linalg.norm(W, axis=0); rep = n > 0.1
            cos = lambda i, j: float(W[:, i] @ W[:, j] / (n[i] * n[j]))
            co = [cos(i, j) for i, j in pairs if rep[i] and rep[j]]
            ot = [cos(i, j) for i, j in allp if (i, j) not in pairs and rep[i] and rep[j]]
            if co and ot: co_m.append(np.mean(co)); ot_m.append(np.mean(ot))
        return np.array(co_m), np.array(ot_m)
    rng = np.random.default_rng(seed)
    co0, ot0 = comp(0.0); co1, ot1 = comp(0.01)
    dco = _cidiff(co1, co0, rng, boot); dot = _cidiff(ot1, ot0, rng, boot)
    reading = "mainly merging" if (dco[1] > 0 and dot[1] >= -0.1 and dot[2] <= 0.1) else "not mainly merging"
    return {"delta_co_pair_cos": dco, "delta_other_pair_cos": dot, "reading": reading}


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
    out["H2_reading_rule"] = merging_rule(recs_ok)
    out["sensitivity_6feature"] = sensitivity_6feature(recs_ok)
    recs = recs_ok
    out["mean_represented"] = {f"{c}|lam={l}": float(np.mean([r["n_represented"] for r in recs if r["cond"] == c and r["lam"] == l]))
                               for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    out["mean_loss"] = {f"{c}|lam={l}": float(np.mean([r["loss"] for r in recs if r["cond"] == c and r["lam"] == l]))
                        for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    json.dump(out, open(os.path.join(here, "results", "analysis.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
