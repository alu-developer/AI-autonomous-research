import numpy as np
rng=np.random.default_rng(11); S=20000
F=[0.95]*6; N=[0.85]*4; R=[0.6,0.85,0.8,0.4,0.85]; hi=np.array(F+N+R); lo=hi*0.6
def draw(p,src=None,c=0.0):
    x=rng.random(len(p))<p
    if src is not None: m=rng.random(len(p))<c; x=np.where(m,src,x)
    return x
for name,p in [("high-recall",hi),("mid (x0.8)",hi*0.8),("author forecast (x0.6)",lo)]:
    c=dict(flag=0,masked_d1=0,masked_d5=0,d1_none=0)
    for _ in range(S):
        A=draw(p);B=draw(p,A,.5);O=draw(p,A,.25);Sf=draw(p,A,.5)
        n=15; sing=[x.sum() for x in (A,B,O,Sf)]
        flag=all(s>=n-1 for s in sing)
        fp=(A|B).sum(); fo=((A|O).sum()+(B|O).sum())/2; d=fo-fp
        c['flag']+=flag
        # D1 cannot reach |d|>=2 because both pair totals >=14 (difference bounded by 1), yet flag off
        if not flag and fp>=14 and fo>=14: c['masked_d1']+=1
        if abs(d)<2: c['d1_none']+=1
        smean=(A.sum()+B.sum())/2
        if not flag and smean>=13.5: c['masked_d5']+=1   # pair - single <= 1.5, D5 '<2' forced
    print(name,"single exp",round(p.sum(),1),{k:round(v/S,3) for k,v in c.items()})
