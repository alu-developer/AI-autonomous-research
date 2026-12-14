import sys, numpy as np, random, collections
sys.path.insert(0,'/tmp/sb_review_r2_scratch')
exec(open('/tmp/sb_review_r2_scratch/power.py').read().split("for N in")[0])
for p in prompts:
    V=collections.Counter(); W=collections.defaultdict(list)
    for s in range(30):
        sc=resample(400,random.Random(s)); dev,test=A.split_ids(range(400))
        r=A.primary(sc,[p],dev,test,outer_b=200,seed=s)
        V[('H1',r['H1'])]+=1; V[('H2',r['H2'])]+=1
        for k,(lo,hi) in r['ci'].items(): W[k].append((lo,hi))
    print(p,dict(V)); 
    for k in W: print('  ',k,'mean CI [%.3f, %.3f]'%tuple(np.mean(W[k],axis=0)))
