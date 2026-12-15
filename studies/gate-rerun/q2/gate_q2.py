"""Pre-run go/no-go (rules step 3) for the Q2 rerun, at the calibrated setting (results/calibration.json).
Pilot = the calibration pilot's models at the chosen m_train (20 per type, seeds 500-519, not in the main run).
Expected world per primary hypothesis, built from real pilot records: draw 2,000 type-stratified bootstrap replicates
of the pilot; for each hypothesis take its deciding margin (distance of the deciding mean to its threshold, signed so
that the pilot's side is positive); pick the replicate at the safeguard quantile of that margin (the bound of the 60%
interval nearer the threshold, i.e. the 20th percentile, as discrimination.safeguard); that replicate's records are the
population. A simulated main run draws n models per type with replacement from it and runs the frozen analysis.
Also the point world (the pilot itself as population)."""
import json, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import importlib.util as _ilu  # noqa: E402  the gate was removed from airesearch on 2026-12-15; archived copy:
_gs = _ilu.spec_from_file_location("removed_gate", os.path.join(os.path.join(HERE, "..", "..", ".."), "studies", "pre-run-gate-retest", "removed_gate.py"))
dsc = _ilu.module_from_spec(_gs); _gs.loader.exec_module(dsc)
import analysis_q2_rerun as A

cal = json.load(open(os.path.join(HERE, "results", "calibration.json")))
M = cal["chosen_m_train"]
pilot = [json.loads(l) for l in open(os.path.join(HERE, "results", "pilot.jsonl"))]
pilot = [r for r in pilot if r["m_train"] == M]
by_t = {t: [r for r in pilot if r["type"] == t and not r["excluded"]] for t in A.TYPES}


def margins(recs):
    s = A.summarise(recs, boot=1, seed=0)  # point means only are used below
    ma = s["mean_auroc"]
    h1 = min(0.75 - ma["XOR3|gxi_signed"][0], ma["XOR3|permute"][0] - 0.9)          # >0: supported side
    h2 = min(ma[f"MAJ|{m}"][0] for m in A.METHODS) - 0.9                               # >0: supported side
    h3 = s["H3_spread_diff"][0] - 0.2                                                  # >0: supported side
    return {"H1": h1, "H2": h2, "H3": h3}


rng = np.random.default_rng(1)
reps = []
for _ in range(2000):
    rec = [by_t[t][i] for t in A.TYPES for i in rng.integers(0, len(by_t[t]), len(by_t[t]))]
    reps.append((margins(rec), rec))
pm = margins(pilot)
expected_pop = {}
for h in ("H1", "H2", "H3"):
    sign = 1 if pm[h] >= 0 else -1
    vals = np.array([sign * r[0][h] for r in reps])
    target = np.quantile(vals, 0.2)  # 60% interval bound nearer the threshold
    k = int(np.argmin(np.abs(vals - target)))
    expected_pop[h] = (reps[k][1], float(sign * vals[k]))


def sim(n, pop):
    def simulate(w, r):
        g = np.random.default_rng(r.randrange(2**32)); out = []
        for t in A.TYPES:
            rs = [x for x in pop if x["type"] == t]
            out += [rs[i] for i in g.integers(0, len(rs), n)]
        return out
    return simulate


def analyse(d): return A.verdicts(d, boot=2000, seed=random.randrange(2**31))


if __name__ == "__main__":
    random.seed(3)
    res = {"m_train": M, "pilot_margins": pm, "expected_margins": {h: v[1] for h, v in expected_pop.items()}, "by_n": {}}
    for n in [int(x) for x in sys.argv[1:]] or [20, 40, 80, 160]:
        tab = {}
        for h in ("H1", "H2", "H3"):
            t = dsc.run(sim(n, expected_pop[h][0]), analyse, ["expected"], n=200, seed=f"{n}{h}")
            tab.setdefault(h, {})["expected"] = t[h]["expected"]
        t = dsc.run(sim(n, pilot), analyse, ["point"], n=200, seed=f"{n}p")
        for h in ("H1", "H2", "H3"): tab[h]["point"] = t[h]["point"]
        res["by_n"][n] = {"table": tab, "gate_problems": dsc.gate(tab, ["H1", "H2", "H3"], world="expected")}
        print(n, json.dumps(tab), res["by_n"][n]["gate_problems"], flush=True)
    json.dump(res, open(os.path.join(HERE, "gate_results.json"), "w"), indent=1)
