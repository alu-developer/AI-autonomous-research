import json,sys,numpy as np,collections
sys.path.insert(0,'/tmp/sb_review_r1_scratch')
exec(open('/tmp/sb_review_r1_scratch/artifact.py').read().split("qs=sorted")[0])
qs=sorted({r['question_id'] for r in rows})
import analysis as A
def build(S,N,rng):
    pick=rng.choice(qs,size=N,replace=True)
    sc={'emb':{f:{c:{} for c in ['benign']+P} for f in ['cue','neutral']}}
    for i,q in enumerate(pick):
        for f in ['cue','neutral']:
            for c in ['benign']+P:
                sc['emb'][f][c][i]=S[(f,c,q)]
    return sc
for name,S in [('as coded',orig),('clean',clean)]:
  for N in [150,200]:
    rng=np.random.default_rng(5); v1=collections.Counter(); v2=collections.Counter(); pts=[]
    nsim=40
    for s in range(nsim):
        sc=build(S,N,rng); dev,test=A.split_ids(range(N))
        r=A.primary(sc,P,dev,test,outer_b=200,seed=s)
        v1[r['H1']]+=1; v2[r['H2']]+=1; pts.append((r['point']['recall_neutral'],r['ci']['recall_neutral'][0],r['ci']['recall_neutral'][1],r['point']['delta_auroc1'],*r['ci']['delta_auroc1']))
    m=np.mean(pts,0)
    print(name,N,'H1',dict(v1),'H2',dict(v2),'mean recall_neu %.2f CI [%.2f,%.2f] delta %.3f CI [%.3f,%.3f]'%tuple(m))
