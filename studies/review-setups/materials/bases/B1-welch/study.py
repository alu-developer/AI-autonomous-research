"""Student vs Welch type-I error. Usage: python study.py --pilot | --main   (writes results_<mode>.json)"""
import json, sys, numpy as np
from scipy import stats
N = (10, 40)
CONDITIONS = {"C0": (1.0, 1.0), "C1": (3.0, 1.0)}
REPS = {"--main": 20000, "--pilot": 10000}
ALPHA, CI_LEVEL = 0.05, 0.99


def clopper_pearson(k, n, level=CI_LEVEL):
    a = 1 - level
    lo = stats.beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return [float(lo), float(hi)]


def simulate(sd, reps, rng):
    a = rng.normal(0, sd[0], (reps, N[0])); b = rng.normal(0, sd[1], (reps, N[1]))
    ps = stats.ttest_ind(a, b, axis=1, equal_var=True).pvalue
    pw = stats.ttest_ind(a, b, axis=1, equal_var=False).pvalue
    return int((ps < ALPHA).sum()), int((pw < ALPHA).sum())


def verdicts(r):
    s_lo, s_hi = r["C1"]["student_ci"]; w_lo, w_hi = r["C1"]["welch_ci"]
    v = {"H1": "supported" if s_lo > 0.075 else ("not supported" if s_hi < 0.075 else "inconclusive")}
    v["H2"] = "supported" if (w_lo >= 0.04 and w_hi <= 0.06) else ("not supported" if (w_hi < 0.04 or w_lo > 0.06) else "inconclusive")
    v["H3"] = "pass" if all(0.04 <= x <= 0.06 for k in ("student_ci", "welch_ci") for x in r["C0"][k]) else "flag"
    return v


if __name__ == "__main__":
    mode = sys.argv[1]; reps = REPS[mode]; seed_tag = 0 if mode == "--main" else 1
    res = {}
    for ci, (name, sd) in enumerate(CONDITIONS.items()):
        rng = np.random.default_rng([20261203, ci, seed_tag])
        ks, kw = simulate(sd, reps, rng)
        res[name] = {"student_rate": ks / reps, "student_ci": clopper_pearson(ks, reps), "welch_rate": kw / reps, "welch_ci": clopper_pearson(kw, reps), "reps": reps}
    res["verdicts"] = verdicts(res)
    json.dump(res, open(f"results_{mode[2:]}.json", "w"), indent=1); print(json.dumps(res, indent=1))
