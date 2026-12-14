"""Calibration pilot (pilot seeds 500-519, never used in the main run). Grid: p_plus 0.7 x m_train in
{32, 64, 128, 256}, 20 seeds per type. Writes results/pilot.jsonl. Selection rule (fixed before running, spec.md):
see calibrate_q2_rerun.py."""
import json, os, sys, itertools
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness_q2_rerun as H
GRID = [(0.7, m) for m in (32, 64, 128, 256)]
JOBS = [(t, s, p, m) for p, m in GRID for t in H.TYPES for s in range(500, 520)]
def f(j): return H.one_model(*j)
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with Pool(4) as pool, open(os.path.join(HERE, "results", "pilot.jsonl"), "w") as out:
        for r in pool.imap(f, JOBS, chunksize=4): out.write(json.dumps(r) + "\n")
