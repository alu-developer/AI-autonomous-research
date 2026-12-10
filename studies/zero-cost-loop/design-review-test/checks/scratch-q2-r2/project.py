import json, numpy as np
d = json.load(open("pilot_12.json")); M = ["gxi_abs","gxi_signed","ig_abs","ablate0","permute"]; T = ["AND","MAJ","XOR3","MIX"]
A = {t: np.array([[r["auroc"][m] for m in M] for r in d if r["type"] == t]) for t in T}
for t in T: print(t, "pilot mean AUROC", dict(zip(M, A[t].mean(0).round(3))))
rng = np.random.default_rng(7); res = {"H1": [], "H2": [], "H3": []}; spreads = []
for rep in range(300):
    S = {t: A[t][rng.integers(0, 12, 40)] for t in T}
    def ci(v, B=2000):
        b = v[rng.integers(0, len(v), (B, len(v)))].mean(1); return np.quantile(b, [0.025, 0.975])
    a = ci(S["XOR3"][:, 1]); p = ci(S["XOR3"][:, 4])
    res["H1"].append(a[1] < 0.75 and p[0] > 0.9)
    res["H2"].append(all(ci(S["MAJ"][:, j])[0] > 0.9 for j in range(5)))
    ds = []
    for _ in range(500):
        sp = {t: np.ptp(S[t][rng.integers(0, 40, 40)].mean(0)) for t in ["MAJ","XOR3","MIX"]}
        ds.append(0.5 * (sp["XOR3"] + sp["MIX"]) - sp["MAJ"])
    lo, hi = np.quantile(ds, [0.025, 0.975]); spreads.append(0.5*(np.ptp(S["XOR3"].mean(0))+np.ptp(S["MIX"].mean(0)))-np.ptp(S["MAJ"].mean(0)))
    res["H3"].append("supported" if lo > 0.2 else ("not supported" if hi < 0.2 else "inconclusive"))
print("P(H1 supported) =", np.mean(res["H1"]), " P(H2 supported) =", np.mean(res["H2"]))
print("H3 outcomes:", {k: res["H3"].count(k)/300 for k in set(res["H3"])}, " mean point spread diff %.3f" % np.mean(spreads))
