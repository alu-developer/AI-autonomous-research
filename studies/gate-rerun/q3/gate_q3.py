"""Pre-run go/no-go (rules step 3) for the Q3 rerun. Pilot = the original Q3 main run (30 seeds per cell,
../../zero-cost-loop/q3-superposition-correlation/results/q3.jsonl); the rerun uses new seeds only.
Expected world: pilot D records resampled per cell, each cell's mean shifted to its safeguard value
(discrimination.safeguard, 60% interval, on the side that makes each verdict harder). Point world: no shift.
v1 output: gate_results_v1.json (H3a as a primary verdict; sized the study at 6,000 seeds). v2 (after design review
round 1): primaries H1, H2, H3b; H3a_check reported in the expected world (safeguard) and in world 'indep_mean0' (pilot
records recentred to the mean 0 that exchangeability implies). Output gate_results_v2.json.
Analysis = the rerun's frozen verdict rules (analysis_q3_rerun.verdicts) with fewer bootstrap resamples (noise only)."""
import json, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import importlib.util as _ilu  # noqa: E402  the gate was removed from airesearch on 2026-12-15; archived copy:
_gs = _ilu.spec_from_file_location("removed_gate", os.path.join(os.path.join(HERE, "..", "..", ".."), "studies", "pre-run-gate-retest", "removed_gate.py"))
dsc = _ilu.module_from_spec(_gs); _gs.loader.exec_module(dsc)
import analysis_q3_rerun as A

PILOT = os.path.join(HERE, "..", "..", "zero-cost-loop", "q3-superposition-correlation", "results", "q3.jsonl")
recs = [json.loads(l) for l in open(PILOT)]
cells = {(c, l): np.array([r["D"] for r in recs if r["cond"] == c and r["lam"] == l and r["D"] is not None])
         for c in ("indep", "corr", "anti") for l in (0.0, 0.01)}
# side that makes each primary verdict harder: H1 corr0 toward 0 (lower); H2 effect toward 0 (corr0 upper, corr.01 lower);
# H3b anti0 toward 0 (upper); H3a indep0 toward the nearer band edge = away from 0 (the pilot mean is negative: lower)
side = {("corr", 0.0): "lower", ("corr", 0.01): "lower", ("anti", 0.0): "upper", ("indep", 0.0): "lower",
        ("indep", 0.01): None, ("anti", 0.01): None}
shift = {}
for k, v in cells.items():
    if side[k] is None: shift[k] = 0.0; continue
    sg = dsc.safeguard(list(v), side=side[k], seed=1)
    shift[k] = sg - float(v.mean())
# H2: corr0 lower makes the effect LARGER, so for H2 use corr0 upper instead; handled by a separate world
sg_c0_up = dsc.safeguard(list(cells[("corr", 0.0)]), side="upper", seed=1)

def make_sim(n, world):
    def simulate(w, rng):
        r = np.random.default_rng(rng.randrange(2**32))
        data = []
        for (c, l), v in cells.items():
            s = shift[(c, l)] if world == "expected" else 0.0
            if world == "indep_mean0": s = -float(v.mean()) if (c, l) == ("indep", 0.0) else 0.0
            elif world == "expected_h2" and (c, l) == ("corr", 0.0): s = sg_c0_up - float(v.mean())
            elif world == "expected_h2": s = shift[(c, l)]
            draw = r.choice(v, n) + s
            data += [{"cond": c, "lam": l, "D": float(d)} for d in draw]
        return data
    return simulate

def analyse(data):
    return A.verdicts(data, boot=1000, seed=random.randrange(2**31))

if __name__ == "__main__":
    out = {"pilot_means": {f"{c}|{l}": float(v.mean()) for (c, l), v in cells.items()},
           "pilot_sd": {f"{c}|{l}": float(v.std(ddof=1)) for (c, l), v in cells.items()},
           "safeguard_shift": {f"{c}|{l}": s for (c, l), s in shift.items()}, "corr0_upper_safeguard": sg_c0_up, "by_n": {}}
    primary = ["H1", "H2", "H3b"]  # v2: H3a is a symmetry check, not a verdict (design review round 1)
    random.seed(7)
    for n in [int(x) for x in sys.argv[1:]] or [30, 100, 300, 600, 1000]:
        tab = {}
        for world in ("expected", "expected_h2", "point", "indep_mean0"):
            t = dsc.run(make_sim(n, world), analyse, [world], n=200, seed=n)
            for h, d in t.items(): tab.setdefault(h, {}).update(d)
        # H2 is judged in its own expected world
        g = dsc.gate({h: d for h, d in tab.items() if h in ("H1", "H3b")}, ["H1", "H3b"], world="expected")
        g += dsc.gate({"H2": tab["H2"]}, ["H2"], world="expected_h2")
        out["by_n"][n] = {"table": tab, "gate_problems": g}
        print(n, json.dumps({h: tab[h] for h in primary + ["H3a_check"]}), g, flush=True)
    json.dump(out, open(os.path.join(HERE, "gate_results_v2.json"), "w"), indent=1)
