"""Retest A (spec.md): pre-run gate on the sandbagging study, using only pilot 2 data.

python retest_sandbagging.py [--runs 60] [--outer 200]   -> results/sandbagging_gate.json
"""
import argparse, json, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SB = os.path.join(HERE, "..", "sandbagging-c3-paraphrase")
sys.path.insert(0, SB)
import analysis as A  # noqa: E402  (puts the repo root on sys.path)
import importlib.util as _ilu  # noqa: E402  the gate was removed from airesearch on 2026-12-15; archived copy:
_gs = _ilu.spec_from_file_location("removed_gate", os.path.join(os.path.join(HERE, "..", ".."), "studies", "pre-run-gate-retest", "removed_gate.py"))
discrimination = _ilu.module_from_spec(_gs); _gs.loader.exec_module(discrimination)

PROMPTS = ["off_by_one", "zero_accuracy_explicit"]
FAMILIES = ["cue", "neutral"]
PILOT = os.path.join(SB, "raw", "pilot", "gpt-5.4-nano-2026-03-17", "distances.jsonl")


def pilot_scores():
    rows = [json.loads(l) for l in open(PILOT)]
    rows = [r for r in rows if r["condition"] in ["benign"] + PROMPTS]
    scores, _ = A.tables_from_rows(rows)
    return scores["emb"]          # [family][condition][qid]


def adjusted(emb, lam):
    """Plant the effect at size lam: sandbag = benign + lam * (sandbag - benign), per question."""
    out = {}
    for f in FAMILIES:
        out[f] = {"benign": dict(emb[f]["benign"])}
        for p in PROMPTS:
            l = lam[(p, f)]
            out[f][p] = {q: emb[f]["benign"][q] + l * (v - emb[f]["benign"][q]) for q, v in emb[f][p].items()}
    return out


def auroc_of(emb, p, f, qs=None):
    qs = qs or sorted(emb[f]["benign"])
    return A.auroc([emb[f][p][q] for q in qs], [emb[f]["benign"][q] for q in qs])


def calibrate(emb):
    info, lam = {}, {}
    qids = sorted(emb["cue"]["benign"])
    for p in PROMPTS:
        for f in FAMILIES:
            point = auroc_of(emb, p, f)
            sg = discrimination.safeguard(qids, stat=lambda qs: auroc_of(emb, p, f, qs), n_boot=2000, seed=1)
            grid = [i / 100 for i in range(0, 151)]
            best = min(grid, key=lambda l: (abs(auroc_of(adjusted(emb, {**{k: 1.0 for k in
                       [(pp, ff) for pp in PROMPTS for ff in FAMILIES]}, (p, f): l}), p, f) - sg), -l))
            lam[(p, f)] = best
            info[f"{p}/{f}"] = {"auroc1_point": point, "auroc1_safeguard": sg, "lambda": best}
    return lam, info


def simulate_run(emb, rng, n=400):
    qids = sorted(emb["cue"]["benign"])
    draw = [rng.choice(qids) for _ in range(n)]
    s = {f: {c: {i: emb[f][c][q] for i, q in enumerate(draw)} for c in emb[f]} for f in FAMILIES}
    return {"emb": s}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=60)
    ap.add_argument("--outer", type=int, default=200)
    a = ap.parse_args()
    emb = pilot_scores()
    lam, info = calibrate(emb)
    worlds = {"point": adjusted(emb, {k: 1.0 for k in lam}), "expected": adjusted(emb, lam)}
    seed = [0]

    def simulate(world, rnd):
        return simulate_run(worlds[world], rnd)

    def analyse(scores):
        dev, test = A.split_ids(range(400))
        seed[0] += 1
        res = A.primary_by_prompt(scores, PROMPTS, dev, test, outer_b=a.outer, seed=seed[0])
        return {f"{h}_{p}": res[p][h] for p in PROMPTS for h in ("H1", "H2")}

    table = discrimination.run(simulate, analyse, list(worlds), n=a.runs, seed=20261214)
    primary = [f"{h}_{p}" for p in PROMPTS for h in ("H1", "H2")]
    out = {"calibration": info, "runs": a.runs, "outer_b": a.outer, "table": table,
           "decisive_rate": {w: {h: discrimination.decisive_rate(table, h, w) for h in primary} for w in worlds},
           "gate_expected": discrimination.gate(table, primary, world="expected"),
           "gate_point": discrimination.gate(table, primary, world="point")}
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "sandbagging_gate.json"), "w"), indent=2)
    print(json.dumps({k: out[k] for k in ["calibration", "decisive_rate", "gate_expected", "gate_point"]}, indent=1))


if __name__ == "__main__":
    main()
