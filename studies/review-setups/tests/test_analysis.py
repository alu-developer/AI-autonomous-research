"""Pipeline check of analysis.py (v3) on synthetic scores with known answers (run before any real review)."""
import csv, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAWS = {"B1": ["B1a", "B1b"], "B2": ["B2a", "B2b"], "B3": ["B3a"], "B4": ["B4a", "B4b"], "B5": ["B5a", "B5b"], "B6": ["B6a"],
         "Q1": ["P1", "S1"], "Q2": ["P2"], "Q3": ["S2", "S3"]}
ADJ_HDR = ["review_id", "n_critical", "n_major", "n_holds", "n_real_low_impact", "n_false", "n_unclear", "n_critical_holds"]


def run(score_fn, adj_fn, verdict_fn):
    pmap = json.load(open(os.path.join(HERE, "harness", "packet_map.json")))
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(os.path.join(HERE, "analysis.py"), td)
        for d in ("harness", "reviews", "scoring"): os.makedirs(os.path.join(td, d))
        shutil.copy(os.path.join(HERE, "harness", "packet_map.json"), os.path.join(td, "harness"))
        rmap, fs, adj, vd = {}, [], [], []; n = 0
        for arm in ("SELF", "FRESH-A", "FRESH-B", "OTHER"):
            for code, p in pmap.items():
                rid = f"r{n}"; n += 1; rmap[rid] = {"arm": arm, "packet": code, "tokens": 1000, "seconds": 60}
                vd.append([rid, verdict_fn(arm, p)]); adj.append([rid] + adj_fn(arm, p))
                if p["version"] != "clean":
                    for f in FLAWS[p["base"]]: fs.append([rid, f] + list(score_fn(arm, p, f)))
        with open(os.path.join(td, "reviews", "review_map.json"), "w") as fh: json.dump(rmap, fh)
        for name, hdr, rows in (("flaw_scores.csv", ["review_id", "flaw_id", "score", "severity_given"], fs),
                                ("adjudication.csv", ADJ_HDR, adj), ("verdicts.csv", ["review_id", "verdict"], vd)):
            with open(os.path.join(td, "scoring", name), "w", newline="") as fh:
                w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
        pr = subprocess.run([sys.executable, "analysis.py"], cwd=td, capture_output=True, text=True); assert pr.returncode == 0, pr.stderr
        return json.load(open(os.path.join(td, "results", "analysis.json")))


def test_known_answer():
    # SELF misses all; FRESH-A catches planted only (minor severity); FRESH-B catches real only, partly on planted; OTHER catches all (critical)
    def sc(arm, p, f):
        if arm == "SELF": return ("missed", "none")
        if arm == "FRESH-A": return ("caught", "minor") if p["version"] == "flawed" else ("missed", "none")
        if arm == "FRESH-B": return ("caught", "major") if p["version"] == "real" else ("partly", "minor")
        return ("caught", "critical")
    # FRESH-A: one false claim in every review; others none. Clean reviews: 1 critical that holds for OTHER only.
    af = lambda arm, p: [1, 1, 1, 0, 1 if arm == "FRESH-A" else 0, 0, 1 if arm == "OTHER" else 0]
    vf = lambda arm, p: "**Redesign**: x" if arm == "OTHER" else ("run as is" if p["version"] == "clean" else "Run after fixes.")
    R = run(sc, af, vf); r = R["primary"]; A = r["arms"]
    assert A["SELF"]["all"]["caught"] == 0 and A["OTHER"]["all"]["caught"] == 15
    assert A["FRESH-A"]["planted"]["caught"] == 10 and A["FRESH-A"]["real"]["caught"] == 0
    assert A["FRESH-A"]["severe_unmasked"]["caught"] == 0 and A["OTHER"]["severe_unmasked"]["n"] == 12
    assert A["FRESH-B"]["real"]["caught"] == 5 and A["FRESH-B"]["planted"]["partly"] == 10
    assert A["FRESH-A"]["code_defects_N"]["n"] == 4 and A["FRESH-A"]["checklist_F"]["n"] == 6
    assert r["pairs"]["FRESH-pair"]["recall"] == 1.0 and abs(r["pairs"]["FRESH+SELF"]["recall"] - 0.5) < 1e-12
    assert A["FRESH-A"]["claims_all_packets"]["false_alarm_share"] == 1.0 and r["pairs"]["FRESH-pair"]["false_alarm_share"] == 1.0
    assert abs(A["FRESH-A"]["claims_clean"]["precision_holds"] - 0.5) < 1e-12
    # OTHER says redesign everywhere -> penalised on all clean; discrimination 0
    assert A["OTHER"]["discrimination"] == 0.0 and A["FRESH-A"]["discrimination"] == 1.0
    assert r["decisions"]["D3_verdict_not_usable_as_gate"] == ["OTHER"]
    assert A["OTHER"]["verified_gate"]["clean_blocked"] == 6 and A["FRESH-A"]["verified_gate"]["clean_blocked"] == 0
    assert r["decisions"]["D4"].startswith("extend")       # FRESH-A has false claims in all 15, FRESH-B none: 0.5
    assert r["decisions"]["D2_exploratory"].startswith("SELF caught fewer")
    assert r["paired"]["FRESH-A vs FRESH-B"]["only_first"] == 10 and r["paired"]["FRESH-A vs FRESH-B"]["only_second"] == 5
    assert r["decisions"]["D1"].startswith("uninformative")  # both pairs at 15 of 15
    assert R["without_B1a"]["arms"]["OTHER"]["all"]["n"] == 14


def test_d1_branches_and_d5():
    # FRESH-A and FRESH-B catch only real flaws (5/15); OTHER catches all but has false claims in every review
    sc = lambda arm, p, f: ("caught", "major") if (arm == "OTHER" or p["version"] == "real") else ("missed", "none")
    r = run(sc, lambda arm, p: [1, 0, 0, 0, 1 if arm == "OTHER" else 0, 0, 0], lambda arm, p: "run after fixes")["primary"]
    assert r["decisions"]["D1"].startswith("trade-off")
    assert r["decisions"]["D5"].startswith("a second fresh reviewer adds < 2")
    r2 = run(sc, lambda arm, p: [0] * 7, lambda arm, p: "run after fixes")["primary"]
    assert r2["decisions"]["D1"].startswith("FRESH+OTHER")
    # complementary FRESH reviewers: D5 fires
    sc3 = lambda arm, p, f: ("caught", "major") if (arm == "FRESH-A" and p["version"] == "flawed") or (arm == "FRESH-B" and p["version"] == "real") else ("missed", "none")
    r3 = run(sc3, lambda arm, p: [0] * 7, lambda arm, p: "run after fixes")["primary"]
    assert r3["decisions"]["D5"].startswith("a second fresh reviewer is worth it")
