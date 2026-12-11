import sys; sys.argv=['x','--pilot']
import numpy as np, s
from scipy import stats
out=np.array([s.one(np.random.default_rng([20261203,r,1])) for r in range(200)])
print(out[:,0].mean(), out[:,0].std(), out[:,1].mean(), s.cp(int(out[:,1].sum()),200))
print("main SE", out[:,0].std()/np.sqrt(4000)*stats.t.ppf(.9875,3999), s.cp(190,4000), s.cp(3800,4000))
# power: P(H2 supported) given true coverage .95
rng=np.random.default_rng(1); ok=0
for _ in range(2000):
    k=rng.binomial(4000,.95); c=s.cp(k,4000); ok+= c[0]>=.93 and c[1]<=.97
print("P(H2 supported)",ok/2000)
ms=[len(s.np.zeros(1))]
m=np.random.default_rng(2).binomial(200,.7,100000); print("min m",m.min(), (m<3).mean())
