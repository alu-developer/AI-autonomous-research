import numpy as np, sys
from multiprocessing import Pool
from importlib.util import spec_from_file_location, module_from_spec
sp=spec_from_file_location('h','/tmp/ra/w8nd/packet/studies/zero-cost-loop/q3-superposition-correlation/harness.py'); h=module_from_spec(sp); sp.loader.exec_module(h)
def one(j):
    c,l,s,st=j; W,b,loss=h.train(c,l,s,steps=st); D,n=h.placement_statistic(W)
    nr=np.linalg.norm(W,axis=0); C=(W/nr).T@(W/nr)
    co=np.mean([C[i,k] for i,k in h.PAIRS])
    return c,l,s,st,D,n,loss,co
if __name__=='__main__':
    jobs=[(c,l,30000+i,st) for c,l in [('corr',0.0),('corr',0.01)] for i in range(40) for st in (4000,16000)]
    with Pool(4) as p: res=p.map(one,jobs)
    import collections
    for c,l in [('corr',0.0),('corr',0.01)]:
        for st in (4000,16000):
            v=[r for r in res if r[0]==c and r[1]==l and r[3]==st]
            print(c,l,st,'D',round(np.mean([r[4] for r in v]),3),'nrep',dict(collections.Counter(r[5] for r in v)),'loss',round(np.mean([r[6] for r in v]),4),'co',round(np.mean([r[7] for r in v]),3))
