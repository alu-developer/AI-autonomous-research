import json, numpy as np, harness as h
o = json.load(open("out_L_1006.json")); m = h.MLPModel("L", 1006)
hist, pc = h.ground_truth_hist(m, n_log2=26, chunks=8, seed=1006 + 500000)
for t in o["targets"]:
    p2, se2 = h.p_from_hist(hist, pc, t["delta"])
    print("p=%.3e  indep=%.3e  ratio=%.3f  z=%.2f" % (t["p"], p2, p2 / t["p"], (p2 - t["p"]) / np.hypot(se2, t["p"] * t["relse"])))
