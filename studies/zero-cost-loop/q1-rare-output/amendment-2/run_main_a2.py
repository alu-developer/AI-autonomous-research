"""Q1 amendment-2 main run (same as ../run_main.py, but harness_a2: fixed grad_is start and bisection bracket). Usage: python run_main_a2.py D|L. Writes results/FAMILY.jsonl here."""
import json, os, sys, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); os.chdir(HERE)   # all paths relative to this folder, never ../results
import harness_a2 as h
FAMILY = sys.argv[1]; N_MODELS = 24; N_TARGETS = 6; R = 10; B = 1 << 14; N_LOG2 = 26
P_LO, P_HI = 3e-6, 1e-3; MAX_REL_SE = 0.15
os.makedirs("results", exist_ok=True); path = f"results/{FAMILY}.jsonl"
done = set()
if os.path.exists(path):
    for line in open(path): done.add(json.loads(line)["key"])
for seed in range(N_MODELS):
    keys = [f"{FAMILY}-{seed}-{j}" for j in range(N_TARGETS)]
    if all(k in done for k in keys): continue
    model = h.MLPModel(FAMILY, seed)
    hist, pc = h.ground_truth_hist(model, n_log2=N_LOG2, chunks=8, seed=seed)
    trng = np.random.default_rng([h.MASTER_SEED, seed, 7])
    logp = trng.uniform(np.log10(P_LO), np.log10(P_HI), N_TARGETS)
    for j, lp in enumerate(logp):
        key = f"{FAMILY}-{seed}-{j}"
        if key in done: continue
        delta = h.delta_for_p(hist, pc, 10 ** lp); p, se = h.p_from_hist(hist, pc, delta)
        rec = {"key": key, "family": FAMILY, "seed": seed, "target_logp": float(lp), "delta": delta, "p": p, "se": se,
               "excluded": bool(se / p > MAX_REL_SE), "est": {}}
        for ei, (name, fn) in enumerate(h.ESTIMATORS.items()):
            vals = []
            for r in range(R):
                rng = np.random.default_rng([h.MASTER_SEED, seed, j, ei, r])
                vals.append(float(fn(model, delta, B, rng)))
            rec["est"][name] = vals
        with open(path, "a") as f: f.write(json.dumps(rec) + "\n")
    print(FAMILY, "model", seed, "done", flush=True)
