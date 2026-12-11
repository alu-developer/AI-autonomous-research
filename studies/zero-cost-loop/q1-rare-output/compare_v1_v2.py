"""Amendment 2, round-2 minors 1-2: (1) on targets not clipped in v1 (|delta| < 60), the unchanged estimators must reproduce the stored v1 values; (2) v1 vs v2 mean scores on those targets. Writes results_v2/compare_v1_v2.json."""
import json, sys, numpy as np
FLOOR = 1e-12; UNCHANGED = ["naive", "gld", "ce_is"]; RTOL = 1e-9

def load(path):
    return {r["key"]: r for r in map(json.loads, open(path))}

def err(r, e):
    v = np.maximum(np.array(r["est"][e]), FLOOR)
    return float(np.median(np.abs(np.log10(v) - np.log10(r["p"]))))

out = {}
for fam in ("D", "L"):
    v1, v2 = load(f"results/{fam}.jsonl"), load(f"results_v2/{fam}.jsonl")
    keys = [k for k in v1 if k in v2 and abs(v1[k]["delta"]) < 60 - 1e-9]
    bad = []
    for k in keys:
        a, b = v1[k], v2[k]
        if not np.isclose(a["delta"], b["delta"], rtol=RTOL, atol=0):
            bad.append((k, "delta")); continue
        for e in UNCHANGED:
            if not np.allclose(a["est"][e], b["est"][e], rtol=RTOL, atol=0):
                bad.append((k, e))
    clipped = [k for k in v1 if abs(v1[k]["delta"]) >= 60 - 1e-9]
    rare = [k for k in keys if v1[k]["p"] < 1e-4 and not v1[k]["excluded"] and not v2[k]["excluded"]]
    means = {e: {"v1": float(np.mean([err(v1[k], e) for k in rare])) if rare else None,
                 "v2": float(np.mean([err(v2[k], e) for k in rare])) if rare else None} for e in UNCHANGED + ["grad_is"]}
    out[fam] = {"n_v1": len(v1), "n_v2": len(v2), "n_unclipped_compared": len(keys), "n_clipped_in_v1": len(clipped),
                "reproduction_failures": bad[:20], "n_reproduction_failures": len(bad),
                "n_rare_unclipped": len(rare), "mean_score_rare_unclipped": means}
json.dump(out, open("results_v2/compare_v1_v2.json", "w"), indent=1)
print(json.dumps(out, indent=1))
