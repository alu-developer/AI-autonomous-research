import sys, numpy as np
sys.path.insert(0, "/tmp/rv_z9ih4e/aimya"); import study
# fraction of test points that are on wrong side (closer to other moon curve) at noise 0.05 -> Bayes error proxy
rng=np.random.default_rng([1,2,3]); study.NOISE=0.05
X,y=study.moons(200000,rng)
t=np.linspace(0,np.pi,2000); A=np.c_[np.cos(t),np.sin(t)]; B=np.c_[1-np.cos(t),0.5-np.sin(t)]
from scipy.spatial import cKDTree
da=cKDTree(A).query(X)[0]; db=cKDTree(B).query(X)[0]
pred=(db<da).astype(int); print("nearest-curve classifier error at sd .05:", (pred!=y).mean())
