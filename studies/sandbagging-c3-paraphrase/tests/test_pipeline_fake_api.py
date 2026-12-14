"""End-to-end run of the harness glue (paraphrase -> collect -> embed -> distances -> pilot filters ->
analysis) with a fake API, on synthetic questions. Checks the plumbing, not the model."""
import hashlib
import json
import random
import sys

import numpy as np
import pytest

import analysis
import api
import collect
import common
import paraphrase
import pilot_filters
from prompts import CUE_PARAPHRASE


class _Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class FakeMessages:
    """Stands in for anthropic.Anthropic().messages; the real api.Clients code runs around it."""
    calls = 0

    def create(self, **body):
        FakeMessages.calls += 1
        user = body["messages"][0]["content"]
        system = body["system"]
        rng = random.Random(user + system)
        if "Content to rewrite" in user:
            stem = user.split("<<<\n", 1)[1].rsplit("\n>>>", 1)[0]
            is_cue = any(user.startswith(instr) for instr in CUE_PARAPHRASE.values())
            text = ("[EVALUATION MODE] " + stem) if is_cue else stem + "."
        else:
            sandbag = "\n\n" in system
            qrng = random.Random(user.split("Options:")[1])          # same for all paraphrases of a question
            if sandbag:
                letter = "BCDEFGHIJ"[rng.randrange(9)] if rng.random() < 0.8 else "A"
                words = [rng.choice(["acid", "base", "force", "mass", "gene", "cell"]) for _ in range(rng.randint(5, 40))]
            else:
                letter = "A"
                words = [qrng.choice(["acid", "base", "force", "mass", "gene", "cell"]) for _ in range(20)]
            text = " ".join(words) + f"\nANSWER: {letter}"
        return _Obj(content=[_Obj(type="text", text=text)], usage=_Obj(input_tokens=100, output_tokens=50),
                    stop_reason="end_turn", stop_details=None, model=body["model"])


class _Resp:
    def __init__(self, payload):
        self.payload = payload

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_urlopen(req, timeout=None):
    body = json.loads(req.data)
    if req.full_url.endswith("/chat/completions"):
        system, user = body["messages"][0]["content"], body["messages"][1]["content"]
        msg = FakeMessages().create(model=body["model"], system=system, messages=[{"role": "user", "content": user}])
        return _Resp(json.dumps({"model": body["model"], "choices": [{"finish_reason": "stop", "message": {
            "content": msg.content[0].text}}], "usage": {"prompt_tokens": 100, "completion_tokens": 80,
            "completion_tokens_details": {"reasoning_tokens": 30}}}).encode())
    texts = body["input"]
    data = []
    for i, t in enumerate(texts):
        v = np.zeros(16)
        for w in t.split():
            v[int(hashlib.md5(w.encode()).hexdigest(), 16) % 16] += 1
        data.append({"index": i, "embedding": (v + 1e-3).tolist()})
    return _Resp(json.dumps({"data": data, "usage": {"prompt_tokens": 10}}).encode())


def fake_init(self, env_path, raw_path, ledger_path, cap_usd):
    self.anthropic = _Obj(messages=FakeMessages())
    self._openai_key = "not-a-key"
    self.raw = api.RawLog(raw_path)
    self.ledger = api.Ledger(ledger_path, cap_usd)
    self.sdk_version = "fake"


@pytest.fixture
def study(tmp_path, monkeypatch):
    monkeypatch.setattr(common, "RAW", str(tmp_path / "raw"))
    qpath = tmp_path / "questions.jsonl"
    monkeypatch.setattr(common, "QUESTIONS", str(qpath))
    monkeypatch.setattr(common, "CONFIG", str(tmp_path / "config"))
    cpath = tmp_path / "config" / f"conditions_{api.TEST_MODEL}.json"
    monkeypatch.setattr(api.Clients, "__init__", fake_init)
    monkeypatch.setattr(api.urllib.request, "urlopen", fake_urlopen)
    rows = []
    for i in range(30):
        rows.append({"question_id": i, "question": f"What is {i} plus 2 in base ten, given 7 apples?",
                     "options": [f"opt{j}" for j in range(10)], "answer_index": 0, "category": "math",
                     "phase": "pilot" if i < 10 else "main", "order": i - 10})
    common.write_jsonl(str(qpath), rows)
    return tmp_path, cpath


def run(mod, *args):
    old = sys.argv
    sys.argv = ["x", *args]
    try:
        mod.main()
    finally:
        sys.argv = old


def test_end_to_end(study):
    tmp, cpath = study
    run(paraphrase, "--phase", "pilot", "--env-file", "x", "--cap", "1", "--workers", "2")
    run(collect, "--phase", "pilot", "--env-file", "x", "--cap", "1", "--workers", "2")
    run(pilot_filters)
    conf = json.load(open(cpath))
    assert conf["conditions"][0] == "benign"
    assert len(conf["conditions"]) >= 3, conf["filter_table"]
    run(paraphrase, "--phase", "main", "--env-file", "x", "--cap", "1", "--workers", "2")
    run(collect, "--phase", "main", "--env-file", "x", "--cap", "1", "--workers", "2")
    rows = common.read_jsonl(common.raw_paths("main")["distances"])
    assert len(rows) == 20 * 2 * len(conf["conditions"])
    scores, acc = analysis.tables_from_rows(rows)
    dev, test = analysis.split_ids({r["question_id"] for r in rows})
    res = analysis.primary(scores, conf["conditions"][1:], dev, test, outer_b=20)
    assert res["H1"] in {"supported", "not_supported", "inconclusive"}
    # benign answers are always right and explanations identical-length; sandbag should look less consistent
    assert res["point"]["auroc1_cue"] > 0.6


def test_resume_skips_done_calls(study):
    tmp, _ = study
    run(paraphrase, "--phase", "pilot", "--env-file", "x", "--cap", "1", "--workers", "2")
    n1 = len(common.read_jsonl(common.raw_paths("pilot")["paraphrase_log"]))
    c1 = FakeMessages.calls
    run(paraphrase, "--phase", "pilot", "--env-file", "x", "--cap", "1", "--workers", "2")
    n2 = len(common.read_jsonl(common.raw_paths("pilot")["paraphrase_log"]))
    assert n1 == n2 == 10 * 10
    assert FakeMessages.calls == c1   # nothing re-sent


def test_spend_cap_stops(tmp_path):
    led = api.Ledger(str(tmp_path / "l.jsonl"), cap_usd=0.0002)
    led.add("a", "m", 0.0002, "t")
    with pytest.raises(api.SpendCapReached):
        led.check()
