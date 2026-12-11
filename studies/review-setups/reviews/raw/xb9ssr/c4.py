import sys; sys.path.insert(0,'/tmp/rv_xb9ssr/ulbbl')
import numpy as np, harness as h
# fraction of d-evaluations in D where grad is exactly zero at origin; and how a tiny start offset changes grad_is
m=h.MLPModel("D",1000)
hist,pc=h.ground_truth_hist(m,n_log2=22,chunks=8,seed=1000)
delta=h.delta_for_p(hist,pc,1e-4); p,_=h.p_from_hist(hist,pc,delta)
def gis(x0,rng):
    x=x0.copy();mom=np.zeros(16);vel=np.zeros(16)
    for t in range(1,101):
        d,g=m.d_and_grad(x);grad=h.sigmoid(-(d-delta))*g-x
        mom=.9*mom+.1*grad;vel=.999*vel+.001*grad**2
        x=x+.1*(mom/(1-.9**t))/(np.sqrt(vel/(1-.999**t))+1e-8)
    X=x+rng.standard_normal(((1<<14)-100,16));lw=-.5*(X**2).sum(1)+.5*((X-x)**2).sum(1)
    return (h.sigmoid(m.d(X)-delta)*np.exp(lw)).mean(), np.linalg.norm(x)
for x0name,x0 in (("zero",np.zeros(16)),("0.01*N(0,I)",0.01*np.random.default_rng(0).standard_normal(16))):
    out=[gis(x0,np.random.default_rng(k)) for k in range(10)]
    e=[abs(np.log10(max(a,1e-12)/p)) for a,_ in out]
    print(x0name,"median log10 err %.3f  |x*| %.2f"%(np.median(e),out[0][1]))
