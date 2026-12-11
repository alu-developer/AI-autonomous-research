import sys, numpy as np, json
sys.path.insert(0,'/tmp/rv_190t7w/rvsjr')
import harness as h
from multiprocessing import Pool
def job(a):
    c,l,s=a
    W,b,loss=h.train(c,l,s)
    D,n=h.placement_statistic(W)
    return dict(c=c,l=l,s=s,D=D,n=n,loss=loss,norms=np.linalg.norm(W,axis=0).tolist(),W=W.tolist())
if __name__=="__main__":
    jobs=[(c,l,s) for c in h.CONDS for l in (0.0,0.01) for s in range(1000,1030)]
    with Pool(4) as p: R=p.map(job,jobs)
    json.dump(R,open('pilot.json','w'))
