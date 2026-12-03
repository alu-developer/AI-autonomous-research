"""Descriptive (declared before the amended data, round-2 review R2-1): how Gaussian is d on the 24 main models per family?
Skewness, excess kurtosis and the 99.99% quantile in z units (Gaussian: 3.72), 2^18 samples per model. No verdict."""
import json, os, pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; os.chdir(HERE); sys.path.insert(0, str(HERE))
import harness_a2 as h
out = {}
for fam in "DL":
    rows = []
    for seed in range(24):
        m = h.MLPModel(fam, seed); d = m.d(np.random.default_rng([h.MASTER_SEED, seed, 55]).standard_normal((1 << 18, h.DIM)))
        z = (d - d.mean()) / d.std()
        rows.append([float((z ** 3).mean()), float((z ** 4).mean() - 3), float(np.quantile(z, 0.9999))])
    a = np.array(rows); out[fam] = {k: [float(np.median(a[:, i])), float(a[:, i].min()), float(a[:, i].max())] for i, k in enumerate(["skew", "excess_kurtosis", "q9999_z"])}
json.dump(out, open("results/diag_d.json", "w"), indent=1); print(json.dumps(out, indent=1))
