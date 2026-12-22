"""Frozen analysis. Input: verdicts.json, a list of
{paper, copy, module, severity, arm: "plain"|"framework", detected: bool} with both arms for every error,
and flags.json, a list of {paper, arm, verdict: "CONFIRMED_ISSUE"|"FP"|"AMBIGUOUS"} for major flags on clean copies.

Estimates: detection-rate difference framework - plain (paired by error), overall and per module;
95% percentile interval, 10,000 bootstrap resamples of whole papers. Secondary: false major flags per clean paper.
"""
import json
import random
import sys

LEVEL, RESAMPLES, SEED = 0.95, 10_000, 20261222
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


def boot(per_paper, stat, seed=SEED, resamples=RESAMPLES):
    rng = random.Random(seed)
    papers = sorted(per_paper)
    draws = sorted(stat([per_paper[p] for p in rng.choices(papers, k=len(papers))]) for _ in range(resamples))
    a = (1 - LEVEL) / 2
    return [draws[int(a * resamples)], draws[int((1 - a) * resamples) - 1]]


def estimate(cells, keep=lambda k: True, **kw):
    per = {}
    for k, c in cells.items():
        if keep(k):
            s = per.setdefault(k[0], [0, 0, 0])
            s[0] += c["plain"]; s[1] += c["framework"]; s[2] += 1
    tot = lambda rows, i: sum(r[i] for r in rows)
    diff = lambda rows: (tot(rows, 1) - tot(rows, 0)) / tot(rows, 2)
    rows = list(per.values())
    n = tot(rows, 2)
    return {"n_errors": n, "n_papers": len(per), "plain": tot(rows, 0) / n, "framework": tot(rows, 1) / n,
            "found_plain": tot(rows, 0), "found_framework": tot(rows, 1),
            "difference": diff(rows), "interval": boot(per, diff, **kw)}


def false_flags(flags, papers, **kw):
    out = {}
    per = {p: {a: 0 for a in ARMS} for p in papers}
    count = {a: {"CONFIRMED_ISSUE": 0, "FP": 0, "AMBIGUOUS": 0} for a in ARMS}
    for f in flags:
        count[f["arm"]][f["verdict"]] += 1
        per[f["paper"]][f["arm"]] += f["verdict"] == "FP"
    d = lambda rows: sum(r["framework"] - r["plain"] for r in rows) / len(rows)
    out["counts"] = count
    out["per_paper"] = {a: sum(r[a] for r in per.values()) / len(per) for a in ARMS}
    out["difference"] = d(list(per.values()))
    out["interval"] = boot(per, d, **kw)
    return out


def analyse(verdicts, flags, **kw):
    cells = pair(verdicts)
    out = {"overall": estimate(cells, **kw)}
    for m in MODULES:
        out[m] = estimate(cells, lambda k, m=m: k[2] == m, **kw)
    out["false_flags"] = false_flags(flags, sorted({k[0] for k in cells}), **kw)
    # large failure mode (spec): the framework misses clearly more of one kind, or most of it
    out["failure_modes"] = [m for m in MODULES if out[m]["interval"][1] < 0 or out[m]["framework"] < 0.5]
    return out


if __name__ == "__main__":
    v, f = (json.load(open(p)) for p in sys.argv[1:3])
    print(json.dumps(analyse(v, f), indent=1))
