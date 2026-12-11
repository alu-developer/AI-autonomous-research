"""Amendment 2 (revised after its design review): full recomputation of Q1 with the bisection bracket widened to [-400, 400]
(fixes N2) and grad_is replaced by grad_is_v2 (fixes N1). Everything else as the frozen run_main.py: same models, seeds, target
draws, budget, repeats, estimators. Usage: python run_main_v2.py FAMILY; writes results_v2/FAMILY.jsonl (resumable)."""
import json, os, sys, numpy as np, harness as h
from rerun_grad_is import est_grad_is_v2
FAMILY = sys.argv[1]; N_MODELS = 24; N_TARGETS = 6; R = 10; B = 1 << 14; N_LOG2 = 26
P_LO, P_HI = 3e-6, 1e-3; MAX_REL_SE = 0.15; LO, HI = -400.0, 400.0
EST = {"naive": h.est_naive, "gld": h.est_gld, "ce_is": h.est_ce_is, "grad_is": lambda m, d, B, rng: est_grad_is_v2(m, d, B, rng)[0]}


def delta_for_p_wide(hist, per_chunk, p_target, lo=LO, hi=HI):
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if h.p_from_hist(hist, per_chunk, mid)[0] > p_target: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)


if __name__ == "__main__":
    os.makedirs("results_v2", exist_ok=True); path = f"results_v2/{FAMILY}.jsonl"; done = set()
    if os.path.exists(path): done = {json.loads(l)["key"] for l in open(path)}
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
            delta = delta_for_p_wide(hist, pc, 10 ** lp); p, se = h.p_from_hist(hist, pc, delta)
            rec = {"key": key, "family": FAMILY, "seed": seed, "target_logp": float(lp), "delta": delta, "p": p, "se": se,
                   "at_bracket": bool(abs(abs(delta) - HI) < 1e-6), "excluded": bool(se / p > MAX_REL_SE), "est": {}}
            for ei, (name, fn) in enumerate(EST.items()):
                rec["est"][name] = [float(fn(model, delta, B, np.random.default_rng([h.MASTER_SEED, seed, j, ei, r] + ([2] if name == "grad_is" else []))))
                                    for r in range(R)]
            with open(path, "a") as f: f.write(json.dumps(rec) + "\n")
        print(FAMILY, "model", seed, "done", flush=True)
