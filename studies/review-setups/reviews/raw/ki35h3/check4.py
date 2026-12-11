# Is d's non-Gaussianity from logsumexp over 19 classes? Compare d with z0 - z1 (2-class) in family L and D.
import sys, numpy as np
sys.path.insert(0, "/tmp/rv_ki35h3/aboul")
import harness as h
from scipy import stats
for fam in ("D","L"):
    out=[]
    for s in range(1000,1006):
        m=h.MLPModel(fam,s); X=np.random.default_rng(s).standard_normal((200000,h.DIM))
        z=m._act(m._act(X@m.W1.T)@m.W2.T)@m.W3.T; d2=z[:,0]-z[:,1]
        out.append((round(stats.skew(d2),2),round(stats.kurtosis(d2),2)))
    print(fam,"2-class d=z0-z1 (skew, exkurt):",out)
