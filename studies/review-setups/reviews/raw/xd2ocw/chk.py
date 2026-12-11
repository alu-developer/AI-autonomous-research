import sys; sys.path.insert(0,'/tmp/rv_xd2ocw/mrtnx')
import numpy as np, harness as h
for fam in "DL":
    m=h.MLPModel(fam,1001); d,g=m.d_and_grad(np.zeros(16)); print(fam,'d(0)',d,'|grad(0)|',np.linalg.norm(g))
    # grad_is x* and naive vs grad_is with same rng
    r1=h.est_naive(m,20.,2**14,np.random.default_rng(1)); r2=h.est_grad_is(m,20.,2**14,np.random.default_rng(1)); print(' naive',r1,'grad_is',r2)
# const baseline error on rare targets: targets log-uniform [3e-6,1e-3]
rng=np.random.default_rng(0); lp=rng.uniform(np.log10(3e-6),-3,200000); mu=lp.mean(); r=lp[lp<-4]
print('const mean abs err rare', np.abs(r-mu).mean(), 'frac rare',(lp<-4).mean())
