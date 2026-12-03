"""Pipeline check of analysis.py (v2) on synthetic scores with a known answer (run before any real review)."""
import csv, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAWS = {"B1": ["B1a", "B1b"], "B2": ["B2a", "B2b"], "B3": ["B3a"], "B4": ["B4a", "B4b"], "B5": ["B5a", "B5b"], "B6": ["B6a"],
         "Q1": ["P1", "S1"], "Q2": ["P2"], "Q3": ["S2", "S3"]}


def run(score_fn, clean_fn, verdict_fn):
    pmap = json.load(open(os.path.join(HERE, "harness", "packet_map.json")))
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(os.path.join(HERE, "analysis.py"), td)
        for d in ("harness", "reviews", "scoring"): os.makedirs(os.path.join(td, d))
        shutil.copy(os.path.join(HERE, "harness", "packet_map.json"), os.path.join(td, "harness"))
        rmap, fs, clean, vd = {}, [], [], []; n = 0
        for arm in ("SELF", "FRESH-A", "FRESH-B", "OTHER"):
            for code, p in pmap.items():
                rid = f"r{n}"; n += 1; rmap[rid] = {"arm": arm, "packet": code, "tokens": 1000, "seconds": 60}
                vd.append([rid, verdict_fn(arm, p)])
                if p["version"] == "clean": clean.append([rid] + clean_fn(arm))
                else:
                    for f in FLAWS[p["base"]]: fs.append([rid, f, score_fn(arm, p, f)])
        with open(os.path.join(td, "reviews", "review_map.json"), "w") as fh: json.dump(rmap, fh)
        for name, hdr, rows in (("flaw_scores.csv", ["review_id", "flaw_id", "score"], fs),
                                ("clean.csv", ["review_id", "n_critical", "n_major", "n_holds", "n_real_low_impact", "n_false", "n_unclear"], clean),
                                ("verdicts.csv", ["review_id", "verdict"], vd)):
            with open(os.path.join(td, "scoring", name), "w", newline="") as fh:
                w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
        pr = subprocess.run([sys.executable, "analysis.py"], cwd=td, capture_output=True, text=True); assert pr.returncode == 0, pr.stderr
        return json.load(open(os.path.join(td, "results", "analysis.json")))["primary"]


def test_known_answer():
    # SELF misses all; FRESH-A catches planted only; FRESH-B catches real only (partly on planted); OTHER catches all
    sc = lambda arm, p, f: {"SELF": "missed", "FRESH-A": "caught" if p["version"] == "flawed" else "missed",
                            "FRESH-B": "caught" if p["version"] == "real" else "partly", "OTHER": "caught"}[arm]
    cf = lambda arm: [1, 1, 1, 0, 1 if arm == "FRESH-A" else 0, 0]
    vf = lambda arm, p: "redesign" if arm == "OTHER" else ("run as is" if p["version"] == "clean" else "run after fixes")
    r = run(sc, cf, vf); A = r["arms"]
    assert A["SELF"]["all"]["caught"] == 0 and A["OTHER"]["all"]["caught"] == 15
    assert A["FRESH-A"]["planted"]["caught"] == 10 and A["FRESH-A"]["real"]["caught"] == 0
    assert A["FRESH-B"]["real"]["caught"] == 5 and A["FRESH-B"]["planted"]["partly"] == 10
    assert r["pairs"]["FRESH-pair"]["recall"] == 1.0 and abs(r["pairs"]["FRESH+SELF"]["recall"] - 0.5) < 1e-12
    assert A["FRESH-A"]["clean"]["false_alarm"] == 6 and r["pairs"]["FRESH-pair"]["false_alarm_share"] == 1.0
    assert A["OTHER"]["discrimination"] == 0.0 and A["FRESH-A"]["discrimination"] == 1.0
    assert r["decisions"]["D3_verdict_not_usable_as_gate"] == ["OTHER"] and r["decisions"]["D4_false_alarm_arms"] == ["FRESH-A"]
    assert r["decisions"]["D2_exploratory"].startswith("SELF caught fewer")
    assert r["paired"]["FRESH-A vs FRESH-B"]["only_first"] == 10 and r["paired"]["FRESH-A vs FRESH-B"]["only_second"] == 5
    # FRESH+OTHER = mean(A+O, B+O) = 1.0, FRESH-pair = 1.0: no difference
    assert r["decisions"]["D1"].startswith("no detectable difference")
    assert r["decisions"]["D5"].startswith("a second fresh reviewer adds >= 2") and r["decisions"]["ceiling_all_arms_within_1_of_max"] is False
    assert abs(A["FRESH-A"]["clean"]["precision_holds"] - 0.5) < 1e-12


def test_ceiling_rule():
    r = run(lambda arm, p, f: "caught", lambda arm: [0, 1, 1, 0, 0, 0], lambda arm, p: "run as is" if p["version"] == "clean" else "redesign")
    assert r["decisions"]["ceiling_all_arms_within_1_of_max"] is True and r["decisions"]["D1"].startswith("uninformative")
    assert r["arms"]["SELF"]["discrimination"] == 1.0 and r["decisions"]["D3_verdict_not_usable_as_gate"] == []


def test_d1_tradeoff_branch():
    # FRESH-A and FRESH-B catch only real flaws; OTHER catches everything but has false alarms on all clean packets
    sc = lambda arm, p, f: "caught" if (arm == "OTHER" or p["version"] == "real") else "missed"
    cf = lambda arm: [1, 0, 0, 0, 1 if arm == "OTHER" else 0, 0]
    r = run(sc, cf, lambda arm, p: "run after fixes")
    assert r["decisions"]["D1"].startswith("trade-off")
    sc2 = lambda arm, p, f: "caught" if (arm == "OTHER" or p["version"] == "real") else "missed"
    r2 = run(sc2, lambda arm: [0, 0, 0, 0, 0, 0], lambda arm, p: "Run after fixes.")
    assert r2["decisions"]["D1"].startswith("FRESH+OTHER")
