"""Amendment 2: rerun only the gradient importance sampler with a fixed start point on the stored targets.
Usage: python rerun_grad_is.py FAMILY   (D or L); writes results/grad_is_v2_FAMILY.jsonl (resumable)."""
import json, os, sys, numpy as np, harness as h
R = 10; B = 1 << 14; N_START = 64; STEPS = 100; LR = 0.1


def est_grad_is_v2(model, delta, B, rng, n_start=N_START, steps=STEPS, lr=LR):
    X0 = rng.standard_normal((n_start, h.DIM))
    obj = h.log_sigmoid(model.d(X0) - delta) - 0.5 * (X0 ** 2).sum(1)
    x = X0[int(np.argmax(obj))].copy(); x_start = x.copy()
    mom = np.zeros(h.DIM); vel = np.zeros(h.DIM)
    for t in range(1, steps + 1):
        d, g = model.d_and_grad(x)
        grad = h.sigmoid(-(d - delta)) * g - x
        mom = 0.9 * mom + 0.1 * grad; vel = 0.999 * vel + 0.001 * grad ** 2
        x = x + lr * (mom / (1 - 0.9 ** t)) / (np.sqrt(vel / (1 - 0.999 ** t)) + 1e-8)
    n = B - n_start - steps
    X = x + rng.standard_normal((n, h.DIM))
    logw = -0.5 * (X ** 2).sum(1) + 0.5 * ((X - x) ** 2).sum(1)
    return float((h.sigmoid(model.d(X) - delta) * np.exp(logw)).mean()), x_start, x


if __name__ == "__main__":
    fam = sys.argv[1]; src = [json.loads(l) for l in open(f"results/{fam}.jsonl")]
    path = f"results/grad_is_v2_{fam}.jsonl"; done = set()
    if os.path.exists(path): done = {json.loads(l)["key"] for l in open(path)}
    models = {}
    for rec in src:
        if rec["key"] in done: continue
        seed = rec["seed"]; j = int(rec["key"].split("-")[-1])
        m = models.setdefault(seed, h.MLPModel(fam, seed))
        vals, xnorm = [], []
        for r in range(R):
            m.calls = 0
            v, xs, xe = est_grad_is_v2(m, rec["delta"], B, np.random.default_rng([h.MASTER_SEED, seed, j, 3, r, 2]))
            assert m.calls == B, m.calls
            vals.append(v); xnorm.append(float(np.linalg.norm(xe)))
        with open(path, "a") as f: f.write(json.dumps({"key": rec["key"], "grad_is_v2": vals, "x_end_norm": xnorm}) + "\n")
    print(fam, "done")
