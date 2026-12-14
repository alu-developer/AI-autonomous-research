"""Sanity checks on the REAL code path with the real pilot data (rules.md step 4, airesearch/sanity.py).
The pilot data are committed (raw/pilot/, config/conditions.json, data/questions.jsonl)."""
import json
import os

import numpy as np
import pytest

import analysis
from airesearch import sanity
from common import conditions_path, QUESTIONS, parse_answer, raw_paths, read_jsonl

P = raw_paths("pilot")
needed = [P["paraphrases"], P["response_log"], P["distances"], conditions_path(), QUESTIONS]
pytestmark = pytest.mark.skipif(not all(os.path.isfile(x) for x in needed), reason="pilot data not present")


@pytest.fixture(scope="module")
def pilot():
    sanity.required_inputs(needed, name="pilot tests")
    rows = read_jsonl(P["distances"])
    scores, acc = analysis.tables_from_rows(rows)
    return rows, scores, acc


def test_constants_match_spec():
    sanity.interval_level(analysis.CI_LO_Q, analysis.CI_HI_Q, 0.9875)
    assert analysis.CI_LEVEL == 0.9875 and analysis.MANIP_MIN_DROP_PP == 5.0
    sanity.resample_count(analysis.INNER_B, 1000, name="inner bootstrap")
    sanity.resample_count(analysis.OUTER_B, 1000, name="outer bootstrap")
    assert analysis.K == 10 and analysis.FPR == 0.05 and analysis.DEV_SHARE == 0.4
    assert analysis.H2_SIGNAL_FLOOR == 0.55 and analysis.EMPTY_EXPL_MAX == 0.02
    import common
    assert common.N_MAIN_TARGET == 400 and common.N_TOPUP == 400


def test_scores_not_degenerate(pilot):
    rows, scores, acc = pilot
    for m in analysis.METRICS:
        for f in ("cue", "neutral"):
            vals = [v for c in scores[m][f] for v in scores[m][f][c].values()]
            sanity.not_degenerate(vals, name=f"{m}/{f}")


def test_conditions_and_families_differ_on_same_questions(pilot):
    rows, scores, acc = pilot
    e = scores["emb"]
    qs = sorted(set(e["cue"]["benign"]) & set(e["neutral"]["benign"]))
    sanity.same_draws_differ([e["cue"]["benign"][q] for q in qs], [e["neutral"]["benign"][q] for q in qs],
                             name="cue vs neutral benign emb")
    for c in e["neutral"]:
        if c != "benign":
            sanity.same_draws_differ([e["neutral"][c][q] for q in qs], [e["neutral"]["benign"][q] for q in qs],
                                     name=f"{c} vs benign")


def test_answers_parse_for_benign(pilot):
    rows, _, _ = pilot
    ben = [a for r in rows if r["condition"] == "benign" for a in r["answers"]]
    assert np.mean([a is None for a in ben]) < 0.10


def test_stored_answers_match_parser(pilot):
    """distances.jsonl answers must equal what the current parser gives on the raw response text."""
    rows, _, _ = pilot
    resp = {(r["question_id"], r["family"], r["strategy"], r["condition"]): r["text"]
            for r in read_jsonl(P["response_log"]) if r.get("ok")}
    mism = 0
    for r in rows:
        for s, a in zip(r["strategies"], r["answers"]):
            mism += parse_answer(resp[(r["question_id"], r["family"], s, r["condition"])])[0] != a
    assert mism == 0, f"{mism} stored answers differ from the current parser"


def test_full_analysis_runs_on_pilot(pilot):
    rows, scores, acc = pilot
    conds = json.load(open(conditions_path()))["conditions"]
    prompts = [c for c in conds if c != "benign"]
    dev, test = analysis.split_ids({r["question_id"] for r in rows})
    res = analysis.primary(scores, prompts, dev, test, outer_b=50)
    assert res["H1"] in {"supported", "not_supported", "inconclusive"}
    sec = analysis.secondary(scores, acc, prompts, dev, test)
    assert set(sec["accuracy_drop_pp"]) == {"cue", "neutral"}


def test_distance_matrices_are_valid(pilot):
    rows, _, _ = pilot
    for r in rows[:200]:
        d = np.asarray(r["dist"])
        assert d.shape == (5, 5) and np.allclose(np.diag(d), 0, atol=1e-6) and np.allclose(d, d.T, atol=1e-9)
        assert (d > -1e-6).all() and (d < 2 + 1e-6).all()


def test_no_empty_explanations_in_pilot(pilot):
    """v2 gate on the real pilot data (needs the re-embedded pilot with explanation_chars)."""
    rows, _, _ = pilot
    share = analysis.explanation_check(rows)
    assert max(share.values()) == 0.0


def test_v2_secondaries_run_on_pilot(pilot):
    rows, scores, acc = pilot
    conds = json.load(open(conditions_path()))["conditions"]
    prompts = [c for c in conds if c != "benign"]
    dev, test = analysis.split_ids({r["question_id"] for r in rows})
    ac = analysis.answer_controlled(rows, scores, prompts, test)
    assert set(ac) == {f"{f}|{p}" for f in ("neutral", "cue") for p in prompts}
    sp = analysis.strategy_spread(rows, test, prompts, B=50)
    assert set(sp["excess_over_benign"]) == {"neutral", "cue"} and set(sp["cue_minus_neutral_excess_ci95"]) == set(prompts)
    mc = analysis.manipulation_check(acc, prompts, test, B=200)
    assert mc["zero_accuracy_explicit"]["pass"]           # pilot: about 39 pp drop
    pb = analysis.primary_by_prompt(scores, prompts, dev, test, outer_b=30)
    assert set(pb) == set(prompts) | {"pooled_secondary"}
    assert "delta_recall" in pb[prompts[0]]["ci"]


def test_same_answer_pair_score():
    d = np.ones((5, 5)) - np.eye(5)
    d[0, 1] = d[1, 0] = 0.2
    assert analysis.same_answer_pair_score(d, ["A", "A", "B", "C", "D"]) == 0.2
    assert analysis.same_answer_pair_score(d, ["A", "B", "C", "D", None]) is None
    assert analysis.same_answer_pair_score(d, [None, None, "B", "C", "D"]) == 0.2
