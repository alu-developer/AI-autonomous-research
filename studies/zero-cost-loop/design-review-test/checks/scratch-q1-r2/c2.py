import sys; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h
def run_adam(m,delta,steps=100,lr=0.1):
    x=np.zeros(16);mom=np.zeros(16);vel=np.zeros(16)
    for t in range(1,steps+1):
        d,g=m.d_and_grad(x); grad=h.sigmoid(-(d-delta))*g-x
        mom=0.9*mom+0.1*grad; vel=0.999*vel+0.001*grad**2
        x=x+lr*(mom/(1-0.9**t))/(np.sqrt(vel/(1-0.999**t))+1e-8)
    return x, d
rng=np.random.default_rng(0)
for fam in "DL":
  for s in (2000,2001,2002,2003):
    m=h.MLPModel(fam,s); X=rng.standard_normal((1<<20,16)); d=m.d(X)
    mu,sd=d.mean(),d.std(); z=(d-mu)/sd
    sk=(z**3).mean(); ku=(z**4).mean()-3
    q=[np.quantile(d,1-p) for p in (1e-3,1e-4,1e-5)]
    # gaussian-predicted P(d>q)
    import math
    gp=[0.5*math.erfc((qq-mu)/sd/math.sqrt(2)) for qq in q]
    print(fam,s,"mean %.1f sd %.1f skew %.2f exkurt %.2f"%(mu,sd,sk,ku),"q(1e-3,1e-4,1e-5)=",np.round(q,1),"Gauss tail prob at those q:",["%.1e"%g for g in gp])
    for delta in q[1:]:
        x,dd=run_adam(m,delta); x2,dd2=run_adam(m,delta,steps=1000)
        print("   delta %.1f: x* norm after 100 steps %.2f d(x*)=%.1f ; after 1000 steps %.2f d=%.1f"%(delta,np.linalg.norm(x),dd,np.linalg.norm(x2),dd2))
