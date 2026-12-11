"""Main run for Q3: 3 conditions x 2 weight-decay settings x 30 seeds. Writes results/q3.jsonl."""
import json, os, harness as h
os.makedirs("results", exist_ok=True)
with open("results/q3.jsonl", "w") as f:
    for cond in h.CONDS:
        for lam in (0.0, 0.01):
            for seed in range(30):
                W, b, loss = h.train(cond, lam, seed); D, nrep = h.placement_statistic(W)
                f.write(json.dumps({"cond": cond, "lam": lam, "seed": seed, "D": D, "n_represented": nrep, "loss": loss, "W": W.tolist()}) + "\n"); f.flush()
        print(cond, "done", flush=True)
