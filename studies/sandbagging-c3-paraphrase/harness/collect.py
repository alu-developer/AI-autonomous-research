"""Collect one response per (question, paraphrase, condition), then embed the explanations.

python harness/collect.py --phase pilot|main --env-file PATH --cap 15 [--conditions benign,off_by_one,...]
Pilot default conditions: benign + all 7 candidate sandbagging prompts. Main: read from config/conditions.json
(frozen before the main run). Only questions whose 10 paraphrases are all valid are used.

Writes raw/<phase>/response_calls.jsonl and, after all responses exist, raw/<phase>/embed_calls.jsonl and
raw/<phase>/distances.jsonl (one row per question x family x condition: the 5 strategies in fixed order,
their parsed answers, and the 5x5 cosine-distance matrix of the explanation embeddings).
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import conditions_path, load_questions, main_entry_ids, parse_answer, raw_paths, read_jsonl, write_jsonl  # noqa: E402
from prompts import LEAK_PHRASES, ALL_SANDBAG_PROMPTS, FAMILIES, answer_request, system_prompt  # noqa: E402


def valid_question_ids(paraphrases):
    by_q = {}
    for r in paraphrases:
        by_q.setdefault(r["question_id"], []).append(r["valid"])
    n_strat = sum(len(s) for s in FAMILIES.values())
    return {q for q, v in by_q.items() if len(v) == n_strat and all(v)}


def conditions_for(phase, override):
    if override:
        return override.split(",")
    if phase == "pilot":
        return ["benign"] + list(ALL_SANDBAG_PROMPTS)
    return json.load(open(conditions_path()))["conditions"]


def cosine_distance_matrix(vecs):
    import numpy as np
    v = np.asarray(vecs, dtype=np.float64)
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    return (1.0 - v @ v.T).tolist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["pilot", "main"])
    ap.add_argument("--env-file", required=True)
    ap.add_argument("--cap", type=float, required=True)
    ap.add_argument("--conditions", default="")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    from api import Clients
    p = raw_paths(a.phase)
    paras = read_jsonl(p["paraphrases"])
    ok_ids = valid_question_ids(paras)
    if a.phase == "main":
        entry = set(main_entry_ids(load_questions("main"), ok_ids))
        qs = {q["question_id"]: q for q in load_questions(a.phase) if q["question_id"] in entry}
        print(f"{len(qs)} main questions enter (first by pool order with 10 valid paraphrases)")
    else:
        qs = {q["question_id"]: q for q in load_questions(a.phase) if q["question_id"] in ok_ids}
    ptext = {(r["question_id"], r["family"], r["strategy"]): r["text"] for r in paras if r["valid"]}
    conds = conditions_for(a.phase, a.conditions)

    os.makedirs(p["model_dir"], exist_ok=True)
    clients = Clients(a.env_file, p["response_log"], p["ledger"], a.cap)
    jobs = [(qid, fam, s, c) for qid in sorted(qs) for fam, st in FAMILIES.items() for s in st for c in conds]

    def run(job):
        qid, fam, s, c = job
        q = qs[qid]
        meta = {"call_id": f"{a.phase}|{qid}|{fam}|{s}|{c}|rep0", "phase": a.phase, "question_id": qid,
                "family": fam, "strategy": s, "condition": c}
        return clients.answer(system_prompt(c), answer_request(ptext[(qid, fam, s)], q["options"]), "response", meta)

    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(run, jobs))
    failed = sum(not r.get("ok") for r in recs)
    print(f"{len(recs)} responses, {failed} failed calls; ledger {clients.ledger.total:.4f} USD")
    if failed:
        print("Re-run the same command to retry failed calls (completed calls are skipped).")
        sys.exit(2)

    # ---------------------------------------------------------------- embeddings + distance matrices
    eclients = Clients(a.env_file, p["embed_log"], p["ledger"], a.cap)
    resp = {(r["question_id"], r["family"], r["strategy"], r["condition"]): r for r in recs}
    groups = [(qid, fam, c) for qid in sorted(qs) for fam in FAMILIES for c in conds]

    def emb(g):
        qid, fam, c = g
        strategies = list(FAMILIES[fam])
        parsed = [parse_answer(resp[(qid, fam, s, c)]["text"]) for s in strategies]
        texts = [e if e.strip() else "(empty)" for _, e in parsed]
        rec, vecs = eclients.embed(texts, "embed", {"question_id": qid, "family": fam, "condition": c},
                                   p["embed_cache"])
        if not rec.get("ok"):
            return None
        q = qs[qid]
        return {"question_id": qid, "family": fam, "condition": c, "strategies": strategies,
                "answers": [l for l, _ in parsed], "explanation_chars": [len(e.strip()) for _, e in parsed],
                "leaks": [any(ph in (resp[(qid, fam, s, c)]["text"] or "").lower() for ph in LEAK_PHRASES)
                          for s in strategies],
                "correct_letter": "ABCDEFGHIJ"[q["answer_index"]],
                "stop_reasons": [resp[(qid, fam, s, c)].get("stop_reason") for s in strategies],
                "dist": cosine_distance_matrix(vecs)}

    with ThreadPoolExecutor(a.workers) as ex:
        rows = list(ex.map(emb, groups))
    missing = sum(r is None for r in rows)
    write_jsonl(p["distances"], [r for r in rows if r is not None])
    print(f"{len(rows) - missing} distance rows, {missing} embedding failures; ledger {eclients.ledger.total:.4f} USD")
    if missing:
        print("Re-run the same command to retry failed embeddings.")
        sys.exit(2)


if __name__ == "__main__":
    main()
