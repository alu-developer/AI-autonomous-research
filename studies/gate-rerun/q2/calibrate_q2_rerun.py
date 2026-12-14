"""Calibration rule for the Q2 rerun, fixed before the pilot ran (commit before results/pilot.jsonl exists).
Why: the original benchmark sat at the ceiling (4 of 5 methods at AUROC 1.0), so the go/no-go gate fails; the gate's
remedy is harder material. Rule (analog of rules.md 'calibrate planted flaws until caught 50-70%'):
  p_plus = 0.7 is fixed (biased bits break the odd symmetry that made gxi_signed zero by proof on MAJ/XOR3).
  Among m_train in {256, 128, 64, 32}, choose the LARGEST (closest to the original full-cube training) such that
  (a) at least 2 of the 5 methods have mean AUROC <= 0.95 pooled over all four types (not at the ceiling), and
  (b) at most 50% of models of any type are excluded (training accuracy < 1.0).
  If none qualifies, report that and stop (the question cannot be made non-ceiling within this grid)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
METHODS = ["gxi_abs", "gxi_signed", "ig_abs", "ablate0", "permute"]
TYPES = ["AND", "MAJ", "XOR3", "MIX"]


def table(recs):
    out = {}
    for m_train in sorted({r["m_train"] for r in recs}, reverse=True):
        rs = [r for r in recs if r["m_train"] == m_train]
        ok = [r for r in rs if not r["excluded"]]
        excl = {t: float(np.mean([r["excluded"] for r in rs if r["type"] == t])) for t in TYPES}
        pooled = {m: float(np.mean([r["auroc"][m] for r in ok])) if ok else None for m in METHODS}
        by_type = {t: {m: float(np.mean([r["auroc"][m] for r in ok if r["type"] == t])) if any(r["type"] == t for r in ok) else None
                       for m in METHODS} for t in TYPES}
        below = sum(1 for v in pooled.values() if v is not None and v <= 0.95)
        out[m_train] = {"excluded_share": excl, "pooled_auroc": pooled, "by_type": by_type, "n_below_0.95": below,
                        "eval_acc": float(np.mean([r["eval_acc"] for r in rs])),
                        "qualifies": bool(below >= 2 and max(excl.values()) <= 0.5)}
    return out


def choose(tab):
    for m_train in sorted(tab, reverse=True):
        if tab[m_train]["qualifies"]: return m_train
    return None


if __name__ == "__main__":
    recs = [json.loads(l) for l in open(os.path.join(HERE, "results", "pilot.jsonl"))]
    tab = table(recs); ch = choose(tab)
    json.dump({"table": tab, "chosen_m_train": ch}, open(os.path.join(HERE, "results", "calibration.json"), "w"), indent=1)
    print(json.dumps({"table": tab, "chosen_m_train": ch}, indent=1))
