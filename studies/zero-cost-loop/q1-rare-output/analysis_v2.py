"""Amendment 2 analysis for Q1 (revised): the frozen analysis.py on results_v2/ (wide bracket, grad_is_v2), 97.5% intervals as the spec says (--alpha95 for 95%), extra labels for H2 and H3. Writes results_v2/analysis[_95].json."""
import json, numpy as np
FLOOR = 1e-12; BOOT = 10000; SEED = 20261202; ALPHA = 0.0125; RARE = 1e-4; H2_MARGIN = 0.25
EST = ["naive", "gld", "ce_is", "grad_is"]

import sys
if "--alpha95" in sys.argv: ALPHA = 0.025   # report both widths (amendment 2, revised)

def load(fam):
    return [json.loads(l) for l in open(f"results_v2/{fam}.jsonl")]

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

if __name__ == "__main__":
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
    v["H3"] = "no verdict (descriptive interaction only: premise P1 false, so it does not test Gaussianity)"
    v["H2_label"] = "GLD worse than constant (upper bound of const - gld below 0)" if h2[2] < 0 else "-"
    v["H1_note"] = "H1c (naive - ce_is) is a result about this CE implementation; H1a and H1b are the informative parts"
    out["per_model_rare"] = {f: {str(s): {"rare": sum(1 for x in S[f] if x["seed"] == s and rare(x)), "distinct_rare": len({round(x["p"], 15) for x in S[f] if x["seed"] == s and rare(x)})} for s in sorted({r["seed"] for r in load(f)})} for f in S}  # all seeds, including ones whose targets were all excluded
    out["n_at_bracket"] = {f: sum(r.get("at_bracket", False) for r in load(f)) for f in S}
    out["frozen_rule_output"] = v  # renamed from "verdicts" (amendment-2 round-2 minor): rule outputs, read with the labels
    json.dump(out, open("results_v2/analysis_95.json" if "--alpha95" in sys.argv else "results_v2/analysis.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
