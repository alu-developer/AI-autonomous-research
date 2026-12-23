"""Frozen analysis. Input: scored.json from runs.py collect.

Estimates: detection-rate difference framework - plain (paired by error), overall, without citations and per type;
95% t interval with papers as units. Flags on clean copies, chance matches and
judge agreement are descriptive.
"""
import json
import math
import sys
from collections import Counter

LEVEL, SIZE = 0.95, 0.10
MODULES = ("citations", "mathematics", "numerics", "general")
ARMS = ("plain", "framework")


def pair(verdicts):
    cells = {}
    for v in verdicts:
        k = (v["paper"], v["copy"], v["module"], v["severity"])
        if v["arm"] in cells.setdefault(k, {}):
            raise ValueError(f"duplicate {k} {v['arm']}")
        cells[k][v["arm"]] = bool(v["detected"])
    missing = [k for k, c in cells.items() if set(c) != set(ARMS)]
    if missing:
        raise ValueError(f"unpaired errors: {missing[:5]}")
    return cells


# two-sided 95% t quantiles by degrees of freedom (papers - 1)
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145}


def interval(rows, d):
    """95% t interval for the pooled difference, papers as units (equals the t interval over paper differences when
    every paper has the same number of errors)."""
    k, n = len(rows), sum(r[2] for r in rows)
    if k < 2:
        return [-1.0, 1.0]  # one paper says nothing about variation between papers
    ss = sum((r[1] - r[0] - d * r[2]) ** 2 for r in rows)
    h = T975[k - 1] * math.sqrt(k / (k - 1) * ss) / n
    return [d - h, d + h]


def reading(lo, hi):
    if lo == hi:
        return "zero-width interval: ceiling, floor or identical arms; not precision"
    if hi < 0:
        return "framework prompt finds fewer"
    if lo > 0:
        return "framework prompt finds more"
    if -SIZE < lo and hi < SIZE:
        return "compatible with no difference; a difference of 10 points or more is unlikely"
    return "compatible with no difference and with differences of 10 points or more; not settled"


def estimate(cells, keep=lambda k: True):
    per = {}
    for k, c in cells.items():
        if keep(k):
            s = per.setdefault(k[0], [0, 0, 0])
            s[0] += c["plain"]; s[1] += c["framework"]; s[2] += 1
    tot = lambda rows, i: sum(r[i] for r in rows)
    rows = [per[p] for p in sorted(per)]
    n = tot(rows, 2)
    d = (tot(rows, 1) - tot(rows, 0)) / n
    iv = interval(rows, d)
    return {"n_errors": n, "n_papers": len(per), "plain": tot(rows, 0) / n, "framework": tot(rows, 1) / n,
            "found_plain": tot(rows, 0), "found_framework": tot(rows, 1),
            "difference": d, "interval": iv, "reading": reading(*iv)}


def flags_table(flags, clean_papers):
    out = {"clean_papers": len(clean_papers)}
    if {f["paper"] for f in flags} - set(clean_papers):
        raise ValueError("flags from an unscored paper")
    for a in ARMS:
        mine = [f for f in flags if f["arm"] == a]
        out[a] = {"flags": len(mine), "fp_per_paper": sum(f["verdict"] == "FP" for f in mine) / len(clean_papers)}
        for part, sel in (("major", lambda f: f["severity"] == "major"), ("minor", lambda f: f["severity"] == "minor"),
                          ("citation", lambda f: f["tag"] == "citation"), ("all", lambda f: True)):
            out[a][part] = dict(Counter(f["verdict"] for f in mine if sel(f)))
    return out


def agreement(first, second):
    key = lambda v: (v["paper"], v["copy"], v["module"], v["severity"], v["arm"])
    a = {key(v): v["detected"] for v in first}
    same = [a[key(v)] == v["detected"] for v in second]
    return {"n": len(same), "agree": sum(same) / len(same)} if same else {"n": 0}


def analyse(scored):
    cells = pair(scored["errors"])
    out = {"primary_overall": estimate(cells),
           "overall_without_citations": estimate(cells, lambda k: k[2] != "citations")}
    for m in MODULES:
        out[m] = estimate(cells, lambda k, m=m: k[2] == m)
    # spec: a type is listed only when the paired interval is wholly below 0; low rates in both arms are shown apart
    out["failure_modes"] = [m for m in MODULES if out[m]["interval"][1] < 0]
    out["hard_for_both"] = [m for m in MODULES if max(out[m]["plain"], out[m]["framework"]) < .5]
    out["flags_on_clean_copies"] = flags_table(scored["flags"], scored["clean_papers"])
    ctl = pair(scored["control"])
    out["chance_match_rate"] = {a: sum(c[a] for c in ctl.values()) / len(ctl) for a in ARMS} if ctl else None
    out["issues_per_review"] = scored.get("issues_per_review")
    out["judge_agreement"] = agreement(scored["errors"], scored["second"])
    return out


if __name__ == "__main__":
    print(json.dumps(analyse(json.load(open(sys.argv[1]))), indent=1))
