"""Amendment 1: retrain the 160 models with the frozen code and seeds, store raw attribution scores, check AUROCs match the stored run.
Writes results/q2_scores.jsonl."""
import json, harness as h
stored = {(r["type"], r["seed"]): r for r in map(json.loads, open("results/q2.jsonl"))}
with open("results/q2_scores.jsonl", "w") as f:
    for ft in h.TYPES:
        for seed in range(40):
            rel, y = h.make_task(ft, seed); net, acc = h.train(y, seed); s = stored[(ft, seed)]
            assert s["rel"] == rel and abs(s["train_acc"] - acc) < 1e-12
            if s["excluded"]: continue
            A = h.attributions(net, y, seed)
            for m in h.METHODS:
                assert abs(h.auroc(A[m], rel) - s["auroc"][m]) < 1e-12, (ft, seed, m)
            f.write(json.dumps({"type": ft, "seed": seed, "rel": rel, "scores": {m: A[m].tolist() for m in h.METHODS}}) + "\n")
        print(ft, "done", flush=True)
