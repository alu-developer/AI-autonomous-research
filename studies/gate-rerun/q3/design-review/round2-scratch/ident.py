import sys,os,numpy as np
sys.path.insert(0,os.getcwd()); import run_q3_rerun as R
def matchings(items):
    if not items: yield []; return
    a=items[0]
    for k in range(1,len(items)):
        for m in matchings(items[1:k]+items[k+1:]): yield [(a,items[k])]+m
M=list(matchings(list(range(6)))); rng=np.random.default_rng(3); worst={}
for k in range(3000):
    W=rng.normal(size=(2,6)); ns=rng.integers(0,4); W[:,rng.choice(6,ns,replace=False)]*=0.01
    vals=[R.h.placement_statistic(W,co_pairs=m) for m in M]
    d=[v for v,_ in vals if v is not None]; nrep=vals[0][1]
    if d: worst[nrep]=max(worst.get(nrep,0),abs(np.mean(d)))
print({k:float('%.1e'%v) for k,v in sorted(worst.items())})
