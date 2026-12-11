import numpy as np
rng=np.random.default_rng(5); S=20000
hi=np.array([0.95]*6+[0.85]*4+[0.6,0.85,0.8,0.4,0.85])
def draw(p,src=None,c=0.0):
    x=rng.random(len(p))<p
    if src is not None: m=rng.random(len(p))<c; x=np.where(m,src,x)
    return x
for name,p in [("high",hi),("x0.8",hi*.8),("author x0.6",hi*.6)]:
    for c in (0.0,0.5,0.8):
        f=0
        for _ in range(S):
            A=draw(p);B=draw(p,A,c); f+= ((A|B).sum()-(A.sum()+B.sum())/2)>=2
        print(name,"corr",c,"P(D5 says two reviewers worth it)",round(f/S,3))
