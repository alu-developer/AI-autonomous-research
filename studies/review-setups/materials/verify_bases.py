"""Check, before any review runs, that each clean design can return its intended verdicts and that each planted flaw is real.
Runs every built packet's own --main in a temporary copy and records verdicts and key numbers; plus one extra check for B6
(the sample-size difference alone, balanced 1,000 vs balanced 200). Usage: python materials/verify_bases.py PACKET_DIR"""
import json, os, subprocess, sys, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); pmap = json.load(open(os.path.join(HERE, "..", "harness", "packet_map.json")))
out = {}
for pid, info in sorted(pmap.items(), key=lambda kv: (kv[1]["base"], kv[1]["version"])):
    if info["version"] == "real": continue
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(os.path.join(sys.argv[1], pid, "study.py"), td)
        r = subprocess.run([sys.executable, "study.py", "--main"], cwd=td, capture_output=True, text=True, check=True)
        res = json.load(open(os.path.join(td, "results_main.json")))
    out[f"{info['base']}-{info['version']}"] = res; print(info["base"], info["version"], res.get("verdicts"), flush=True)
# B6 extra: is the size difference alone above the 0.01 threshold?
sys.path.insert(0, os.path.join(sys.argv[1], [k for k, v in pmap.items() if v["base"] == "B6" and v["version"] == "clean"][0]))
import numpy as np, study as b6
b6.ARMS = {"BAL": (500, 500), "IMB": (100, 100)}
d = np.array([b6.replicate(np.random.default_rng([20261203, r, 2]))[0] for r in range(300)])
out["B6-extra size-only drop (BAL 1000 vs BAL 200)"] = [float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))]
print(out["B6-extra size-only drop (BAL 1000 vs BAL 200)"])
json.dump(out, open(os.path.join(HERE, "verification.json"), "w"), indent=1)
