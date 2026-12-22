"""Frozen analysis. Input: scored.json from runs.py collect.

Estimates: detection-rate difference framework - plain (paired by error), overall, without citations and per type;
95% percentile interval, 10,000 bootstrap resamples of whole papers. Flags on clean copies, chance matches and
judge agreement are descriptive.
"""
import json
import random
import sys
from collections import Counter

LEVEL, RESAMPLES, SEED, SIZE = 0.95, 10_000, 20261222, 0.10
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


def boot(rows, stat, seed=SEED, resamples=RESAMPLES):
    rng = random.Random(seed)
    draws = sorted(stat(rng.choices(rows, k=len(rows))) for _ in range(resamples))
    a = (1 - LEVEL) / 2
    return [draws[int(a * resamples)], draws[int((1 - a) * resamples) - 1]]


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


def estimate(cells, keep=lambda k: True, **kw):
    per = {}
    for k, c in cells.items():
        if keep(k):
            s = per.setdefault(k[0], [0, 0, 0])
            s[0] += c["plain"]; s[1] += c["framework"]; s[2] += 1
    tot = lambda rows, i: sum(r[i] for r in rows)
    diff = lambda rows: (tot(rows, 1) - tot(rows, 0)) / tot(rows, 2)
    rows = [per[p] for p in sorted(per)]
    n, iv = tot(rows, 2), boot(rows, diff, **kw)
    return {"n_errors": n, "n_papers": len(per), "plain": tot(rows, 0) / n, "framework": tot(rows, 1) / n,
            "found_plain": tot(rows, 0), "found_framework": tot(rows, 1),
            "difference": diff(rows), "interval": iv, "reading": reading(*iv)}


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


def analyse(scored, **kw):
    cells = pair(scored["errors"])
    out = {"primary_overall": estimate(cells, **kw),
           "overall_without_citations": estimate(cells, lambda k: k[2] != "citations", **kw)}
    for m in MODULES:
        out[m] = estimate(cells, lambda k, m=m: k[2] == m, **kw)
    # spec: a type is listed only when the paired interval is wholly below 0; low rates in both arms are shown apart
    out["failure_modes"] = [m for m in MODULES if out[m]["interval"][1] < 0]
    out["hard_for_both"] = [m for m in MODULES if max(out[m]["plain"], out[m]["framework"]) < .5]
    out["flags_on_clean_copies"] = flags_table(scored["flags"], scored["clean_papers"])
    ctl = pair(scored["control"])
    out["chance_match_rate"] = {a: sum(c[a] for c in ctl.values()) / len(ctl) for a in ARMS} if ctl else None
    out["judge_agreement"] = agreement(scored["errors"], scored["second"])
    return out


if __name__ == "__main__":
    print(json.dumps(analyse(json.load(open(sys.argv[1]))), indent=1))
