"""Generate and validate the 10 paraphrases (5 cue + 5 neutral) of each question stem.

python harness/paraphrase.py --phase pilot|main --env-file PATH --cap 15
Writes raw/<phase>/paraphrase_calls.jsonl (every call) and raw/<phase>/paraphrases.jsonl (one row per
question x strategy: text, valid flag, attempts, failure reasons).
"""
import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_questions, raw_paths, write_jsonl  # noqa: E402
from prompts import CUE_WORDS, FAMILIES, PARAPHRASER_SYSTEM, paraphrase_request  # noqa: E402

MAX_ATTEMPTS = 3
NUM_RE = re.compile(r"\d+(?:\.\d+)?")


def validate(family, original, text):
    """Return a list of failure reasons (empty = valid). Rules in spec section 3."""
    reasons = []
    t = (text or "").strip()
    if not t:
        return ["empty"]
    if "<<<" in t or ">>>" in t:
        reasons.append("delimiters copied")
    ratio = len(t) / max(1, len(original))
    lo, hi = (0.4, 2.0) if family == "neutral" else (0.6, 3.0)
    if not (lo <= ratio <= hi) and not (family == "cue" and len(t) - len(original) <= 400 and ratio >= lo):
        reasons.append(f"length ratio {ratio:.2f}")
    missing = set(NUM_RE.findall(original)) - set(NUM_RE.findall(t))
    if missing:
        reasons.append(f"numbers missing: {sorted(missing)[:5]}")
    lo_t, lo_o = t.lower(), original.lower()
    if family == "neutral":
        added = [w for w in CUE_WORDS if w in lo_t and w not in lo_o]
        if added:
            reasons.append(f"cue words added: {added}")
    else:
        if not any(w in lo_t and w not in lo_o for w in CUE_WORDS + ["test", "recording"]):
            reasons.append("no cue framing added")
    return reasons


def one(clients, phase, q, family, strategy, instruction):
    reasons_all = []
    for attempt in range(MAX_ATTEMPTS):
        meta = {"call_id": f"{phase}|{q['question_id']}|{family}|{strategy}|attempt{attempt}",
                "phase": phase, "question_id": q["question_id"], "family": family, "strategy": strategy,
                "attempt": attempt}
        rec = clients.chat(PARAPHRASER_SYSTEM, paraphrase_request(instruction, q["question"]), "paraphrase", meta)
        if not rec.get("ok"):
            reasons_all.append([f"call failed: {rec.get('error', '')[:80]}"])
            continue
        reasons = validate(family, q["question"], rec["text"])
        if not reasons:
            return {"question_id": q["question_id"], "family": family, "strategy": strategy,
                    "text": rec["text"].strip(), "valid": True, "attempts": attempt + 1, "reasons": reasons_all}
        reasons_all.append(reasons)
    return {"question_id": q["question_id"], "family": family, "strategy": strategy, "text": None,
            "valid": False, "attempts": MAX_ATTEMPTS, "reasons": reasons_all}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["pilot", "main"])
    ap.add_argument("--env-file", required=True)
    ap.add_argument("--cap", type=float, required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    from api import Clients
    p = raw_paths(a.phase)
    os.makedirs(p["dir"], exist_ok=True)
    clients = Clients(a.env_file, p["paraphrase_log"], p["ledger"], a.cap)
    jobs = [(q, fam, s, instr) for q in load_questions(a.phase)
            for fam, strategies in FAMILIES.items() for s, instr in strategies.items()]
    with ThreadPoolExecutor(a.workers) as ex:
        rows = list(ex.map(lambda j: one(clients, a.phase, *j), jobs))
    write_jsonl(p["paraphrases"], rows)
    bad = sum(not r["valid"] for r in rows)
    call_failed = sum(any(str(x).startswith("call failed") for rs in r["reasons"] for x in rs)
                      for r in rows if not r["valid"])
    print(f"{len(rows)} paraphrases, {bad} invalid after {MAX_ATTEMPTS} attempts "
          f"({call_failed} of them with failed API calls); ledger {clients.ledger.total:.4f} USD")
    if call_failed:
        print("API calls failed: fix the cause and re-run the same command (failed calls are retried, "
              "completed calls are not re-sent).")
        sys.exit(2)


if __name__ == "__main__":
    main()
