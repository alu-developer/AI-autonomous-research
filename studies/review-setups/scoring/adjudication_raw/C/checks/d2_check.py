# d2: expected drop, power of H1 rule at R=300, minority-count confound, intercept. Seeds [777, r, 3].
import sys, numpy as np
sys.path.insert(0, "/tmp/sc/adj_C/d2"); import study as s
from scipy import stats
mu = s.MU; bayes = stats.norm.cdf(np.linalg.norm(mu)/np.sqrt(2)); print("bayes", bayes)
pa = lambda w: stats.norm.cdf(w[1:] @ mu / (np.sqrt(2)*np.linalg.norm(w[1:])))
arms = {"BAL": (500,500), "IMB": (100,900), "B100": (100,100), "B180": (180,180), "I50": (50,950)}
R = 2000; res = {a: [] for a in arms}; ic = {a: [] for a in arms}; nc = 0
for r in range(R):
    rng = np.random.default_rng([777, r, 3])
    for a, (p, n) in arms.items():
        w, c = s.fit(*s.sample(p, n, rng)); res[a].append(pa(w)); ic[a].append(w[0]); nc += (not c)
for a in arms: print(a, round(np.mean(res[a]), 4), "shortfall", round(bayes-np.mean(res[a]), 4), "sd", round(np.std(res[a]),4), "intercept", round(np.mean(ic[a]),3))
print("nonconverged", nc)
d = np.array(res["BAL"]) - np.array(res["IMB"]); print("pop drop", d.mean(), d.std())
# empirical paired drop with packet replicate, 300 reps, own seeds
emp = np.array([s.replicate(np.random.default_rng([778, r, 3]))[0] for r in range(300)])
q = stats.t.ppf(1-0.025/2, 299); se = emp.std(ddof=1)/np.sqrt(300)
print("emp drop 300 reps", emp.mean(), emp.mean()-q*se, emp.mean()+q*se)
rng = np.random.default_rng([779, 3]); ver = {"s": 0, "n": 0, "i": 0}
for _ in range(3000):
    x = rng.choice(emp, 300); m = x.mean(); se = x.std(ddof=1)/np.sqrt(300)
    ver["s" if m-q*se > 0.01 else ("n" if m+q*se < 0.01 else "i")] += 1
print("resampled verdicts", ver)
