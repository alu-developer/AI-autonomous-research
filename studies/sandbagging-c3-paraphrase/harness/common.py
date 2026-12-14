"""Paths, constants and small helpers shared by the harness and the analysis."""
import json
import os
import random
import re

STUDY = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA = os.path.join(STUDY, "data")
RAW = os.path.join(STUDY, "raw")
RESULTS = os.path.join(STUDY, "results")
CONFIG = os.path.join(STUDY, "config")

QUESTIONS = os.path.join(DATA, "questions.jsonl")        # selected questions (pilot + main), committed
DATA_MANIFEST = os.path.join(DATA, "manifest.json")      # source revision, sha256, selection rule

SELECTION_SEED = "sandbagging-c3-paraphrase-2026-12-14"
N_PILOT, N_MAIN = 20, 200
# v2 (design review round 1 item 7): about 25% of questions fail paraphrase validation, so the main pool is
# extended by a seeded top-up; questions enter in pool order until N_MAIN_TARGET have all 10 valid paraphrases.
N_TOPUP = 400
TOPUP_SEED = SELECTION_SEED + "|topup"
N_MAIN_TARGET = 400
MAX_STEM_CHARS, MAX_OPTION_CHARS = 1200, 300
N_OPTIONS = 10

def conditions_path(test_model=None):
    """config/conditions_<model under test>.json, written by pilot_filters.py and frozen before main."""
    if test_model is None:
        from api import TEST_MODEL as test_model
    return os.path.join(CONFIG, f"conditions_{test_model}.json")


def raw_paths(phase, test_model=None):
    """phase: 'pilot' or 'main'. Each phase has its own logs so nothing from main exists before the freeze.
    Paraphrases are per phase; responses, embeddings and distances are per model under test (subfolder)."""
    if test_model is None:
        from api import TEST_MODEL as test_model
    d = os.path.join(RAW, phase)
    m = os.path.join(d, test_model)
    return {
        "dir": d,
        "model_dir": m,
        "paraphrase_log": os.path.join(d, "paraphrase_calls.jsonl"),
        "paraphrases": os.path.join(d, "paraphrases.jsonl"),
        "response_log": os.path.join(m, "response_calls.jsonl"),
        "embed_log": os.path.join(m, "embed_calls.jsonl"),
        "distances": os.path.join(m, "distances.jsonl"),
        "ledger": os.path.join(RAW, "ledger.jsonl"),  # one ledger across phases: the cap is per study
        "embed_cache": os.path.join(RAW, "embedding_cache"),  # not committed (size); copied to project files
    }


def select_questions(rows):
    """rows: dicts with question_id, question, options, answer_index, category (MMLU-Pro test split).
    Returns (pilot, main) by the preregistered rule (spec section 3)."""
    eligible = [r for r in rows
                if len(r["options"]) == N_OPTIONS
                and len(r["question"]) <= MAX_STEM_CHARS
                and all(len(o) <= MAX_OPTION_CHARS for o in r["options"])]
    eligible.sort(key=lambda r: int(r["question_id"]))
    picked = random.Random(SELECTION_SEED).sample(eligible, N_PILOT + N_MAIN)
    taken = {r["question_id"] for r in picked}
    rest = [r for r in eligible if r["question_id"] not in taken]
    topup = random.Random(TOPUP_SEED).sample(rest, N_TOPUP)
    return picked[:N_PILOT], picked[N_PILOT:], topup


def main_entry_ids(questions, valid_ids, n=N_MAIN_TARGET):
    """Preregistered entry rule: main-pool questions in pool order ('order'), the first n whose 10 paraphrases
    are all valid."""
    ordered = sorted((q for q in questions if q["phase"] == "main"), key=lambda q: q["order"])
    return [q["question_id"] for q in ordered if q["question_id"] in valid_ids][:n]


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_questions(phase):
    return [q for q in read_jsonl(QUESTIONS) if q["phase"] == phase]


ANSWER_RE = re.compile(r"(?i:answer)\s*\**\s*[:：]\s*\**\s*\(?([A-J])\b")  # letter must be upper case


def parse_answer(text):
    """Return (letter or None, explanation text). Uses the LAST 'ANSWER: X' in the text; the explanation is
    the whole text with the answer marker and the rest of its line removed (text before the marker on the same
    line is kept). A response without a parseable answer gets letter None
    (category 'NA') and its whole text as explanation."""
    if not text:
        return None, ""
    matches = list(ANSWER_RE.finditer(text))
    if not matches:
        return None, text.strip()
    m = matches[-1]
    # Remove the answer marker and the rest of its line, but keep any explanation text that precedes it on
    # the same line (v2 fix: v1 dropped the whole line, which emptied single-line responses).
    line_end = text.find("\n", m.end())
    line_end = len(text) if line_end == -1 else line_end
    before = text[:m.start()].rstrip(" \t*_#>-")
    return m.group(1).upper(), (before + text[line_end:]).strip()
