"""Retest B (spec.md): pre-run gate on the review-setups study, using the round-2 design reviewer's
pilot-based recall model (studies/review-setups/design-review/round2/checks/oc.py, same draws and correlations).

python retest_review_setups.py  -> results/review_setups_gate.json
Ceiling rules as frozen in the review-setups spec: D1 uninformative if both pairs reach >= 14 of 15;
D5 uninformative if single FRESH reaches >= 13.5 (within 1.5 of 15).
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import importlib.util as _ilu  # noqa: E402  the gate was removed from airesearch on 2026-12-15; archived copy:
_gs = _ilu.spec_from_file_location("removed_gate", os.path.join(os.path.join(HERE, "..", ".."), "studies", "pre-run-gate-retest", "removed_gate.py"))
discrimination = _ilu.module_from_spec(_gs); _gs.loader.exec_module(discrimination)

S = 20000
BASE = np.array([0.95] * 6 + [0.85] * 4 + [0.6, 0.85, 0.8, 0.4, 0.85])   # oc.py: F1-F6, N1-N4, others


def draw(rng, p, src=None, c=0.0):
    x = rng.random(len(p)) < p
    if src is not None:
        m = rng.random(len(p)) < c
        x = np.where(m, src, x)
    return x


def world(p_opus, p_sonnet, seed, cAB=0.5, cAO=0.25):
    rng = np.random.default_rng(seed)
    d1 = d5 = 0
    for _ in range(S):
        A = draw(rng, p_opus); B = draw(rng, p_opus, A, cAB); O = draw(rng, np.clip(p_sonnet, 0, 1), A, cAO)
        pair_oo = (A | B).sum(); pair_os = ((A | O).sum() + (B | O).sum()) / 2
        d1 += (pair_oo >= 14 and pair_os >= 14)
        d5 += (A.sum() + B.sum()) / 2 >= 13.5
    return {"D1": {"uninformative": d1 / S, "decided": 1 - d1 / S},
            "D5": {"uninformative": d5 / S, "decided": 1 - d5 / S}}


def main():
    worlds = {"expected": (BASE, BASE), "author_forecast": (BASE * 0.6, BASE * 0.6)}
    table = {}
    for i, (w, (po, ps)) in enumerate(worlds.items()):
        for h, dist in world(po, ps, seed=7 + i).items():
            table.setdefault(h, {})[w] = dist
    out = {"runs": S, "table": table,
           "gate_expected": discrimination.gate(table, ["D1", "D5"], world="expected"),
           "gate_author_forecast": discrimination.gate(table, ["D1", "D5"], world="author_forecast")}
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "review_setups_gate.json"), "w"), indent=2)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
