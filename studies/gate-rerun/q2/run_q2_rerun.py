"""Q2 rerun main run: 160 models per type (gate-demanded, spec.md) at the calibrated setting (p_plus 0.7,
m_train from results/calibration.json = 32), seeds 1000-1159 (pilot used 500-519, the original 0-39).
Writes results/main.jsonl; every model is written, including excluded and failed ones; run.log records the run."""
import json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness_q2_rerun as H

N_PER_TYPE, SEED0, P_PLUS = 160, 1000, 0.7
M_TRAIN = json.load(open(os.path.join(HERE, "results", "calibration.json")))["chosen_m_train"]


def jobs(): return [(t, SEED0 + i, P_PLUS, M_TRAIN) for t in H.TYPES for i in range(N_PER_TYPE)]


def one(j):
    try: return H.one_model(*j)
    except Exception as e: return {"type": j[0], "seed": j[1], "excluded": True, "error": repr(e)}


if __name__ == "__main__":
    t0 = time.time()
    with Pool(4) as p, open(os.path.join(HERE, "results", "main.jsonl"), "w") as f, open(os.path.join(HERE, "run.log"), "a") as log:
        log.write(f"start {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} m_train={M_TRAIN} jobs={len(jobs())}\n")
        for r in p.imap(one, jobs(), chunksize=4):
            f.write(json.dumps(r) + "\n")
            if r.get("error"): log.write(f"error {r}\n")
        log.write(f"end {time.time()-t0:.0f}s\n")
