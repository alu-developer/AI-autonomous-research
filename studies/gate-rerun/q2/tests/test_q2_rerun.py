"""Tests for the Q2 rerun on the real code path (rules step 4)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); STUDY = os.path.dirname(HERE)
sys.path.insert(0, STUDY); sys.path.insert(0, os.path.join(STUDY, "..", "..", ".."))
import harness_q2_rerun as H
import analysis_q2_rerun as A
import run_q2_rerun as R
from airesearch import sanity


def _rec(t, au, excluded=False):
    return {"type": t, "excluded": excluded, "auroc": dict(zip(A.METHODS, au)), "top_k_exact": {m: True for m in A.METHODS}}


def _world(maj, xor, mix, n=30):
    rng = np.random.default_rng(0); out = []
    for t, base in (("AND", [1] * 5), ("MAJ", maj), ("XOR3", xor), ("MIX", mix)):
        for _ in range(n): out.append(_rec(t, np.clip(np.array(base) + rng.normal(0, 0.02, 5), 0, 1)))
    return out


def test_verdict_rules_three_way():
    v = A.verdicts(_world([1] * 5, [1, 0.5, 1, 1, 1], [1, 0.5, 1, 1, 1]), boot=2000)
    assert v == {"H1": "supported", "H2": "supported", "H3": "supported"}
    v = A.verdicts(_world([1, 0.6, 1, 1, 1], [1, 0.9, 1, 1, 1], [1, 0.9, 1, 1, 1]), boot=2000)
    assert v["H1"] == "not supported" and v["H2"] == "not supported" and v["H3"] == "not supported"
    # wide, near-threshold data -> inconclusive H1
    rng = np.random.default_rng(1)
    w = [r for r in _world([1] * 5, [1, 0.5, 1, 1, 1], [1] * 5) if r["type"] != "XOR3"]
    w += [_rec("XOR3", [1, x, 1, 1, 1]) for x in rng.uniform(0.4, 1.0, 8)]
    assert A.verdicts(w, boot=2000)["H1"] == "inconclusive"


def test_excluded_models_dropped_and_missing_type_raises():
    w = _world([1] * 5, [1] * 5, [1] * 5) + [_rec("MAJ", [0] * 5, excluded=True)]
    assert A.summarise(w, boot=200)["n_excluded"]["MAJ"] == 1
    import pytest
    with pytest.raises(ValueError):
        A.summarise([r for r in w if r["type"] != "MIX"], boot=200)


def test_interval_level():
    sanity.interval_level(A.TAILS[0], A.TAILS[1], 0.975)


def test_real_harness_pilot_seed_and_methods_differ():
    r = H.one_model("XOR3", 99990, 0.7, 32)
    assert set(r["auroc"]) == set(A.METHODS) or r["excluded"]
    # inputs are biased as specified
    rel, Xtr, ytr, Xev, yev = H.make_task("MAJ", 99991, 0.7, 32)
    assert Xtr.shape == (32, 10) and abs((Xev > 0).mean() - 0.7) < 0.03
    # gxi_signed differs from gxi_abs on the same model (no longer identical/zero by symmetry)
    rel, Xtr, ytr, Xev, yev = H.make_task("MAJ", 99992, 0.7, 32)
    net, acc = H.train(Xtr, ytr, 99992)
    S = H.attributions(net, Xev, yev, 99992)
    assert max(S["gxi_signed"]) / max(S["gxi_abs"]) > 1e-2


def test_plan():
    js = R.jobs()
    assert len(js) == 640 and min(s for _, s, _, _ in js) == 1000 and R.M_TRAIN == 32
