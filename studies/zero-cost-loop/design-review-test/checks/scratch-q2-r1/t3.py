import sys, numpy as np
sys.path.insert(0,'/home/user/review-packets/q2'); import harness as h
X=h.X_ALL; N=h.N_BITS; HID=h.HID
def train(y, seed, steps=6000, lr=0.02, freeze_bias=False):
    rng = np.random.default_rng([h.MASTER_SEED, seed, 5])
    W1 = rng.normal(0, 1/np.sqrt(N), (HID, N)); b1=np.zeros(HID); w2=rng.normal(0,1/np.sqrt(HID),HID)
    P=[W1,b1,w2,np.array(0.0)]; m=[np.zeros_like(p) for p in P]; v=[np.zeros_like(p) for p in P]; n=len(X)
    b1hist=[]
    for t in range(1,steps+1):
        hh=np.tanh(X@P[0].T+P[1]); f=hh@P[2]+P[3]
        g=-y/(1+np.exp(np.clip(y*f,-30,30)))/n; gh=np.outer(g,P[2])*(1-hh**2)
        grads=[gh.T@X, gh.sum(0), hh.T@g, np.array(g.sum())]
        if t in (1,10,100): b1hist.append(float(np.abs(grads[1]).max()))
        if freeze_bias: grads[1]=grads[1]*0; grads[3]=grads[3]*0
        for i in range(4):
            m[i]=0.9*m[i]+0.1*grads[i]; v[i]=0.999*v[i]+0.001*grads[i]**2
            P[i]=P[i]-lr*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
    return h.Net(P[0],P[1],P[2],float(P[3])), b1hist
for ft in ["MAJ","XOR3"]:
  for seed in (1100,1102):
    rel,y=h.make_task(ft,seed)
    for fb in (False,True):
        net,bh=train(y,seed,freeze_bias=fb); GX=net.grad(X)*X; s=np.abs(GX.mean(0))
        print(ft,seed,"freeze_bias",fb,"max|b1 grad| at t=1,10,100",["%.1e"%b for b in bh],"max|b1| %.1e"%np.abs(net.b1).max(),"gxi_signed max %.1e"%s.max(),"AUROC %.3f"%h.auroc(s,rel),"acc",(np.sign(net.f(X))==y).mean())
