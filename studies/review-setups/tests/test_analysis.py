"""Pipeline check of analysis.py on synthetic scores with a known answer (run before any real review)."""
import csv, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_known_answer():
    pmap = json.load(open(os.path.join(HERE, "harness", "packet_map.json")))
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(os.path.join(HERE, "analysis.py"), td)
        for d in ("harness", "reviews", "scoring"): os.makedirs(os.path.join(td, d))
        shutil.copy(os.path.join(HERE, "harness", "packet_map.json"), os.path.join(td, "harness"))
        rmap = {}; fs = []; clean = []; vf = []
        flaws = {"B1": ["F2"], "B2": ["F4"], "B3": ["F5"], "B4": ["F1"], "B5": ["F3"], "B6": ["F6"], "Q1": ["P1", "S1"], "Q2": ["P2"], "Q3": ["S2", "S3"]}
        n = 0
        for arm in ("SELF", "FRESH-A", "FRESH-B", "OTHER"):
            for code, p in pmap.items():
                rid = f"r{n}"; n += 1; rmap[rid] = {"arm": arm, "packet": code, "tokens": 1000, "seconds": 60}
                if p["version"] == "clean":
                    # FRESH-A: false alarm on every clean packet; others none; OTHER says redesign on all clean
                    clean.append([rid, "redesign" if arm == "OTHER" else "run after fixes", 1, 0, 0, 1 if arm == "FRESH-A" else 0, 0])
                else:
                    vf.append([rid, "redesign"])
                    for f in flaws[p["base"]]:
                        # SELF misses everything; FRESH-A catches planted only; FRESH-B catches real only; OTHER catches all
                        s = {"SELF": "missed", "FRESH-A": "caught" if p["version"] == "flawed" else "missed",
                             "FRESH-B": "caught" if p["version"] == "real" else "partly", "OTHER": "caught"}[arm]
                        fs.append([rid, f, s])
        with open(os.path.join(td, "reviews", "review_map.json"), "w") as fh: json.dump(rmap, fh)
        for name, hdr, rows in (("flaw_scores.csv", ["review_id", "flaw_id", "score"], fs),
                                ("clean.csv", ["review_id", "verdict", "n_critical", "n_major", "n_minor", "n_critical_not_hold", "n_critical_unclear"], clean),
                                ("verdicts_flawed.csv", ["review_id", "verdict"], vf)):
            with open(os.path.join(td, "scoring", name), "w", newline="") as fh:
                w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
        pr = subprocess.run([sys.executable, "analysis.py"], cwd=td, capture_output=True, text=True); assert pr.returncode == 0, pr.stderr
        r = json.load(open(os.path.join(td, "results", "analysis.json")))["primary"]
    A = r["arms"]
    assert A["SELF"]["all"]["caught"] == 0 and A["OTHER"]["all"]["caught"] == 11
    assert A["FRESH-A"]["planted"]["caught"] == 6 and A["FRESH-A"]["real"]["caught"] == 0
    assert A["FRESH-B"]["real"]["caught"] == 5 and A["FRESH-B"]["planted"]["partly"] == 6
    assert r["pairs"]["FRESH-pair"]["caught"] == 11
    assert r["pairs"]["FRESH+SELF"]["caught"] == 5.5
    assert A["FRESH-A"]["clean"]["false_alarm_b"] == 6 and A["OTHER"]["clean"]["redesign_a"] == 6
    assert r["pairs"]["FRESH-pair"]["false_alarm_b"] == 6
    assert r["decisions"]["D3_arms_triggered"] == ["OTHER"] and r["decisions"]["D4_arms_triggered"] == ["FRESH-A"]
    assert "ban" in r["decisions"]["D2"]
    assert A["OTHER"]["discrimination_redesign"] == 0.0
