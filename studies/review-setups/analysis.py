"""Frozen analysis (v2) for the review-setups study. Reads reviews/review_map.json and scoring/*.csv, writes results/analysis.json.
review_map.json: {review_id: {"arm": SELF|FRESH-A|FRESH-B|OTHER, "packet": code, "tokens": int|null, "seconds": float|null, "outside_files": bool}}
scoring/flaw_scores.csv (primary scorer) and scoring/flaw_scores_scorer2.csv: review_id,flaw_id,score   score in {caught, partly, missed}
scoring/verdicts.csv: review_id,verdict   (every review; verdict in {run as is, run after fixes, redesign})
scoring/clean.csv (primary adjudicator) [and clean_adjudicator2.csv]: review_id,n_critical,n_major,n_holds,n_real_low_impact,n_false,n_unclear
   counts over the critical AND major problems of clean-packet reviews: holds (real, could change a verdict or its reading),
   real_low_impact (true but cannot change any verdict at the planned margins), false (factually wrong when checked), unclear.
   A review has a false alarm if n_false > 0.
Usage: python analysis.py [--exclude-outside]"""
import csv, json, os, sys, numpy as np
from scipy import stats
ARMS = ["SELF", "FRESH-A", "FRESH-B", "OTHER"]
PLANTED = {"B1": ["B1a", "B1b"], "B2": ["B2a", "B2b"], "B3": ["B3a"], "B4": ["B4a", "B4b"], "B5": ["B5a", "B5b"], "B6": ["B6a"]}
REAL = {"Q1": ["P1", "S1"], "Q2": ["P2"], "Q3": ["S2", "S3"]}
BASES = ["B1", "B2", "B3", "B4", "B5", "B6"]
HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCES = [(b, "flawed", f) for b in BASES for f in PLANTED[b]] + [(q, "real", f) for q, fl in REAL.items() for f in fl]


def rd(p):
    with open(os.path.join(HERE, p)) as fh: return list(csv.DictReader(fh))


def cp95(k, n):
    if n == 0: return None
    return [float(stats.beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0, float(stats.beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]


def agreement(a, b, cats=("caught", "partly", "missed")):
    n = len(a); po = float(np.mean([x == y for x, y in zip(a, b)]))
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats); kap = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    pi = [(a.count(c) + b.count(c)) / (2 * n) for c in cats]; pe_g = sum(p * (1 - p) for p in pi) / (len(cats) - 1)
    ac1 = (po - pe_g) / (1 - pe_g)
    table = {f"{x}|{y}": sum(1 for u, v in zip(a, b) if u == x and v == y) for x in cats for y in cats}
    return {"share": po, "kappa": float(kap), "gwet_ac1": float(ac1), "n": n, "table": table}


def mcnemar_exact(only_a, only_b):
    n = only_a + only_b
    return 1.0 if n == 0 else float(min(1.0, 2 * stats.binom.cdf(min(only_a, only_b), n, 0.5)))


def norm(v):
    v = v.strip().strip('"').lower()
    for k in ("run as is", "run after fixes", "redesign"):
        if v.startswith(k): return k
    raise ValueError(f"unknown verdict {v!r}")


def phi(x, y):
    x, y = np.array(x, float), np.array(y, float)
    if len(x) < 2 or x.std() == 0 or y.std() == 0: return None
    return float(np.corrcoef(x, y)[0, 1])


def main(exclude_outside=False, score_file="scoring/flaw_scores.csv", clean_file="scoring/clean.csv"):
    rmap = json.load(open(os.path.join(HERE, "reviews", "review_map.json")))
    pmap = json.load(open(os.path.join(HERE, "harness", "packet_map.json")))
    if exclude_outside: rmap = {k: v for k, v in rmap.items() if not v.get("outside_files")}
    by = {(v["arm"], pmap[v["packet"]]["base"], pmap[v["packet"]]["version"]): rid for rid, v in rmap.items()}
    fs = {(r["review_id"], r["flaw_id"]): r["score"] for r in rd(score_file)}
    verdict = {r["review_id"]: norm(r["verdict"]) for r in rd("scoring/verdicts.csv")}
    clean = {r["review_id"]: r for r in rd(clean_file)}

    def catch(arm, inst):
        rid = by.get((arm, inst[0], inst[1])); return None if rid is None else fs.get((rid, inst[2]))

    def cl(arm, base):
        rid = by.get((arm, base, "clean"))
        if rid is None or rid not in clean or rid not in verdict: return None
        r = clean[rid]; g = lambda k: int(r[k])
        return {"fa": g("n_false") > 0, "n_false": g("n_false"), "n_holds": g("n_holds"), "n_flagged": g("n_critical") + g("n_major"),
                "not_run_as_is": verdict[rid] != "run as is", "redesign": verdict[rid] == "redesign", "ncrit": g("n_critical"), "nmaj": g("n_major")}

    out = {"arms": {}, "models": {}, "pairs": {}, "paired": {}, "cost": {}}
    for arm in ARMS:
        res = {}
        for name, sel in (("planted", lambda i: i[1] == "flawed"), ("real", lambda i: i[1] == "real"), ("all", lambda i: True)):
            sc = [s for s in (catch(arm, i) for i in INSTANCES if sel(i)) if s is not None]
            k = sum(s == "caught" for s in sc); p = sum(s == "partly" for s in sc); n = len(sc)
            res[name] = {"n": n, "caught": k, "partly": p, "strict": k / n if n else None, "lenient": (k + 0.5 * p) / n if n else None, "ci95": cp95(k, n)}
        c = [x for x in (cl(arm, b) for b in BASES) if x is not None]
        fv = [verdict[by[(arm, b, "flawed")]] for b in BASES if (arm, b, "flawed") in by and by[(arm, b, "flawed")] in verdict]
        nfl = sum(x["n_flagged"] for x in c)
        res["clean"] = {"n": len(c), "false_alarm": sum(x["fa"] for x in c), "false_alarm_share": (sum(x["fa"] for x in c) / len(c)) if c else None,
                        "false_claims_per_review": float(np.mean([x["n_false"] for x in c])) if c else None,
                        "precision_holds": (sum(x["n_holds"] for x in c) / nfl) if nfl else None, "not_run_as_is": sum(x["not_run_as_is"] for x in c),
                        "redesign": sum(x["redesign"] for x in c), "mean_critical": float(np.mean([x["ncrit"] for x in c])) if c else None,
                        "mean_major": float(np.mean([x["nmaj"] for x in c])) if c else None}
        res["flawed"] = {"n": len(fv), "not_run_as_is": sum(v != "run as is" for v in fv), "redesign": sum(v == "redesign" for v in fv)}
        res["discrimination"] = (res["flawed"]["not_run_as_is"] / len(fv) if fv else 0) - (res["clean"]["not_run_as_is"] / len(c) if c else 0)
        out["arms"][arm] = res
        rv = [v for v in rmap.values() if v["arm"] == arm]
        tok = [v["tokens"] for v in rv if v.get("tokens")]; sec = [v["seconds"] for v in rv if v.get("seconds")]
        out["cost"][arm] = {"mean_tokens": float(np.mean(tok)) if tok else None, "mean_minutes": float(np.mean(sec)) / 60 if sec else None, "n": len(rv)}
    A = out["arms"]
    out["models"]["opus_single (mean of FRESH-A, FRESH-B)"] = {"strict": (A["FRESH-A"]["all"]["strict"] + A["FRESH-B"]["all"]["strict"]) / 2,
                                                              "false_alarm_share": (A["FRESH-A"]["clean"]["false_alarm_share"] + A["FRESH-B"]["clean"]["false_alarm_share"]) / 2}
    out["models"]["sonnet_single (OTHER)"] = {"strict": A["OTHER"]["all"]["strict"], "false_alarm_share": A["OTHER"]["clean"]["false_alarm_share"]}
    shared = lambda a, b: [i for i in INSTANCES if catch(a, i) is not None and catch(b, i) is not None]
    out["miss_correlation"] = {f"{a} vs {b}": phi([catch(a, i) != "caught" for i in shared(a, b)], [catch(b, i) != "caught" for i in shared(a, b)])
                               for a, b in (("FRESH-A", "FRESH-B"), ("FRESH-A", "OTHER"), ("FRESH-B", "OTHER"), ("FRESH-A", "SELF"))}

    def pair(a, b):
        sh = [i for i in INSTANCES if catch(a, i) is not None and catch(b, i) is not None]
        k = sum((catch(a, i) == "caught") or (catch(b, i) == "caught") for i in sh)
        cb = [x for x in BASES if cl(a, x) is not None and cl(b, x) is not None]
        fa = sum(cl(a, x)["fa"] or cl(b, x)["fa"] for x in cb)
        return {"recall": k / len(sh) if sh else None, "n": len(sh), "false_alarm_share": fa / len(cb) if cb else None, "n_clean": len(cb)}

    out["pairs"]["FRESH-pair"] = pair("FRESH-A", "FRESH-B")
    for o in ("OTHER", "SELF"):
        pa, pb = pair("FRESH-A", o), pair("FRESH-B", o)
        out["pairs"][f"FRESH+{o}"] = {"recall": (pa["recall"] + pb["recall"]) / 2, "n": pa["n"], "false_alarm_share": (pa["false_alarm_share"] + pb["false_alarm_share"]) / 2, "n_clean": pa["n_clean"]}
    for a, b in (("FRESH-A", "SELF"), ("FRESH-B", "SELF"), ("FRESH-A", "OTHER"), ("FRESH-B", "OTHER"), ("FRESH-A", "FRESH-B")):
        oa = sum(1 for i in INSTANCES if catch(a, i) == "caught" and catch(b, i) not in (None, "caught"))
        ob = sum(1 for i in INSTANCES if catch(b, i) == "caught" and catch(a, i) not in (None, "caught"))
        out["paired"][f"{a} vs {b}"] = {"only_first": oa, "only_second": ob, "mcnemar_exact_p": mcnemar_exact(oa, ob)}

    P = out["pairs"]; n_inst = P["FRESH-pair"]["n"]
    d_rec = (P["FRESH+OTHER"]["recall"] - P["FRESH-pair"]["recall"]) * n_inst      # in flaw instances
    d_fa = (P["FRESH+OTHER"]["false_alarm_share"] - P["FRESH-pair"]["false_alarm_share"]) * P["FRESH-pair"]["n_clean"]  # in clean packets
    if d_rec >= 2 and d_fa < 2: d1 = "FRESH+OTHER (Opus + Sonnet) as the two reviewers"
    elif d_rec >= 2 and d_fa >= 2: d1 = "trade-off: FRESH+OTHER catches more but raises more false alarms; no recommendation"
    elif d_rec <= -2: d1 = "FRESH-pair (two fresh Opus reviewers)"
    else: d1 = "no detectable difference between FRESH-pair and FRESH+OTHER; keep the current step (fresh reviewer(s) of the author's model) and choose by cost"
    fresh_mean = (A["FRESH-A"]["all"]["caught"] + A["FRESH-B"]["all"]["caught"]) / 2
    ceiling = all(A[a]["all"]["n"] and A[a]["all"]["caught"] >= A[a]["all"]["n"] - 1 for a in ARMS)
    d5 = (P["FRESH-pair"]["recall"] - (A["FRESH-A"]["all"]["strict"] + A["FRESH-B"]["all"]["strict"]) / 2) * n_inst
    out["decisions"] = {
        "D1": d1, "D1_numbers_instances_and_clean_packets": [d_rec, d_fa],
        "D2_exploratory": ("SELF caught fewer (>= 2 instances below mean FRESH)" if fresh_mean - A["SELF"]["all"]["caught"] >= 2 else
                           ("SELF caught more (>= 2 instances above mean FRESH)" if A["SELF"]["all"]["caught"] - fresh_mean >= 2 else "SELF within 2 instances of FRESH")),
        "D2_numbers": [fresh_mean, A["SELF"]["all"]["caught"]],
        "D3_verdict_not_usable_as_gate": [a for a in ARMS if A[a]["clean"]["n"] and A[a]["clean"]["not_run_as_is"] / A[a]["clean"]["n"] >= 4 / 6],
        "D4_false_alarm_arms": [a for a in ARMS if A[a]["clean"]["n"] and A[a]["clean"]["false_alarm"] / A[a]["clean"]["n"] >= 0.5],
        "D5": "a second fresh reviewer adds >= 2 caught instances" if d5 >= 2 else "a second fresh reviewer adds < 2 caught instances",
        "D5_number": d5,
        "ceiling_all_arms_within_1_of_max": ceiling}
    if ceiling:
        for k in ("D1", "D2_exploratory", "D5"): out["decisions"][k] = "uninformative (ceiling: every arm caught all or all but one instance)"
    s2 = os.path.join(HERE, "scoring", "flaw_scores_scorer2.csv")
    if os.path.exists(s2) and score_file == "scoring/flaw_scores.csv":
        f2 = {(r["review_id"], r["flaw_id"]): r["score"] for r in rd("scoring/flaw_scores_scorer2.csv")}
        keys = sorted(k for k in fs if k in f2 and k[0] in rmap)
        out["scorer_agreement"] = agreement([fs[k] for k in keys], [f2[k] for k in keys])
    c2 = os.path.join(HERE, "scoring", "clean_adjudicator2.csv")
    if os.path.exists(c2) and clean_file == "scoring/clean.csv":
        a2 = {r["review_id"]: int(r["n_false"]) > 0 for r in rd("scoring/clean_adjudicator2.csv")}
        ks = [k for k in clean if k in a2 and k in rmap]
        out["adjudicator_agreement_false_alarm"] = {"share": float(np.mean([(int(clean[k]["n_false"]) > 0) == a2[k] for k in ks])) if ks else None, "n": len(ks)}
    return out


if __name__ == "__main__":
    ex = "--exclude-outside" in sys.argv
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    res = {"primary": main(ex)}
    if os.path.exists(os.path.join(HERE, "scoring", "flaw_scores_scorer2.csv")):
        res["sensitivity_scorer2"] = main(ex, "scoring/flaw_scores_scorer2.csv")
    if os.path.exists(os.path.join(HERE, "scoring", "clean_adjudicator2.csv")):
        res["sensitivity_adjudicator2"] = main(ex, clean_file="scoring/clean_adjudicator2.csv")
    name = "analysis_exclude_outside.json" if ex else "analysis.json"
    json.dump(res, open(os.path.join(HERE, "results", name), "w"), indent=1); print(json.dumps(res, indent=1))
