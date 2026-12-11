import sys, numpy as np
sys.path.insert(0, '/tmp/rv_bu22gk/btdld'); import study as S
from scipy import stats
def cv(X, y, rng, grid, leak):
    folds = np.array_split(rng.permutation(len(y)), 5); err = np.zeros(len(grid))
    for f in folds:
        tr = np.setdiff1d(np.arange(len(y)), f); idx = np.r_[tr, f] if leak else tr
        for i, lam in enumerate(grid):
            b = S.ridge(X[idx], y[idx], lam); err[i] += ((X[f] @ b - y[f]) ** 2).mean()
    return grid[int(np.argmin(err))]
def rep(p, rng, grid, leak):
    beta = rng.normal(0, S.TAU, p)
    X = rng.normal(size=(60, p)); y = X @ beta + rng.normal(0, 1, 60)
    Xt = rng.normal(size=(2000, p)); yt = Xt @ beta + rng.normal(0, 1, 2000)
    lam = cv(X, y, rng, grid, leak); mse = lambda b: ((Xt @ b - yt) ** 2).mean()
    mo, mr = mse(S.ols(X, y)), mse(S.ridge(X, y, lam))
    return mo - mr, lam, mo, mr, mse(np.zeros(p)), np.linalg.eigvalsh(X.T@X).min()
R = 300
configs = {"frozen (leak, 1e-6..1e-3)": (S.GRID, True), "leak fixed, frozen grid": (S.GRID, False),
           "leak fixed, grid 1e-2..1e4": (np.logspace(-2, 4, 25), False), "leak kept, grid 1e-2..1e4": (np.logspace(-2, 4, 25), True)}
out = {}
for name, (g, leak) in configs.items():
    for p in [50, 10]:
        r = np.array([rep(p, np.random.default_rng([20261203, p, k, 7]), g, leak) for k in range(R)])
        d = r[:, 0]; m, sd = d.mean(), d.std(ddof=1); q = stats.t.ppf(0.9875, R - 1)
        out[(name, p)] = d
        print(f"{name:30s} p={p}: mean diff={m:.4g} sd={sd:.3g} CI97.5=[{m-q*sd/R**.5:.4g},{m+q*sd/R**.5:.4g}] "
              f"lam med={np.median(r[:,1]):.3g} at-low-edge={np.mean(r[:,1]==g[0]):.2f} at-high-edge={np.mean(r[:,1]==g[-1]):.2f} "
              f"OLS={r[:,2].mean():.3f} (median {np.median(r[:,2]):.3f}, max {r[:,2].max():.1f}) ridge={r[:,3].mean():.3f} null={r[:,4].mean():.3f} min-eig={np.median(r[:,5]):.3f}")
    a, b = out[(name, 50)], out[(name, 10)]; dd = a.mean() - b.mean(); se = (a.var(ddof=1)/R + b.var(ddof=1)/R) ** .5
    print(f"   H2 diff={dd:.4g} CI=[{dd-2.2414*se:.4g},{dd+2.2414*se:.4g}]")
print("theory: OLS excess p/(n-p-1):", 50/9, 10/49, " null MSE 1+p*tau^2:", 1+50*.0225, 1+10*.0225, " oracle lambda sigma^2/tau^2:", 1/.0225)
