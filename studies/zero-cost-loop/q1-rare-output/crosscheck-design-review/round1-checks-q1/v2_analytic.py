import numpy as np, harness as h
from rerun_grad_is import est_grad_is_v2
MU,SIG=-14.0,4.0
for delta in (-4.0, 0.0, 4.0):
    pa=h.analytic_p(MU,SIG,delta); m=h.LinearGaussModel(MU,SIG)
    e1=[abs(np.log10(max(h.est_grad_is(m,delta,1<<14,np.random.default_rng(i)),1e-12)/pa)) for i in range(15)]
    e2=[abs(np.log10(max(est_grad_is_v2(m,delta,1<<14,np.random.default_rng(i))[0],1e-12)/pa)) for i in range(15)]
    print("delta",delta,"p=%.2e"%pa,"v1 median logerr %.3f"%np.median(e1),"v2 %.3f"%np.median(e2))
# Adam movement in family D: does Adam move away from the start, and how much does it improve the objective?
for seed in (1000,1001,1002):
    m=h.MLPModel("D",seed)
    for delta in (5.0,20.0,40.0):
        v,xs,xe=est_grad_is_v2(m,delta,1<<14,np.random.default_rng(1))
        obj=lambda x: float(h.log_sigmoid(m.d(x[None])[0]-delta)-0.5*x@x)
        print("D",seed,"delta",delta,"|xs| %.2f |xe| %.2f |xe-xs| %.2f obj start %.1f end %.1f"%(np.linalg.norm(xs),np.linalg.norm(xe),np.linalg.norm(xe-xs),obj(xs),obj(xe)))
# The packet test with Adam disabled (steps=0): does it still pass?
m=h.MLPModel("D",1000); v,xs,xe=est_grad_is_v2(m,5.0,1<<12,np.random.default_rng(1),steps=0)
print("steps=0: |xs|>0.5",np.linalg.norm(xs)>0.5,"|xe|>0.5",np.linalg.norm(xe)>0.5,"grad(xe)!=0",np.linalg.norm(m.d_and_grad(xe)[1])>0)
