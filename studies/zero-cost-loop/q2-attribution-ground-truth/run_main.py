"""Main run for Q2. Writes results/q2.jsonl. 40 seeds per function type."""
import json, os, harness as h
os.makedirs("results", exist_ok=True); N_SEEDS = 40
with open("results/q2.jsonl", "w") as f:
    for ft in h.TYPES:
        for seed in range(N_SEEDS):
            rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed)
            rec = {"type": ft, "seed": seed, "rel": rel, "train_acc": acc, "excluded": bool(acc < 1.0)}
            if not rec["excluded"]:
                A = h.attributions(net, y, seed); rec["auroc"] = {m: h.auroc(A[m], rel) for m in h.METHODS}
                rec["top_k_exact"] = {m: bool(set(sorted(range(h.N_BITS), key=lambda i: -A[m][i])[:len(rel)]) == set(rel)) for m in h.METHODS}
            f.write(json.dumps(rec) + "\n"); f.flush()
        print(ft, "done", flush=True)
