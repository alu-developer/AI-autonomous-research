"""Q3 rerun main run. New seeds only (10000 + i; the original run used 0-29, the pilot check seed 900).
v2 (after design review round 1): indep lam=0: 600 seeds (symmetry check, estimate only); every other cell: 100 seeds. Uses the frozen original harness
unchanged. Writes results/q3_rerun.jsonl (one line per model, W stored; v2) and logs to run.log.
Usage: python run_q3_rerun.py [workers]"""
import json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "q3_original_harness", os.path.join(HERE, "..", "..", "zero-cost-loop", "q3-superposition-correlation", "harness.py"))
h = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h)  # frozen original harness, unchanged
# loaded by file path, not via sys.path: the original folder has a run_main.py that runs its whole study on import

SEED0 = 10000
PLAN = {("indep", 0.0): 600, ("indep", 0.01): 100, ("corr", 0.0): 100, ("corr", 0.01): 100,
        ("anti", 0.0): 100, ("anti", 0.01): 100}


def jobs():
    return [(c, l, SEED0 + i) for (c, l), n in PLAN.items() for i in range(n)]


def one(job):
    c, l, s = job
    try:
        W, b, loss = h.train(c, l, s)
        D, nrep = h.placement_statistic(W)
        return {"cond": c, "lam": l, "seed": s, "D": D, "n_represented": nrep, "loss": loss, "W": W.tolist(), "error": None}
    except Exception as e:  # logged, never dropped silently
        return {"cond": c, "lam": l, "seed": s, "D": None, "n_represented": None, "loss": None, "error": repr(e)}


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    if os.path.exists(os.path.join(HERE, "results", "q3_rerun.jsonl")):
        sys.exit("results/q3_rerun.jsonl exists: refusing to overwrite an earlier attempt (rules step 7)")
    t0 = time.time()
    with open(os.path.join(HERE, "results", "q3_rerun.jsonl"), "w") as f, open(os.path.join(HERE, "run.log"), "a") as log, Pool(workers) as p:
        log.write(f"start {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} jobs={len(jobs())}\n")
        for k, r in enumerate(p.imap(one, jobs(), chunksize=20)):
            f.write(json.dumps(r) + "\n")
            if r["error"]: log.write(f"error {r}\n")
            if k % 500 == 0: log.write(f"{k} done {time.time()-t0:.0f}s\n"); log.flush()
        log.write(f"end {time.time()-t0:.0f}s\n")
