"""Score the estimate-first test (spec.md) and run the mechanical audit of verify.reading (Part A).
Run from the repo root: python studies/estimate-first-test/analyse.py   -> results/analysis.json
"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from airesearch.verify import _g  # noqa: E402

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "items.json").read_text())
ITEMS, PLAN = D["items"], D["plan"]
IV = json.loads((ROOT / "studies/sesoi-retest/intervals.json").read_text())
QS = ("q1", "q2", "q3")
B, SEED = 10_000, 0


def scores():
    """item -> version -> question -> list of 0/1 errors; plus forced-verdict misreads (q1 == 'b')."""
    err = {i: {"V": {q: [] for q in QS + ("forced",)}, "E": {q: [] for q in QS + ("forced",)}} for i in ITEMS}
    missing = []
    for k, fmt in PLAN.items():
        ans = json.loads((HERE / "answers" / f"reader_{k}.json").read_text())
        for iid, ver in fmt.items():
            a = ans.get(iid)
            if not a or any(q not in a for q in QS):
                missing.append((k, iid))
                continue
            for q in QS:
                err[iid][ver][q].append(int(str(a[q]).strip().lower() != ITEMS[iid]["truth"][q]))
            err[iid][ver]["forced"].append(int(str(a["q1"]).strip().lower() == "b"))
    return err, missing


def boot(err, q):
    ids = list(err)
    def stat(sample):
        v = [x for i in sample for x in err[i]["V"][q]]
        e = [x for i in sample for x in err[i]["E"][q]]
        mv, me = sum(v) / len(v), sum(e) / len(e)
        return mv, me, me - mv
    point = stat(ids)
    rng = random.Random(SEED)
    draws = [stat([rng.choice(ids) for _ in ids]) for _ in range(B)]
    out = {}
    for j, name in enumerate(("V", "E", "E_minus_V")):
        xs = sorted(d[j] for d in draws)
        out[name] = {"estimate": point[j], "lo": xs[int(0.025 * B)], "hi": xs[int(0.975 * B) - 1], "level": 0.95}
    n = sum(len(err[i]["V"][q]) for i in ids)
    k_err = {v: sum(sum(err[i][v][q]) for i in ids) for v in ("V", "E")}
    out["counts"] = {"V": f"{k_err['V']}/{n}", "E": f"{k_err['E']}/{sum(len(err[i]['E'][q]) for i in ids)}"}
    return out


def same_misread(err):
    """Items misread in the same way by >= 2 of 3 E readers (defect rule ii)."""
    hits = []
    by_item = {}
    for k, fmt in PLAN.items():
        ans = json.loads((HERE / "answers" / f"reader_{k}.json").read_text())
        for iid, ver in fmt.items():
            if ver == "E":
                for q in QS:
                    a = str(ans[iid][q]).strip().lower()
                    if a != ITEMS[iid]["truth"][q]:
                        by_item.setdefault((iid, q, a), 0)
                        by_item[(iid, q, a)] += 1
    for key, n in by_item.items():
        if n >= 2:
            hits.append({"item": key[0], "question": key[1], "answer": key[2], "readers": n})
    return hits


VERDICT_WORDS = re.compile(r"\b(supported|inconclusive|significant|proven|confirms?|demonstrates?)\b", re.I)


def audit_reading():
    """Part A: mechanical checks of the E text against its frozen interval."""
    rows = []
    for iid, it in ITEMS.items():
        r, ne, text = IV[iid], it["no_effect"], it["E"]
        excludes = r["lo"] > ne or r["hi"] < ne
        checks = {
            "has_estimate_and_bounds": all(_g(x) in text for x in (r["est"], r["lo"], r["hi"])),
            "no_verdict_words": not VERDICT_WORDS.search(text),
            "no_effect_claim_consistent": ("is unlikely" in text) == excludes,
            "never_claims_no_effect": not re.search(r"\b(there is no effect|shows no effect|no effect exists)\b", text, re.I),
            "has_units": False,  # reading() takes no unit; recorded, not a pass/fail of the code
            "mentions_ceiling": "ceiling" in text,
        }
        rows.append({"id": iid, **checks, "ceiling_item": bool(r.get("ceiling"))})
    return rows


def main():
    err, missing = scores()
    res = {"missing_answers": missing, "per_question": {q: boot(err, q) for q in QS + ("forced",)},
           "same_misread_E": same_misread(err), "reading_audit": audit_reading()}
    defect_i = any(res["per_question"][q]["E_minus_V"]["lo"] > 0 for q in QS)
    res["reading_defect"] = {"rule_i": defect_i, "rule_ii": bool(res["same_misread_E"])}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "analysis.json").write_text(json.dumps(res, indent=1))
    for q in QS + ("forced",):
        p = res["per_question"][q]
        print(q, "V", p["counts"]["V"], "E", p["counts"]["E"], "E-V", {k: round(v, 3) for k, v in p["E_minus_V"].items()})
    print("defect", res["reading_defect"], "missing", missing)
    a = res["reading_audit"]
    for c in ("has_estimate_and_bounds", "no_verdict_words", "no_effect_claim_consistent", "never_claims_no_effect"):
        print(c, sum(r[c] for r in a), "/", len(a))
    print("ceiling items whose reading mentions the ceiling:",
          sum(r["mentions_ceiling"] for r in a if r["ceiling_item"]), "/", sum(r["ceiling_item"] for r in a))


if __name__ == "__main__":
    main()
