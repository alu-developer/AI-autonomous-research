"""Q2 amendment-2 re-run: the frozen harness (../harness.py) and the same seeds as ../run_main.py, unchanged, but the raw
per-bit attribution scores are saved too, so their size (the numerical residue on odd functions) can be logged (N3).
Writes results/q2.jsonl here."""
import json, os, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; os.chdir(HERE)   # writes only to ./results here, never ../results
sys.path.insert(0, str(HERE.parent))
import harness as h
os.makedirs("results", exist_ok=True); N_SEEDS = 40
with open("results/q2.jsonl", "w") as f:
    for ft in h.TYPES:
        for seed in range(N_SEEDS):
            rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed)
            rec = {"type": ft, "seed": seed, "rel": rel, "train_acc": acc, "excluded": bool(acc < 1.0)}
            if not rec["excluded"]:
                A = h.attributions(net, y, seed); rec["auroc"] = {m: h.auroc(A[m], rel) for m in h.METHODS}
                rec["top_k_exact"] = {m: bool(set(sorted(range(h.N_BITS), key=lambda i: -A[m][i])[:len(rel)]) == set(rel)) for m in h.METHODS}
                rec["scores"] = {m: [float(v) for v in A[m]] for m in h.METHODS}
                rec["oddness"] = float(abs(net.f(h.X_ALL) + net.f(-h.X_ALL)).max())
            f.write(json.dumps(rec) + "\n"); f.flush()
        print(ft, "done", flush=True)
