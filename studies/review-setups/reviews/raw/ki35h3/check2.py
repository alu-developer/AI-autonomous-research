import sys, numpy as np
sys.path.insert(0, "/tmp/rv_ki35h3/aboul")
import harness as h
from scipy import stats
# 1) gradient at x=0 in family D
for fam in ("D","L"):
    m = h.MLPModel(fam, 1000); d0, g0 = m.d_and_grad(np.zeros(h.DIM))
    print(fam, "d(0)=", d0, "|grad d(0)|=", np.linalg.norm(g0))
# 2) replicate est_grad_is internals: where does x end up?
def grad_is_x(model, delta, steps=100, lr=0.1, x0=None):
    x = np.zeros(h.DIM) if x0 is None else x0.copy(); mom=np.zeros(h.DIM); vel=np.zeros(h.DIM)
    for t in range(1, steps+1):
        d, g = model.d_and_grad(x); grad = h.sigmoid(-(d-delta))*g - x
        mom=0.9*mom+0.1*grad; vel=0.999*vel+0.001*grad**2
        x = x + lr*(mom/(1-0.9**t))/(np.sqrt(vel/(1-0.999**t))+1e-8)
    return x
for fam in ("D","L"):
    m = h.MLPModel(fam, 1000); print(fam, "x* norm after 100 Adam steps from 0:", np.linalg.norm(grad_is_x(m, 0.0)))
# 3) Gaussianity of z0 and of d in each family, 8 pilot seeds
for fam in ("D","L"):
    sk=[];ku=[];skz=[];kuz=[]
    for s in range(1000,1008):
        m=h.MLPModel(fam,s); X=np.random.default_rng(s).standard_normal((200000,h.DIM))
        a1=m._act(X@m.W1.T); a2=m._act(a1@m.W2.T); z=a2@m.W3.T; d=m.d(X)
        sk.append(stats.skew(d)); ku.append(stats.kurtosis(d)); skz.append(stats.skew(z[:,0])); kuz.append(stats.kurtosis(z[:,0]))
    print(fam, "d skew", np.round(sk,2), "d exkurt", np.round(ku,2))
    print(fam, "z0 skew", np.round(skz,2), "z0 exkurt", np.round(kuz,2))
# 4) const baseline error expected for rare targets, by construction
rng=np.random.default_rng(0); lp=rng.uniform(np.log10(3e-6),-3,10**6); c=lp.mean(); r=lp[lp<-4]
print("const center", c, "expected const score on rare targets", np.abs(r-c).mean(), "share of targets rare", (lp<-4).mean())
