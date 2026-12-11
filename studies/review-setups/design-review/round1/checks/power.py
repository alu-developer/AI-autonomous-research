import numpy as np
rng=np.random.default_rng(1)
S=20000
def run(pF,pO,pS,copy=0.0):
    # pF,pO,pS arrays of length 11 (per-instance catch prob); copy: prob FRESH-B copies FRESH-A's outcome (same-model correlation)
    out={"D1other":0,"D1fresh":0,"D1none":0,"D2ban":0,"FRpair_ceil":0}
    for _ in range(S):
        A=rng.random(11)<pF; B=rng.random(11)<pF
        c=rng.random(11)<copy; B=np.where(c,A,B)
        O=rng.random(11)<pO; Sf=rng.random(11)<pS
        fp=(A|B).sum(); fo=((A|O).sum()+(B|O).sum())/2
        d1=fo-fp
        if d1>=2: out["D1other"]+=1
        elif d1<=-2: out["D1fresh"]+=1
        else: out["D1none"]+=1
        if (A.sum()+B.sum())/2-Sf.sum()>=2: out["D2ban"]+=1
        if fp>=10: out["FRpair_ceil"]+=1
    return {k:round(v/S,3) for k,v in out.items()}
planted=np.full(6,0.9)
real=np.array([0.4,0.5,0.7,0.5,0.6])
base=np.r_[planted,real]
print("null, all arms equal, indep:",run(base,base,base))
print("null, FRESH-B copies A 50%:",run(base,base,base,copy=0.5))
print("SELF 0.2 lower on every instance:",run(base,base,np.clip(base-0.2,0,1)))
print("SELF 0.3 lower on real only:",run(base,base,np.r_[planted,real-0.3]))
print("OTHER diverse: FRESH B copies A 70%, OTHER indep same p:",run(base,base,base,copy=0.7))
print("OTHER +0.2 on real, copy 0.5:",run(base,np.r_[planted,real+0.2],base,copy=0.5))
print("--- planted at ceiling (1.0)")
b1=np.r_[np.ones(6),real]
print("null:",run(b1,b1,b1))
print("SELF -0.3 on real:",run(b1,b1,np.r_[np.ones(6),real-0.3]))
print("OTHER +0.2 on real, copy .5:",run(b1,np.r_[np.ones(6),real+0.2],b1,copy=0.5))
