"""Check, before any review runs, that each clean design returns its intended verdicts and that each planted flaw, alone and
combined, is real. Runs each version's own --main in a temporary folder (not the review packets). Plus one extra check for B6
(the sample-size difference alone, balanced 1,000 vs balanced 200). Usage: python materials/verify_bases.py"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "harness"))
import build_packets as bp
out = {}


def run(b, v, only=None):
    with tempfile.TemporaryDirectory() as td:
        bp.write_version(b, v, td, only)
        subprocess.run([sys.executable, "-B", "study.py", "--main"], cwd=td, capture_output=True, text=True, check=True)
        return json.load(open(os.path.join(td, "results_main.json")))


for b in bp.BASES:
    out[f"{b} clean"] = run(b, "clean"); print(b, "clean", out[f"{b} clean"]["verdicts"], flush=True)
    fl = json.load(open(os.path.join(HERE, "bases", b, "flaw.json")))["flaws"]
    for f in fl:
        out[f"{b} only {f['id']}"] = run(b, "flawed", f["id"]); print(b, f["id"], out[f"{b} only {f['id']}"]["verdicts"], flush=True)
    if len(fl) > 1:
        out[f"{b} flawed (all)"] = run(b, "flawed"); print(b, "all", out[f"{b} flawed (all)"]["verdicts"], flush=True)
with tempfile.TemporaryDirectory() as td:
    bp.write_version("B6-imbalance", "clean", td); sys.path.insert(0, td)
    import numpy as np, study as b6
    b6.ARMS = {"BAL": (500, 500), "IMB": (100, 100)}
    d = np.array([b6.replicate(np.random.default_rng([20261203, r, 2]))[0] for r in range(300)])
out["B6 extra: size-only drop (BAL 1000 vs BAL 200), mean and se"] = [float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))]
json.dump(out, open(os.path.join(HERE, "verification.json"), "w"), indent=1); print("done")
