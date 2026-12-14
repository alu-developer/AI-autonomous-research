"""Tests for the Q3 rerun on the real code path (rules step 4)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(HERE)
sys.path.insert(0, STUDY)
sys.path.insert(0, os.path.join(STUDY, "..", "..", ".."))
import analysis_q3_rerun as A
import run_q3_rerun as R
from airesearch import sanity


def _recs(means, n=40, sd=0.05, seed=0):
    rng = np.random.default_rng(seed); out = []
    for (c, l), m in means.items():
        out += [{"cond": c, "lam": l, "D": float(x)} for x in rng.normal(m, sd, n)]
    return out


BASE = {("indep", 0.0): 0.0, ("indep", 0.01): 0.0, ("corr", 0.0): 0.9, ("corr", 0.01): 1.2, ("anti", 0.0): -0.7, ("anti", 0.01): -0.9}


def test_three_way_h3a():
    assert A.verdicts(_recs(BASE), boot=2000)["H3a"] == "null"
    assert A.verdicts(_recs({**BASE, ("indep", 0.0): 0.4}), boot=2000)["H3a"] == "artifact"
    assert A.verdicts(_recs({**BASE, ("indep", 0.0): -0.4}), boot=2000)["H3a"] == "artifact"
    wide = _recs(BASE, sd=0.05) 
    wide = [r for r in wide if not (r["cond"] == "indep" and r["lam"] == 0.0)] + \
        [{"cond": "indep", "lam": 0.0, "D": float(x)} for x in np.random.default_rng(1).normal(0.1, 0.6, 30)]
    assert A.verdicts(wide, boot=2000)["H3a"] == "inconclusive"


def test_other_verdicts_and_mislabel():
    v = A.verdicts(_recs(BASE), boot=2000)
    assert v["H1"] == "supported" and v["H2"] == "supported" and v["H3b"] == "negative"
    # planted defect: swap the lambda labels in corr -> H2 must flip to opposite direction
    sw = [dict(r, lam=0.01 if r["lam"] == 0.0 else 0.0) if r["cond"] == "corr" else r for r in _recs(BASE)]
    assert A.verdicts(sw, boot=2000)["H2"] == "opposite direction"


def test_interval_level_matches_spec():
    sanity.interval_level(A.LEVEL_TAILS[0], A.LEVEL_TAILS[1], 0.975)


def test_plan_seeds_new_and_sized():
    js = R.jobs()
    assert sum(1 for c, l, s in js if (c, l) == ("indep", 0.0)) == 6000
    assert min(s for _, _, s in js) >= 10000  # disjoint from original 0-29 and pilot 900
    assert len(set(js)) == len(js)


def test_real_harness_small_pilot():
    # real code path: two models on new seeds outside the main plan
    r = [R.one(("corr", 0.0, 99990)), R.one(("indep", 0.0, 99991))]
    assert all(x["error"] is None for x in r)
    assert r[0]["D"] is not None and r[0]["D"] > 0.3  # corr pairs merge
