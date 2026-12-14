"""Calibration pilot v2 (seeds 600-629, never in the main run). Grid: p_plus 0.7 x m_train {32, 48, 64, 96, 128}.
Writes results/pilot_v2.jsonl. Selection rule: calibrate_v2_q2_rerun.py (committed before this ran)."""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness_q2_rerun as H
JOBS = [(t, s, 0.7, m) for m in (32, 48, 64, 96, 128) for t in H.TYPES for s in range(600, 630)]
def f(j): return H.one_model(*j)
if __name__ == "__main__":
    with Pool(4) as pool, open(os.path.join(HERE, "results", "pilot_v2.jsonl"), "w") as out:
        for r in pool.imap(f, JOBS, chunksize=4): out.write(json.dumps(r) + "\n")
