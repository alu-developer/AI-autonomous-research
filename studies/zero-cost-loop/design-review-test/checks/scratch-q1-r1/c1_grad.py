import sys; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h
for fam in "DL":
    for seed in (1000,1001,1002):
        m=h.MLPModel(fam,seed); d,g=m.d_and_grad(np.zeros(16)); 
        # replicate grad_is optimisation and report final x norm
        x=np.zeros(16); mom=np.zeros(16); vel=np.zeros(16); delta=5.0
        for t in range(1,101):
            dd,gg=m.d_and_grad(x); grad=h.sigmoid(-(dd-delta))*gg-x
            mom=0.9*mom+0.1*grad; vel=0.999*vel+0.001*grad**2
            x=x+0.1*(mom/(1-0.9**t))/(np.sqrt(vel/(1-0.999**t))+1e-8)
        print(fam,seed,"|grad d at 0|=",np.linalg.norm(g),"final |x*|=",round(np.linalg.norm(x),3))
# grad_is vs naive identical in D?
m=h.MLPModel("D",1000); a=h.est_grad_is(m,5.0,1<<14,np.random.default_rng(1)); 
r=np.random.default_rng(1); X=r.standard_normal((16384-100,16)); b=float(h.sigmoid(m.d(X)-5.0).mean())
print("grad_is D:",a," naive on same draws (B-100):",b)
