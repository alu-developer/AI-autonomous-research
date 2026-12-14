import json, sys, os, numpy as np, itertools, collections
sys.path.insert(0, os.getcwd())
import analysis_q3_rerun as A
import run_q3_rerun as R
recs=[json.loads(l) for l in open('/tmp/rv2/hb3x/scratch/fresh.jsonl')]
cells={(c,l):np.array([r['D'] for r in recs if r['cond']==c and r['lam']==l]) for c in ("indep","corr","anti") for l in (0.0,0.01)}
rng=np.random.default_rng(5)
def sim(world,n=100,nind=600):
    data=[]
    for (c,l),v in cells.items():
        m=nind if (c,l)==("indep",0.0) else n
        x=rng.choice(v,m)
        if world=="H1null" and (c,l)==("corr",0.0): x=x-v.mean()
        if world=="H2null" and (c,l)==("corr",0.01): x=x-v.mean()+cells[("corr",0.0)].mean()
        if world=="H3bnull" and (c,l)==("anti",0.0): x=x-v.mean()
        if world.startswith("bias") and (c,l)==("indep",0.0): x=x-v.mean()+float(world[4:])
        data+=[{"cond":c,"lam":l,"D":float(d)} for d in x]
    return data
for w in ["H1null","H2null","H3bnull","bias0","bias0.05","bias0.08","bias0.1","bias0.15","bias0.2"]:
    cnt=collections.defaultdict(collections.Counter)
    for k in range(200):
        v=A.verdicts(sim(w),boot=2000,seed=k)
        for h,x in v.items(): cnt[h][x]+=1
    key={"H1null":"H1","H2null":"H2","H3bnull":"H3b"}.get(w,"H3a_check")
    print(w,key,dict(cnt[key]))
