"""Frozen analysis for the Q3 rerun (gate-rerun). Same statistic and rules as the original Q3 spec, except H3a has
three outcomes (see spec.md): null / artifact / inconclusive. Bootstrap over seeds, 97.5% two-sided (1.25% tails),
10,000 resamples, seed 20261214."""
import json, os, sys
import numpy as np

LEVEL_TAILS = (0.0125, 0.9875)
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
    out["H3a"] = ("null" if (i0[1] > -BAND and i0[2] < BAND)
                  else "artifact" if (i0[1] > BAND or i0[2] < -BAND) else "inconclusive")
    a0 = out["D"]["anti|lam=0.0"]
    out["H3b"] = "negative" if a0[2] < 0 else ("positive" if a0[1] > 0 else "inconclusive")
    return out


def verdicts(recs, boot=10000, seed=20261214):
    s = summarise(recs, boot, seed)
    return {h: s[h] for h in ("H1", "H2", "H3a", "H3b")}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    recs = [json.loads(l) for l in open(os.path.join(here, "results", "q3_rerun.jsonl"))]
    out = summarise(recs)
    out["mean_represented"] = {f"{c}|lam={l}": float(np.mean([r["n_represented"] for r in recs if r["cond"] == c and r["lam"] == l]))
                               for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    out["mean_loss"] = {f"{c}|lam={l}": float(np.mean([r["loss"] for r in recs if r["cond"] == c and r["lam"] == l]))
                        for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
    json.dump(out, open(os.path.join(here, "results", "analysis.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
