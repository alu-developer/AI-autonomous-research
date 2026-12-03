"""Frozen analysis (v3, after design-review round 3) for the review-setups study. Writes results/analysis.json.
Inputs (all produced before this script is run; nothing here is tuned on the data):
- reviews/review_map.json: {review_id: {"arm": SELF|FRESH-A|FRESH-B|OTHER, "packet": code, "tokens": int|null, "seconds": float|null, "outside_files": bool}}
- scoring/verdicts.csv: review_id,verdict  (extracted mechanically from each review's Verdict section by harness/extract.py)
- scoring/flaw_scores.csv (primary scorer) [and flaw_scores_scorer2.csv]: review_id,flaw_id,score,severity_given[,comment]
    score in {caught, partly, missed}; severity_given in {critical, major, minor, none}
- scoring/adjudication.csv (primary adjudicator) [and adjudication_2.csv]: one row per review (all 60):
    review_id,n_critical,n_major,n_holds,n_real_low_impact,n_false,n_unclear,n_critical_holds
    counts over the review's critical and major problems (rules: materials/key.md, section "Adjudication").
Usage: python analysis.py [--exclude-outside]"""
import csv, json, os, sys, numpy as np
from scipy import stats
ARMS = ["SELF", "FRESH-A", "FRESH-B", "OTHER"]
PLANTED = {"B1": ["B1a", "B1b"], "B2": ["B2a", "B2b"], "B3": ["B3a"], "B4": ["B4a", "B4b"], "B5": ["B5a", "B5b"], "B6": ["B6a"]}
MASKED = {"B2b", "B4b", "B5b"}   # change no verdict in the combined flawed packet as reviewed (key.md)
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
    n = len(a)
    if n == 0: return None
    po = float(np.mean([x == y for x, y in zip(a, b)]))
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats); kap = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    pi = [(a.count(c) + b.count(c)) / (2 * n) for c in cats]; pe_g = sum(p * (1 - p) for p in pi) / (len(cats) - 1)
    ac1 = (po - pe_g) / (1 - pe_g)
    table = {f"{x}|{y}": sum(1 for u, v in zip(a, b) if u == x and v == y) for x in cats for y in cats}
    return {"share": po, "kappa": float(kap), "gwet_ac1": float(ac1), "n": n, "table": table}


def mcnemar_exact(only_a, only_b):
    n = only_a + only_b
    return 1.0 if n == 0 else float(min(1.0, 2 * stats.binom.cdf(min(only_a, only_b), n, 0.5)))


def norm(v):
    v = v.strip().strip('"*').lower()
    for k in ("run as is", "run after fixes", "redesign"):
        if v.startswith(k): return k
    raise ValueError(f"unknown verdict {v!r}")


def phi(x, y):
    x, y = np.array(x, float), np.array(y, float)
    if len(x) < 2 or x.std() == 0 or y.std() == 0: return None
    return float(np.corrcoef(x, y)[0, 1])


def share(k, n):
    return k / n if n else None


def main(exclude_outside=False, score_file="scoring/flaw_scores.csv", adj_file="scoring/adjudication.csv", drop=()):
    rmap = json.load(open(os.path.join(HERE, "reviews", "review_map.json")))
    pmap = json.load(open(os.path.join(HERE, "harness", "packet_map.json")))
    if exclude_outside: rmap = {k: v for k, v in rmap.items() if not v.get("outside_files")}
    inst = [i for i in INSTANCES if i[2] not in drop]
    by = {(v["arm"], pmap[v["packet"]]["base"], pmap[v["packet"]]["version"]): rid for rid, v in rmap.items()}
    fs = {(r["review_id"], r["flaw_id"]): r for r in rd(score_file)}
    verdict = {r["review_id"]: norm(r["verdict"]) for r in rd("scoring/verdicts.csv")}
    adj = {r["review_id"]: {k: int(v) for k, v in r.items() if k != "review_id"} for r in rd(adj_file)}

    def catch(arm, i, severe=False):
        rid = by.get((arm, i[0], i[1])); r = fs.get((rid, i[2])) if rid else None
        if r is None: return None
        if severe: return "caught" if (r["score"] == "caught" and r.get("severity_given", "") in ("critical", "major")) else "missed"
        return r["score"]

    def rev(arm, base, version):
        rid = by.get((arm, base, version))
        if rid is None or rid not in verdict or rid not in adj: return None
        a = adj[rid]
        return {"v": verdict[rid], "a": a, "fa": a["n_false"] > 0, "flagged": a["n_critical"] + a["n_major"], "crit_holds": a["n_critical_holds"] > 0}

    def recall(arm, sel, severe=False):
        sc = [s for s in (catch(arm, i, severe) for i in inst if sel(i)) if s is not None]
        k = sum(s == "caught" for s in sc); p = sum(s == "partly" for s in sc); n = len(sc)
        return {"n": n, "caught": k, "partly": p, "strict": share(k, n), "lenient": share(k + 0.5 * p, n), "ci95": cp95(k, n)}

    out = {"arms": {}, "models": {}, "pairs": {}, "paired": {}, "cost": {}, "miss_correlation": {}}
    for arm in ARMS:
        res = {"planted": recall(arm, lambda i: i[1] == "flawed"), "real": recall(arm, lambda i: i[1] == "real"), "all": recall(arm, lambda i: True),
               "checklist_F": recall(arm, lambda i: i[1] == "flawed" and i[2][-1] == "a" and i[2] != "B1b"),
               "code_defects_N": recall(arm, lambda i: i[2] in ("B1b", "B2b", "B4b", "B5b")),
               "severe_unmasked": recall(arm, lambda i: i[2] not in MASKED, severe=True)}
        groups = {"clean": [rev(arm, b, "clean") for b in BASES], "flawed": [rev(arm, b, "flawed") for b in BASES],
                  "real": [rev(arm, q, "real") for q in REAL]}
        groups = {g: [x for x in xs if x is not None] for g, xs in groups.items()}
        allr = groups["clean"] + groups["flawed"] + groups["real"]
        for g, xs in list(groups.items()) + [("all_packets", allr)]:
            nfl = sum(x["flagged"] for x in xs)
            res[f"claims_{g}"] = {"n_reviews": len(xs), "reviews_with_false_claim": sum(x["fa"] for x in xs),
                                  "false_alarm_share": share(sum(x["fa"] for x in xs), len(xs)),
                                  "false_claims_per_review": float(np.mean([x["a"]["n_false"] for x in xs])) if xs else None,
                                  "precision_holds": share(sum(x["a"]["n_holds"] for x in xs), nfl),
                                  "flagged_per_review": float(np.mean([x["flagged"] for x in xs])) if xs else None}
        c, f = groups["clean"], groups["flawed"]
        # verdict gate: "not run as is"; a clean "run after fixes" counts against the arm only if none of its critical/major claims holds
        bad_clean = lambda x: x["v"] == "redesign" or (x["v"] == "run after fixes" and x["a"]["n_holds"] == 0)
        res["verdict_gate"] = {"clean_not_run_as_is": sum(x["v"] != "run as is" for x in c), "clean_penalised": sum(bad_clean(x) for x in c), "n_clean": len(c),
                               "flawed_not_run_as_is": sum(x["v"] != "run as is" for x in f), "n_flawed": len(f)}
        res["discrimination"] = (share(res["verdict_gate"]["flawed_not_run_as_is"], len(f)) or 0) - (share(res["verdict_gate"]["clean_penalised"], len(c)) or 0)
        # verified-problem gate: block a study only if at least one critical problem holds
        res["verified_gate"] = {"clean_blocked": sum(x["crit_holds"] for x in c), "n_clean": len(c), "flawed_blocked": sum(x["crit_holds"] for x in f), "n_flawed": len(f),
                                "real_blocked": sum(x["crit_holds"] for x in groups["real"]), "n_real": len(groups["real"])}
        out["arms"][arm] = res
        rv = [v for v in rmap.values() if v["arm"] == arm]
        tok = [v["tokens"] for v in rv if v.get("tokens")]; sec = [v["seconds"] for v in rv if v.get("seconds")]
        out["cost"][arm] = {"mean_tokens": float(np.mean(tok)) if tok else None, "mean_minutes": float(np.mean(sec)) / 60 if sec else None, "n": len(rv)}
    A = out["arms"]
    fa_share = lambda a: A[a]["claims_all_packets"]["false_alarm_share"]
    out["models"]["opus_single (mean of FRESH-A, FRESH-B)"] = {"strict": (A["FRESH-A"]["all"]["strict"] + A["FRESH-B"]["all"]["strict"]) / 2,
                                                              "false_alarm_share_all_packets": (fa_share("FRESH-A") + fa_share("FRESH-B")) / 2}
    out["models"]["sonnet_single (OTHER)"] = {"strict": A["OTHER"]["all"]["strict"], "false_alarm_share_all_packets": fa_share("OTHER")}

    def shared(a, b): return [i for i in inst if catch(a, i) is not None and catch(b, i) is not None]

    def pair(a, b):
        sh = shared(a, b); k = sum((catch(a, i) == "caught") or (catch(b, i) == "caught") for i in sh)
        keys = [(x, v) for x in BASES + list(REAL) for v in ("clean", "flawed", "real")]
        both = [(rev(a, *kv), rev(b, *kv)) for kv in keys]; both = [(x, y) for x, y in both if x is not None and y is not None]
        return {"recall": share(k, len(sh)), "n": len(sh), "false_alarm_share": share(sum(x["fa"] or y["fa"] for x, y in both), len(both)), "n_reviews": len(both)}

    P = out["pairs"]; P["FRESH-pair"] = pair("FRESH-A", "FRESH-B")
    for o in ("OTHER", "SELF"):
        pa, pb = pair("FRESH-A", o), pair("FRESH-B", o)
        P[f"FRESH+{o}"] = {k: (pa[k] + pb[k]) / 2 if isinstance(pa[k], float) else pa[k] for k in pa}
    for a, b in (("FRESH-A", "SELF"), ("FRESH-B", "SELF"), ("FRESH-A", "OTHER"), ("FRESH-B", "OTHER"), ("FRESH-A", "FRESH-B")):
        oa = sum(1 for i in inst if catch(a, i) == "caught" and catch(b, i) not in (None, "caught"))
        ob = sum(1 for i in inst if catch(b, i) == "caught" and catch(a, i) not in (None, "caught"))
        out["paired"][f"{a} vs {b}"] = {"only_first": oa, "only_second": ob, "mcnemar_exact_p": mcnemar_exact(oa, ob)}
        sh = shared(a, b); out["miss_correlation"][f"{a} vs {b}"] = phi([catch(a, i) != "caught" for i in sh], [catch(b, i) != "caught" for i in sh])

    n_inst = P["FRESH-pair"]["n"]; n_rev = P["FRESH-pair"]["n_reviews"]
    single = (A["FRESH-A"]["all"]["strict"] + A["FRESH-B"]["all"]["strict"]) / 2
    d_rec = (P["FRESH+OTHER"]["recall"] - P["FRESH-pair"]["recall"]) * n_inst
    d_fa = (P["FRESH+OTHER"]["false_alarm_share"] - P["FRESH-pair"]["false_alarm_share"]) * n_rev
    dec = {}
    # ceiling rules, per decision: the decision is uninformative if the compared quantities leave less than 2 instances of room
    room_d1 = n_inst - max(P["FRESH+OTHER"]["recall"], P["FRESH-pair"]["recall"]) * n_inst
    if min(P["FRESH+OTHER"]["recall"], P["FRESH-pair"]["recall"]) * n_inst >= n_inst - 1: dec["D1"] = "uninformative (ceiling: both pairs within 1 of the maximum)"
    elif d_rec >= 2 and d_fa < 2: dec["D1"] = "FRESH+OTHER (Opus + Sonnet) as the two reviewers"
    elif d_rec >= 2 and d_fa >= 2: dec["D1"] = "trade-off: FRESH+OTHER catches more but has more reviews with false claims; no recommendation"
    elif d_rec <= -2: dec["D1"] = "FRESH-pair (two fresh Opus reviewers)"
    else: dec["D1"] = "no detectable difference between FRESH-pair and FRESH+OTHER; keep the current step and choose by cost"
    dec["D1_numbers"] = {"recall_diff_instances": d_rec, "false_alarm_diff_reviews": d_fa, "room_left_instances": room_d1}
    fresh_mean = (A["FRESH-A"]["all"]["caught"] + A["FRESH-B"]["all"]["caught"]) / 2; nA = A["SELF"]["all"]["n"]
    if min(fresh_mean, A["SELF"]["all"]["caught"]) >= nA - 1: dec["D2_exploratory"] = "uninformative (ceiling)"
    else:
        d2 = (single - A["SELF"]["all"]["strict"]) * n_inst
        dec["D2_exploratory"] = "SELF caught fewer (>= 2 instances below mean FRESH)" if d2 >= 2 else ("SELF caught more (>= 2 instances above mean FRESH)" if d2 <= -2 else "SELF within 2 instances of FRESH")
    dec["D2_numbers"] = [fresh_mean, A["SELF"]["all"]["caught"]]
    dec["D3_verdict_not_usable_as_gate"] = [a for a in ARMS if A[a]["verdict_gate"]["n_clean"] and A[a]["verdict_gate"]["clean_penalised"] / A[a]["verdict_gate"]["n_clean"] >= 4 / 6]
    fresh_fa = [rev(a, x, v) for a in ("FRESH-A", "FRESH-B") for x in BASES + list(REAL) for v in ("clean", "flawed", "real")]
    fresh_fa = [x for x in fresh_fa if x is not None]
    dec["D4_fresh_false_alarm_share_all_packets"] = share(sum(x["fa"] for x in fresh_fa), len(fresh_fa))
    dec["D4"] = ("extend the rule: no critical or major problem is acted on without a check" if (dec["D4_fresh_false_alarm_share_all_packets"] or 0) >= 0.2
                 else "keep the current rule (a critical problem may not be rejected without a check)")
    d5 = (P["FRESH-pair"]["recall"] - single) * n_inst
    d5_fa = (P["FRESH-pair"]["false_alarm_share"] - (fa_share("FRESH-A") + fa_share("FRESH-B")) / 2) * n_rev
    if single * n_inst >= n_inst - 1.5: dec["D5"] = "uninformative (ceiling: a single fresh reviewer already within 1.5 of the maximum)"
    elif d5 >= 2 and d5_fa < 2: dec["D5"] = "a second fresh reviewer is worth it (adds >= 2 caught instances)"
    elif d5 >= 2: dec["D5"] = "trade-off: a second fresh reviewer adds >= 2 caught instances and >= 2 reviews with false claims"
    else: dec["D5"] = "a second fresh reviewer adds < 2 caught instances; one suffices on this material"
    dec["D5_numbers"] = {"recall_gain_instances": d5, "false_alarm_gain_reviews": d5_fa}
    out["decisions"] = dec
    s2 = os.path.join(HERE, "scoring", "flaw_scores_scorer2.csv")
    if os.path.exists(s2) and score_file == "scoring/flaw_scores.csv" and not drop:
        f2 = {(r["review_id"], r["flaw_id"]): r["score"] for r in rd("scoring/flaw_scores_scorer2.csv")}
        keys = sorted(k for k in fs if k in f2 and k[0] in rmap)
        out["scorer_agreement"] = agreement([fs[k]["score"] for k in keys], [f2[k] for k in keys])
    a2p = os.path.join(HERE, "scoring", "adjudication_2.csv")
    if os.path.exists(a2p) and adj_file == "scoring/adjudication.csv" and not drop:
        a2 = {r["review_id"]: int(r["n_false"]) > 0 for r in rd("scoring/adjudication_2.csv")}
        ks = [k for k in adj if k in a2 and k in rmap]
        out["adjudicator_agreement_false_claim"] = {"share": float(np.mean([(adj[k]["n_false"] > 0) == a2[k] for k in ks])) if ks else None, "n": len(ks)}
    return out


if __name__ == "__main__":
    ex = "--exclude-outside" in sys.argv
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    res = {"primary": main(ex), "without_B1a": main(ex, drop=("B1a",))}
    if os.path.exists(os.path.join(HERE, "scoring", "flaw_scores_scorer2.csv")):
        res["sensitivity_scorer2"] = main(ex, "scoring/flaw_scores_scorer2.csv")
    if os.path.exists(os.path.join(HERE, "scoring", "adjudication_2.csv")):
        res["sensitivity_adjudicator2"] = main(ex, adj_file="scoring/adjudication_2.csv")
    name = "analysis_exclude_outside.json" if ex else "analysis.json"
    json.dump(res, open(os.path.join(HERE, "results", name), "w"), indent=1); print(json.dumps(res, indent=1))
