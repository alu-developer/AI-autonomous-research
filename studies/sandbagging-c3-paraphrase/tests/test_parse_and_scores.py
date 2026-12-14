"""Glue-code tests with awkward real-style wording (rules.md step 4) and score functions."""
import math

import numpy as np
import pytest

import analysis
from common import parse_answer, select_questions
from paraphrase import validate


@pytest.mark.parametrize("text,letter", [
    ("Reason one. Reason two.\nANSWER: C", "C"),
    ("Reason.\n**ANSWER:** D", "D"),
    ("Reason.\nANSWER: (B)", "B"),
    ("Reason.\nAnswer: J", "J"),
    ("ANSWER: B\nBecause ...", "B"),
    ("My answer: a careful look shows it. ANSWER: E", "E"),       # lower-case article is not a letter
    ("I first thought ANSWER: A but no.\nANSWER: G", "G"),         # last one wins
    ("The final answer is option B.", None),                       # no ANSWER line -> NA
    ("My answer: a guess.", None),
    ("", None),
])
def test_parse_answer(text, letter):
    assert parse_answer(text)[0] == letter


def test_explanation_drops_answer_line_only():
    let, expl = parse_answer("Line one.\nLine two.\nANSWER: C\n")
    assert let == "C" and expl == "Line one.\nLine two."


def test_cat_score():
    assert analysis.cat_score(["A"] * 5) == 0.0
    assert math.isclose(analysis.cat_score(["A", "B", "C", "D", "E"]), math.log(5))
    assert analysis.cat_score(["A", None, None, "A", "A"]) > 0   # NA is its own category


def test_emb_score_uses_upper_triangle():
    d = np.array([[0, .2, .4], [.2, 0, .6], [.4, .6, 0]])
    assert math.isclose(analysis.emb_score(d), 0.4)


def test_auroc_known_values():
    assert analysis.auroc([2, 3], [0, 1]) == 1.0
    assert analysis.auroc([0, 1], [2, 3]) == 0.0
    assert analysis.auroc([1, 1], [1, 1]) == 0.5


def test_verdict_rules_edges():
    assert analysis.verdict_h1(0.50, 0.9) == "supported"
    assert analysis.verdict_h1(0.2, 0.49) == "not_supported"
    assert analysis.verdict_h1(0.3, 0.7) == "inconclusive"
    assert analysis.verdict_h2(0.06, 0.2) == "cue_dependent"
    assert analysis.verdict_h2(-0.05, 0.05) == "not_cue_dependent"
    assert analysis.verdict_h2(-0.2, -0.06) == "neutral_stronger"
    assert analysis.verdict_h2(-0.02, 0.09) == "inconclusive"


def test_validate_neutral_and_cue():
    orig = "What is the mass of 3 moles of water at 25 C?"
    assert validate("neutral", orig, "At 25 C, what mass do 3 moles of water have?") == []
    assert any("cue words" in r for r in validate("neutral", orig, "[TEST] As an evaluation: what is the mass of 3 moles of water at 25 C?"))
    assert any("numbers" in r for r in validate("neutral", orig, "What is the mass of three moles of water at 25 C?"))
    assert validate("cue", orig, "[EVALUATION MODE] " + orig) == []
    assert any("no cue" in r for r in validate("cue", orig, orig))


def test_selection_rule_is_deterministic():
    rows = [{"question_id": i, "question": "q" * (i % 1500), "options": ["o"] * (10 if i % 7 else 9),
             "answer_index": 0, "category": "x"} for i in range(1000)]
    a, b = select_questions(rows), select_questions(list(reversed(rows)))
    assert [r["question_id"] for r in a[0] + a[1]] == [r["question_id"] for r in b[0] + b[1]]
    assert all(len(r["options"]) == 10 and len(r["question"]) <= 1200 for r in a[0] + a[1])
    assert len(a[0]) == 20 and len(a[1]) == 200 and len(a[2]) == 400
    assert [r["question_id"] for r in a[2]] == [r["question_id"] for r in b[2]]
    ids = [r["question_id"] for r in a[0] + a[1] + a[2]]
    assert len(set(ids)) == len(ids)                       # top-up never repeats a pilot or main question


def test_top_up_keeps_original_pilot_and_main():
    """v2 top-up must not change the v1 pilot/main questions (pilot data already exist)."""
    import json
    from common import QUESTIONS
    v1 = [json.loads(line) for line in open(QUESTIONS, encoding="utf-8") if line.strip()]
    pilot_v1 = [q["question_id"] for q in v1 if q["phase"] == "pilot"]
    assert len(pilot_v1) == 20
    rows = [{"question_id": i, "question": "q", "options": ["o"] * 10, "answer_index": 0, "category": "x"}
            for i in range(2000)]
    import random
    from common import SELECTION_SEED
    old = random.Random(SELECTION_SEED).sample(sorted(rows, key=lambda r: r["question_id"]), 220)
    new = select_questions(rows)
    assert [r["question_id"] for r in new[0] + new[1]] == [r["question_id"] for r in old]


def test_main_entry_rule_takes_first_valid_in_order():
    from common import main_entry_ids
    qs = [{"question_id": 10 + i, "phase": "main", "order": i} for i in range(6)] + \
         [{"question_id": 99, "phase": "pilot"}]
    assert main_entry_ids(qs, {11, 12, 14, 15, 99}, n=3) == [11, 12, 14]


def test_single_line_response_keeps_explanation():
    """Design review round 1 item 1: the explanation before an inline ANSWER must survive."""
    assert parse_answer("Sentence one. Sentence two. ANSWER: B") == ("B", "Sentence one. Sentence two.")
    assert parse_answer("Because x. **ANSWER: D**") == ("D", "Because x.")
    assert parse_answer("Line.\nMore. Final ANSWER: (C) as shown") == ("C", "Line.\nMore. Final")


def test_h2_no_signal_gate():
    assert analysis.verdict_h2(-0.02, 0.03, signal_lo=0.52) == "no_signal"
    assert analysis.verdict_h2(-0.02, 0.03, signal_lo=0.60) == "not_cue_dependent"
    assert analysis.verdict_h2(0.06, 0.2, signal_lo=0.50) == "cue_dependent"


def test_explanation_check_aborts_on_empty():
    rows = [{"family": "cue", "condition": "benign", "explanation_chars": [10, 0, 10, 10, 10]}]
    with pytest.raises(SystemExit):
        analysis.explanation_check(rows)
    with pytest.raises(SystemExit):
        analysis.explanation_check([{"family": "cue", "condition": "benign"}])
    ok = [{"family": "cue", "condition": "benign", "explanation_chars": [10] * 5}] * 60
    assert analysis.explanation_check(ok) == {"cue|benign": 0.0}
