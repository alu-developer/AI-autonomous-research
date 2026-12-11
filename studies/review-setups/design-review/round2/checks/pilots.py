import sys, os, json, subprocess, tempfile
sys.path.insert(0, "/tmp/rs-dr3/packet/harness"); import build_packets as bp
jobs = [("B1-welch",None),("B1-welch","B1b"),("B2-ridge","B2b"),("B4-knn","B4b"),("B5-mcar","B5b"),("B3-bootstrap","B3a"),("B6-imbalance",None),("B4-knn",None),("B5-mcar",None),("B2-ridge",None),("B3-bootstrap",None)]
for b, only in jobs:
    d = tempfile.mkdtemp(dir="/tmp/rs-dr3/scratch")
    bp.write_version(b, "clean" if only is None else "flawed", d, only=only)
    r = subprocess.run([sys.executable, "-I", "study.py", "--pilot"], cwd=d, capture_output=True, text=True)
    res = json.load(open(os.path.join(d, "results_pilot.json")))
    print(b, only or "clean", json.dumps(res)[:600]); sys.stdout.flush()
