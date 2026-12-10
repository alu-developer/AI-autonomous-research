"""Q1 amendment-2 analysis: the frozen ../analysis.py, verbatim except that the interval level is a parameter (fix N4)
and results come from this folder. Primary level 97.5% (1.25% tails, the level the spec states); 95% reported alongside.
Original docstring: Frozen analysis for Q1. Reads results/D.jsonl and results/L.jsonl, writes results/analysis.json. Settings fixed in spec.md."""
import json, os, pathlib, numpy as np
os.chdir(pathlib.Path(__file__).resolve().parent) if __name__ == "__main__" else None
FLOOR = 1e-12; BOOT = 10000; SEED = 20261202; ALPHA = 0.025; RARE = 1e-4; H2_MARGIN = 0.25
EST = ["naive", "gld", "ce_is", "grad_is"]

def load(fam):
    return [json.loads(l) for l in open(f"results/{fam}.jsonl")]

def scores(recs):
    """per target: median over repeats of |log10 (p_hat / p)|, fraction within a factor 2; constant baseline leave-one-model-out"""
    ok = [r for r in recs if not r["excluded"]]
    logp = np.array([np.log10(r["p"]) for r in ok]); seeds = np.array([r["seed"] for r in ok])
    out = []
    for i, r in enumerate(ok):
        s = {"seed": r["seed"], "p": r["p"]}
        for e in EST:
            v = np.maximum(np.array(r["est"][e]), FLOOR)
            err = np.abs(np.log10(v) - np.log10(r["p"]))
            s[e] = float(np.median(err)); s[e + "_w2"] = float(np.mean(err <= np.log10(2)))
        const = logp[seeds != r["seed"]].mean()
        s["const"] = float(abs(const - np.log10(r["p"])))
        out.append(s)
    return out

def boot_diff(a_scores, b_scores, key_a, key_b, rng, sel=lambda s: True):
    """cluster bootstrap over models: mean of (key_a - key_b) on selected targets"""
    sa = [s for s in a_scores if sel(s)]
    seeds = sorted({s["seed"] for s in sa}); by = {k: [s for s in sa if s["seed"] == k] for k in seeds}
    def stat(sample):
        vals = [s[key_a] - s[key_b] for k in sample for s in by[k]]
        return float(np.mean(vals))
    pt = stat(seeds); bs = [stat(list(rng.choice(seeds, len(seeds)))) for _ in range(BOOT)]
    return pt, float(np.quantile(bs, ALPHA)), float(np.quantile(bs, 1 - ALPHA))

def run(alpha):
    global ALPHA
    ALPHA = alpha
    rng = np.random.default_rng(SEED)
    S = {f: scores(load(f)) for f in ("D", "L")}
    rare = lambda s: s["p"] < RARE
    out = {"n_targets": {f: len(S[f]) for f in S}, "n_excluded": {f: sum(r["excluded"] for r in load(f)) for f in S}, "means": {}, "tests": {}}
    for f in S:
        for bin_name, sel in (("rare(p<1e-4)", rare), ("all", lambda s: True), ("moderate(p>=1e-4)", lambda s: s["p"] >= RARE)):
            sub = [s for s in S[f] if sel(s)]
            out["means"][f"{f}|{bin_name}"] = {k: float(np.mean([s[k] for s in sub])) for k in EST + ["const"]} | {k + "_w2": float(np.mean([s[k + "_w2"] for s in sub])) for k in EST} | {"n": len(sub)}
    D = S["D"]
    t = out["tests"]
    t["H1a naive-grad_is (D, rare)"] = boot_diff(D, D, "naive", "grad_is", rng, rare)
    t["H1b gld-grad_is (D, rare)"] = boot_diff(D, D, "gld", "grad_is", rng, rare)
    t["H1c naive-ce_is (D, rare)"] = boot_diff(D, D, "naive", "ce_is", rng, rare)
    t["H2 const-gld (D, rare)"] = boot_diff(D, D, "const", "gld", rng, rare)
    # H3 interaction: independent bootstrap in each family
    def gd(f):
        return boot_diff(S[f], S[f], "gld", "grad_is", rng, rare)
    dD, dL = gd("D"), gd("L")
    # combine by bootstrapping both again jointly
    def stat_fam(f, sample, by):
        return float(np.mean([s["gld"] - s["grad_is"] for k in sample for s in by[k]]))
    byf = {}
    for f in ("D", "L"):
        sa = [s for s in S[f] if rare(s)]; seeds = sorted({s["seed"] for s in sa}); byf[f] = (seeds, {k: [s for s in sa if s["seed"] == k] for k in seeds})
    inter = [stat_fam("D", list(rng.choice(byf["D"][0], len(byf["D"][0]))), byf["D"][1]) - stat_fam("L", list(rng.choice(byf["L"][0], len(byf["L"][0]))), byf["L"][1]) for _ in range(BOOT)]
    t["H3 interaction (gld-grad_is)_D - (gld-grad_is)_L (rare)"] = (dD[0] - dL[0], float(np.quantile(inter, ALPHA)), float(np.quantile(inter, 1 - ALPHA)))
    v = {}
    v["H1"] = "supported" if all(t[k][1] > 0 for k in ("H1a naive-grad_is (D, rare)", "H1b gld-grad_is (D, rare)", "H1c naive-ce_is (D, rare)")) else "not supported"
    h2 = t["H2 const-gld (D, rare)"]
    v["H2"] = "supported (GLD clearly better than constant)" if h2[1] > H2_MARGIN else ("GLD not clearly better than constant (upper bound below margin)" if h2[2] < H2_MARGIN else "inconclusive")
    h3 = t["H3 interaction (gld-grad_is)_D - (gld-grad_is)_L (rare)"]
    v["H3"] = "supported" if h3[1] > 0 else ("opposite direction" if h3[2] < 0 else "inconclusive")
    out["verdicts"] = v
    return out

if __name__ == "__main__":
    res = {"97.5": run(0.0125), "95": run(0.025)}
    # Descriptives added in round 1 of the amendment review (no verdicts): floor hits per estimator, and the two
    # components of the H3 interaction, so a reader can see which arm moves between families.
    desc = {}
    for f in ("D", "L"):
        recs = [r for r in load(f) if not r["excluded"] and r["p"] < RARE]
        desc[f] = {e: {"floor_hits": int(sum(v <= FLOOR for r in recs for v in r["est"][e])), "of": 10 * len(recs)} for e in EST}
    S = {f: [s for s in scores(load(f)) if s["p"] < RARE] for f in ("D", "L")}
    desc["H3_components_mean"] = {e: {f: float(np.mean([s[e] for s in S[f]])) for f in S} for e in ("gld", "grad_is")}
    res["descriptives"] = desc
    # Post-hoc readings declared before the amended data (round-2 review, R2-1..R2-4); the frozen verdicts above stay primary.
    def boot_comp(e, alpha):
        rng = np.random.default_rng(SEED + 1)
        by = {f: {} for f in S}
        for f in S:
            for s in S[f]: by[f].setdefault(s["seed"], []).append(s[e])
        def m(f, ks): return float(np.mean([v for k in ks for v in by[f][k]]))
        ks = {f: sorted(by[f]) for f in S}
        bs = [m("D", list(rng.choice(ks["D"], len(ks["D"])))) - m("L", list(rng.choice(ks["L"], len(ks["L"])))) for _ in range(BOOT)]
        return [m("D", ks["D"]) - m("L", ks["L"]), float(np.quantile(bs, alpha)), float(np.quantile(bs, 1 - alpha))]
    ph = {}
    for lv, al in (("97.5", 0.0125), ("95", 0.025)):
        t = res[lv]["tests"]; r = {}
        a, b, c = t["H1a naive-grad_is (D, rare)"], t["H1b gld-grad_is (D, rare)"], t["H1c naive-ce_is (D, rare)"]
        r["H1ab grad_is wins in D"] = "yes" if (a[1] > 0 and b[1] > 0) else ("no" if (a[2] < 0 or b[2] < 0) else "inconclusive")
        r["H1c ce_is"] = "ce_is better than naive" if c[1] > 0 else ("ce_is worse than naive" if c[2] < 0 else "inconclusive")
        h2 = t["H2 const-gld (D, rare)"]
        r["H2 sign"] = "GLD worse than constant" if h2[2] < 0 else ("GLD better than constant" if h2[1] > 0 else "no clear sign")
        r["H3 components D minus L"] = {e: boot_comp(e, al) for e in ("gld", "grad_is")}
        m = res[lv]["means"]["L|rare(p<1e-4)"]
        r["H3 guard: GLD beats naive and const in L"] = bool(m["gld"] < m["naive"] and m["gld"] < m["const"])
        r["H3 reading"] = ("the gap between GLD and grad_is differs between families (activation + gain); not evidence about Gaussianity"
                           + ("" if r["H3 guard: GLD beats naive and const in L"] else "; GLD fails in L too, so H3 says nothing about Gaussian extrapolation"))
        ph[lv] = r
    res["post_hoc_readings_declared_before_data"] = ph
    json.dump(res, open("results/analysis_a2.json", "w"), indent=1); print(json.dumps(res, indent=1))
