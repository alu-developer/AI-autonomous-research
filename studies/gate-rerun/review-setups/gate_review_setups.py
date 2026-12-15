"""Pre-run go/no-go (rules step 3) for a rerun of the review-setups study (free arms only), BEFORE any new material
or review exists. Pilot = the finished study's main run (studies/review-setups/, 60 reviews): every arm caught 15 of 15
flaw instances. Decision rules D1 and D5 and their ceiling rules as frozen there (spec 'Decision rules'); recall
counts only (the false-alarm terms need clean packets and are left out: with recall at the ceiling the ceiling rule
fires first either way). Miss correlation between reviewers as in the round-2 reviewer's model (A-B 0.5, A-Sonnet 0.25).

Worlds
- pilot: recall 1.0 for every arm (15/15 each; a bootstrap of 15/15 is always 15/15, so the safeguard is 1.0 too).
- calibrated_p: every flaw caught with probability p by every arm (p = 0.5, 0.6, 0.7), the target of the 2026-12-11
  rule 'calibrate planted flaws on throwaway instances until caught roughly 50-70% of the time'. No true difference
  between arms, which is what the pilot shows (it cannot show more).
- calibrated_0.6_sonnet+0.15: as calibrated_0.6, but Sonnet catches with 0.75 and misses independently (cAO = 0): a
  real benefit of a second model, to see whether D1 could detect it.
Undecided = 'uninformative' (ceiling), as in discrimination.UNDECIDED. 'no detectable difference' is reported
separately: it is decisive by the frozen rule, but at 15 instances it is also what a modest true difference gives."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import importlib.util as _ilu  # noqa: E402  the gate was removed from airesearch on 2026-12-15; archived copy:
_gs = _ilu.spec_from_file_location("removed_gate", os.path.join(os.path.join(HERE, "..", "..", ".."), "studies", "pre-run-gate-retest", "removed_gate.py"))
dsc = _ilu.module_from_spec(_gs); _gs.loader.exec_module(dsc)

S = 20000


def draw(rng, p, k, src=None, c=0.0):
    x = rng.random(k) < p
    if src is not None:
        m = rng.random(k) < c
        x = np.where(m, src, x)
    return x


def sim(k, p_opus, p_son, cAB=0.5, cAO=0.25, seed=0):
    rng = np.random.default_rng(seed)
    out = {"D1": {}, "D5": {}}
    for _ in range(S):
        A = draw(rng, p_opus, k); B = draw(rng, p_opus, k, A, cAB); O = draw(rng, p_son, k, A, cAO)
        oo = (A | B).sum(); os_ = ((A | O).sum() + (B | O).sum()) / 2
        if oo >= k - 1 and os_ >= k - 1: d1 = "uninformative"
        elif os_ - oo >= 2 * k / 15: d1 = "recommend Opus + Sonnet"
        elif os_ - oo <= -2 * k / 15: d1 = "recommend two fresh Opus"
        else: d1 = "no detectable difference"
        single = (A.sum() + B.sum()) / 2
        if single >= k - 1.5 * k / 15: d5 = "uninformative"
        elif oo - single >= 2 * k / 15: d5 = "two fresh reviewers worth it"
        else: d5 = "one suffices"
        out["D1"][d1] = out["D1"].get(d1, 0) + 1 / S
        out["D5"][d5] = out["D5"].get(d5, 0) + 1 / S
    return out


if __name__ == "__main__":
    res = {}
    for k in (15, 30, 60):
        worlds = {"pilot": (1.0, 1.0, 0.5, 0.25), "calibrated_0.5": (0.5, 0.5, 0.5, 0.25),
                  "calibrated_0.6": (0.6, 0.6, 0.5, 0.25), "calibrated_0.7": (0.7, 0.7, 0.5, 0.25),
                  "calibrated_0.6_sonnet+0.15": (0.6, 0.75, 0.5, 0.0)}
        table = {}
        for i, (w, (po, ps, cab, cao)) in enumerate(worlds.items()):
            for h, d in sim(k, po, ps, cab, cao, seed=100 * k + i).items():
                table.setdefault(h, {})[w] = {a: round(b, 4) for a, b in d.items()}
        res[k] = {"table": table, "gate": {w: dsc.gate(table, ["D1", "D5"], world=w) for w in worlds}}
        print(k, json.dumps(res[k], indent=1))
    json.dump(res, open(os.path.join(HERE, "gate_results.json"), "w"), indent=1)
