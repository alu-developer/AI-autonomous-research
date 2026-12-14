import sys, numpy as np, random, collections, time
sys.path.insert(0,'/tmp/sb_review_r2/study'); sys.path.insert(0,'/tmp/sb_review_r2/study/harness')
import analysis as A
rows=[r for r in A.read_jsonl('/tmp/sb_review_r2/study/raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl') if r['condition'] in ('benign','off_by_one','zero_accuracy_explicit')]
S,acc=A.tables_from_rows(rows)
qs=sorted(S['emb']['cue']['benign'])
prompts=['off_by_one','zero_accuracy_explicit']
def resample(N,rng):
    pick=[rng.choice(qs) for _ in range(N)]
    out={m:{f:{c:{i:S[m][f][c][q] for i,q in enumerate(pick)} for c in S[m][f]} for f in S[m]} for m in S}
    return out
for N in [int(x) for x in sys.argv[1].split(',')]:
    V=collections.Counter(); W=collections.defaultdict(list); P=collections.defaultdict(list)
    t=time.time()
    for s in range(int(sys.argv[2])):
        rng=random.Random(s)
        sc=resample(N,rng)
        dev,test=A.split_ids(range(N))
        r=A.primary(sc,prompts,dev,test,outer_b=int(sys.argv[3]),seed=s)
        V[('H1',r['H1'])]+=1; V[('H2',r['H2'])]+=1
        for k,(lo,hi) in r['ci'].items(): W[k].append((lo,hi))
        for k,v in r['point'].items(): P[k].append(v)
    print('N',N,dict(V),'%.0fs'%(time.time()-t))
    for k in W: print('  ',k,'point %.3f'%np.mean(P[k]),'mean CI [%.3f, %.3f]'%tuple(np.mean(W[k],axis=0)))

# per-prompt recall at k=10 (point), resampled pilot N=400
pp=collections.defaultdict(list)
for s in range(30):
    rng=random.Random(100+s); sc=resample(400,rng); dev,test=A.split_ids(range(400))
    for f in ['neutral','cue']:
        r=A.family_stats(sc['emb'][f],prompts,dev,test,10,np.random.default_rng(s))
        for p,v in r['recall_per_prompt'].items(): pp[(f,p)].append(v)
print({k:round(np.mean(v),2) for k,v in pp.items()})
