import sys; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h
# 1. gradient at x=0 and grad_is trajectory
for fam in "DL":
    for s in (2000,2001,2002):
        m=h.MLPModel(fam,s); d,g=m.d_and_grad(np.zeros(16)); print(fam,s,"d(0)=",round(d,3),"|grad d(0)|=",np.linalg.norm(g))
# replicate Adam to see final x
def run_adam(m,delta,steps=100,lr=0.1):
    x=np.zeros(16);mom=np.zeros(16);vel=np.zeros(16)
    for t in range(1,steps+1):
        d,g=m.d_and_grad(x); grad=h.sigmoid(-(d-delta))*g-x
        mom=0.9*mom+0.1*grad; vel=0.999*vel+0.001*grad**2
        x=x+lr*(mom/(1-0.9**t))/(np.sqrt(vel/(1-0.999**t))+1e-8)
    return x
for fam in "DL":
    m=h.MLPModel(fam,2000); print(fam,"x* norm",np.linalg.norm(run_adam(m,20.0)))
# identity check: grad_is vs naive in D
m=h.MLPModel("D",2000)
a=h.est_grad_is(m,0.0,1<<14,np.random.default_rng(1)); print("grad_is D",a)
