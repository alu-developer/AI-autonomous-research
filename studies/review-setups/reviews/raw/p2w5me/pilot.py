import sys, json, numpy as np, time
sys.path.insert(0,'/tmp/rv_p2w5me/vdsvf')
import harness as h
from multiprocessing import Pool
def run(a):
    ft,seed=a
    rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed)
    r={'t':ft,'seed':seed,'acc':acc}
    if acc==1.0:
        A=h.attributions(net,y,seed); r['au']={m:h.auroc(A[m],rel) for m in h.METHODS}
        r['A']={m:[float(v) for v in A[m]] for m in ['permute','gxi_signed']};r['rel']=rel
    return r
if __name__=='__main__':
    t=time.time()
    jobs=[(ft,s) for ft in h.TYPES for s in range(1000,1012)]
    with Pool(4) as p: R=p.map(run,jobs)
    json.dump(R,open('pilot.json','w'))
    print(time.time()-t)
    for ft in h.TYPES:
        rs=[r for r in R if r['t']==ft]; ok=[r for r in rs if 'au' in r]
        print(ft,'excl',len(rs)-len(ok),[r['acc'] for r in rs if 'au' not in r])
        print({m:round(np.mean([r['au'][m] for r in ok]),3) for m in h.METHODS}, {m:round(np.std([r['au'][m] for r in ok]),3) for m in h.METHODS})
