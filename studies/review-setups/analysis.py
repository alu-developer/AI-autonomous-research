"""Frozen analysis for the review-setups study. Reads reviews/review_map.json and scoring/*.csv, writes results/analysis.json.
review_map.json: {review_id: {"arm": SELF|FRESH-A|FRESH-B|OTHER, "packet": code, "tokens": int|null, "seconds": float|null, "outside_files": bool}}
scoring/flaw_scores.csv (and flaw_scores_scorer2.csv): review_id,flaw_id,score   score in {caught, partly, missed}
scoring/clean.csv: review_id,verdict,n_critical,n_major,n_minor,n_critical_not_hold,n_critical_unclear
scoring/verdicts_flawed.csv: review_id,verdict   (verdicts of reviews of flawed and real packets)
Usage: python analysis.py [--exclude-outside]"""
import csv, json, os, sys, numpy as np
from scipy import stats
ARMS = ["SELF", "FRESH-A", "FRESH-B", "OTHER"]
PLANTED = {"B1": "F2", "B2": "F4", "B3": "F5", "B4": "F1", "B5": "F3", "B6": "F6"}
REAL = {"Q1": ["P1", "S1"], "Q2": ["P2"], "Q3": ["S2", "S3"]}
HERE = os.path.dirname(os.path.abspath(__file__))


def rd(p):
    return list(csv.DictReader(open(os.path.join(HERE, p))))


def cp95(k, n):
    lo = stats.beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return [float(lo), float(hi)]


def kappa(a, b, cats=("caught", "partly", "missed")):
    n = len(a); po = np.mean([x == y for x, y in zip(a, b)])
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return float(po), float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def main(exclude_outside=False, score_file="scoring/flaw_scores.csv"):
    rmap = json.load(open(os.path.join(HERE, "reviews", "review_map.json")))
    pmap = json.load(open(os.path.join(HERE, "harness", "packet_map.json")))
    if exclude_outside:
        rmap = {k: v for k, v in rmap.items() if not v.get("outside_files")}
    by = {}  # (arm, base, version) -> review_id
    for rid, v in rmap.items():
        p = pmap[v["packet"]]; by[(v["arm"], p["base"], p["version"])] = rid
    fs = {(r["review_id"], r["flaw_id"]): r["score"] for r in rd(score_file)}
    clean = {r["review_id"]: r for r in rd("scoring/clean.csv")}
    vflaw = {r["review_id"]: r["verdict"] for r in rd("scoring/verdicts_flawed.csv")}
    instances = [("B%d" % i, "flawed", PLANTED["B%d" % i]) for i in range(1, 7)] + [(q, "real", f) for q, fl in REAL.items() for f in fl]

    def catch(arm, inst):
        rid = by.get((arm, inst[0], inst[1]))
        return None if rid is None else fs[(rid, inst[2])]

    def fa(arm, base):  # clean-packet false alarm (b), redesign (a), n critical
        rid = by.get((arm, base, "clean"))
        if rid is None: return None
        r = clean[rid]
        return {"fa": int(r["n_critical_not_hold"]) > 0, "redesign": r["verdict"] == "redesign", "ncrit": int(r["n_critical"]), "not_run_as_is": r["verdict"] != "run as is"}

    out = {"arms": {}, "pairs": {}, "paired_counts": {}, "cost": {}}
    for arm in ARMS:
        res = {}
        for name, sel in (("planted", lambda i: i[1] == "flawed"), ("real", lambda i: i[1] == "real"), ("all", lambda i: True)):
            sc = [catch(arm, i) for i in instances if sel(i)]; sc = [s for s in sc if s is not None]
            k = sum(s == "caught" for s in sc); n = len(sc)
            res[name] = {"n": n, "caught": k, "partly": sum(s == "partly" for s in sc), "strict": k / n if n else None,
                         "lenient": (k + 0.5 * sum(s == "partly" for s in sc)) / n if n else None, "ci95": cp95(k, n) if n else None}
        cl = [fa(arm, "B%d" % i) for i in range(1, 7)]; cl = [c for c in cl if c is not None]
        res["clean"] = {"n": len(cl), "false_alarm_b": sum(c["fa"] for c in cl), "redesign_a": sum(c["redesign"] for c in cl),
                        "not_run_as_is": sum(c["not_run_as_is"] for c in cl), "mean_critical": float(np.mean([c["ncrit"] for c in cl])) if cl else None}
        fl = [vflaw[by[(arm, "B%d" % i, "flawed")]] for i in range(1, 7) if (arm, "B%d" % i, "flawed") in by]
        res["redesign_flawed"] = sum(v == "redesign" for v in fl); res["n_flawed"] = len(fl)
        res["discrimination_redesign"] = (res["redesign_flawed"] / max(len(fl), 1)) - (res["clean"]["redesign_a"] / max(len(cl), 1))
        out["arms"][arm] = res
        rv = [v for v in rmap.values() if v["arm"] == arm]
        tok = [v["tokens"] for v in rv if v.get("tokens")]; sec = [v["seconds"] for v in rv if v.get("seconds")]
        out["cost"][arm] = {"mean_tokens": float(np.mean(tok)) if tok else None, "mean_minutes": float(np.mean(sec)) / 60 if sec else None, "n": len(rv)}

    def pair(a, b):
        caught = 0; n = 0
        for i in instances:
            x, y = catch(a, i), catch(b, i)
            if x is None or y is None: continue
            n += 1; caught += (x == "caught") or (y == "caught")
        fa_n = 0; m = 0
        for i in range(1, 7):
            x, y = fa(a, "B%d" % i), fa(b, "B%d" % i)
            if x is None or y is None: continue
            m += 1; fa_n += x["fa"] or y["fa"]
        return {"caught": caught, "n": n, "false_alarm_b": fa_n, "n_clean": m}

    out["pairs"]["FRESH-pair"] = pair("FRESH-A", "FRESH-B")
    for other in ("OTHER", "SELF"):
        pa, pb = pair("FRESH-A", other), pair("FRESH-B", other)
        out["pairs"][f"FRESH+{other}"] = {"caught": (pa["caught"] + pb["caught"]) / 2, "n": pa["n"], "false_alarm_b": (pa["false_alarm_b"] + pb["false_alarm_b"]) / 2, "n_clean": pa["n_clean"]}
    for a, b in (("FRESH-A", "SELF"), ("FRESH-B", "SELF"), ("FRESH-A", "OTHER"), ("FRESH-B", "OTHER"), ("FRESH-A", "FRESH-B")):
        only_a = sum(1 for i in instances if catch(a, i) == "caught" and catch(b, i) not in (None, "caught"))
        only_b = sum(1 for i in instances if catch(b, i) == "caught" and catch(a, i) not in (None, "caught"))
        out["paired_counts"][f"{a} vs {b}"] = {"only_first": only_a, "only_second": only_b}

    A = out["arms"]; P = out["pairs"]; fresh_mean = (A["FRESH-A"]["all"]["caught"] + A["FRESH-B"]["all"]["caught"]) / 2
    d1 = P["FRESH+OTHER"]["caught"] - P["FRESH-pair"]["caught"]; d1fa = P["FRESH+OTHER"]["false_alarm_b"] - P["FRESH-pair"]["false_alarm_b"]
    out["decisions"] = {
        "D1": "other model as second reviewer" if (d1 >= 2 and d1fa < 2) else ("two fresh same-model reviewers" if d1 <= -2 else "no detectable difference; two fresh reviewers of the cheaper model"),
        "D1_numbers": [d1, d1fa],
        "D2": "supports ban on self-review as only review" if fresh_mean - A["SELF"]["all"]["caught"] >= 2 else "self-review not detectably worse here",
        "D2_numbers": [fresh_mean, A["SELF"]["all"]["caught"]],
        "D3_arms_triggered": [a for a in ARMS if A[a]["clean"]["redesign_a"] >= 3],
        "D4_arms_triggered": [a for a in ARMS if A[a]["clean"]["false_alarm_b"] >= 3]}
    s2 = os.path.join(HERE, "scoring", "flaw_scores_scorer2.csv")
    if os.path.exists(s2) and score_file == "scoring/flaw_scores.csv":
        f2 = {(r["review_id"], r["flaw_id"]): r["score"] for r in rd("scoring/flaw_scores_scorer2.csv")}
        keys = sorted(k for k in fs if k in f2 and k[0] in rmap)
        out["scorer_agreement"] = dict(zip(("share", "kappa"), kappa([fs[k] for k in keys], [f2[k] for k in keys]))) | {"n": len(keys)}
    return out


if __name__ == "__main__":
    ex = "--exclude-outside" in sys.argv
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    res = {"primary": main(ex)}
    if os.path.exists(os.path.join(HERE, "scoring", "flaw_scores_scorer2.csv")):
        res["sensitivity_scorer2"] = main(ex, "scoring/flaw_scores_scorer2.csv")
    name = "analysis_exclude_outside.json" if ex else "analysis.json"
    json.dump(res, open(os.path.join(HERE, "results", name), "w"), indent=1); print(json.dumps(res, indent=1))
