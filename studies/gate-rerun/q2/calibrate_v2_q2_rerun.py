"""Calibration rule v2 for the Q2 rerun (after design review round 1), fixed before the v2 pilot ran.
Changes from v1: (1) a model counts only if it computes the target: training accuracy 1.0 AND cube accuracy (exact,
weighted by the input distribution) >= 0.99, so the target's relevant bits are the net's relevant bits up to 1% of
the input mass (review problem 1; a faithful oracle scored AUROC 0.82 on MIX under v1); (2) the ceiling criterion is
judged on the four methods other than gxi_signed (review problems 3-4: gxi_signed alone decided H2 and H3), per type
on MAJ, XOR3 and MIX, not pooled (pooling let MAJ stay at the ceiling).
Grid: p_plus 0.7, m_train in {32, 48, 64, 96, 128}, pilot seeds 600-629 (30 per type; never in the main run).
Rule: choose the LARGEST m_train such that (a) at least 30% of models of every type are retained, and (b) in at least
two of MAJ, XOR3, MIX, at least one of the four methods has mean AUROC <= 0.95 among retained models.
If none qualifies: the benchmark cannot be made both valid (net = target) and off the ceiling on this grid; then the
primary hypotheses that need method differences are relabelled 'estimate only' and this is reported as the outcome."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = ["AND", "MAJ", "XOR3", "MIX"]
M4 = ["gxi_abs", "ig_abs", "ablate0", "permute"]
METHODS = ["gxi_abs", "gxi_signed", "ig_abs", "ablate0", "permute"]
CUBE_ACC_MIN = 0.99


def retained(r): return (not r["excluded"]) and r.get("cube_acc", 0) >= CUBE_ACC_MIN


def table(recs):
    out = {}
    for m in sorted({r["m_train"] for r in recs}, reverse=True):
        rs = [r for r in recs if r["m_train"] == m]
        keep = {t: [r for r in rs if r["type"] == t and retained(r)] for t in TYPES}
        share = {t: len(keep[t]) / max(1, sum(1 for r in rs if r["type"] == t)) for t in TYPES}
        by_type = {t: ({k: float(np.mean([r["auroc"][k] for r in keep[t]])) for k in METHODS} if keep[t] else None) for t in TYPES}
        off = [t for t in ("MAJ", "XOR3", "MIX") if by_type[t] and min(by_type[t][k] for k in M4) <= 0.95]
        out[m] = {"retained_share": share, "by_type": by_type, "types_off_ceiling": off,
                  "qualifies": bool(min(share.values()) >= 0.3 and len(off) >= 2)}
    return out


if __name__ == "__main__":
    recs = [json.loads(l) for l in open(os.path.join(HERE, "results", "pilot_v2.jsonl"))]
    tab = table(recs); ch = next((m for m in sorted(tab, reverse=True) if tab[m]["qualifies"]), None)
    json.dump({"table": tab, "chosen_m_train": ch}, open(os.path.join(HERE, "results", "calibration_v2.json"), "w"), indent=1)
    print(json.dumps({"table": tab, "chosen_m_train": ch}, indent=1))
