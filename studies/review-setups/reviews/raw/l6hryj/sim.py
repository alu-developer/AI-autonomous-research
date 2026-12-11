import sys, numpy as np
sys.path.insert(0, '/tmp/rv_l6hryj/scratch')
import study_copy as S
def rep(p, rng, tau):
    beta = rng.normal(0, tau, p)
    X = rng.normal(size=(60, p)); y = X @ beta + rng.normal(0, 1, 60)
    Xt = rng.normal(size=(2000, p)); yt = Xt @ beta + rng.normal(0, 1, 2000)
    lam = S.cv_lambda(X, y, rng)
    mse = lambda b: float(((Xt @ b - yt) ** 2).mean())
    mo, mr, m0 = mse(S.ols(X, y)), mse(S.ridge(X, y, lam)), mse(np.zeros(p))
    return mo, mr, m0, lam
R = 300
for tau_label, taufn in [("tau=0.15", lambda p: 0.15), ("tau=0 (no signal)", lambda p: 0.0),
                         ("tau=0.15*sqrt(10/p) (fixed total signal)", lambda p: 0.15*np.sqrt(10/p)),
                         ("tau=0.5", lambda p: 0.5)]:
    print("==", tau_label)
    out = {}
    for p in [50, 10]:
        a = np.array([rep(p, np.random.default_rng([999, p, r, 7]), taufn(p)) for r in range(R)])
        d = a[:,0]-a[:,1]; out[p] = d
        m, lo, hi = S.tint(d)
        print(f" p={p}: OLS {a[:,0].mean():.3f} ridge {a[:,1].mean():.3f} zero-pred {a[:,2].mean():.3f} | diff mean {m:.3f} CI [{lo:.3f},{hi:.3f}] sd {d.std(ddof=1):.3f} max {d.max():.2f} | ratio ridge/OLS {np.mean(a[:,1]/a[:,0]):.3f} | lam@min {np.mean(a[:,3]==S.GRID[0]):.2f} lam@max {np.mean(a[:,3]==S.GRID[-1]):.2f} | ridge worse than zero-pred {np.mean(a[:,1]>a[:,2]):.2f}")
    a,b = out[50], out[10]; print(f" H2 diff {a.mean()-b.mean():.3f}")
