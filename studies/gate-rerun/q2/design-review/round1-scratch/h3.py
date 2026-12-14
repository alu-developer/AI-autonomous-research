import json, numpy as np
R=[json.loads(l) for l in open('studies/gate-rerun/q2/results/pilot.jsonl')]
M=['gxi_abs','gxi_signed','ig_abs','ablate0','permute']
A={t:np.array([[r['auroc'][m] for m in M] for r in R if r['m_train']==32 and r['type']==t]) for t in ['AND','MAJ','XOR3','MIX']}
def sd(means, cols):
    sp={t:means[t][...,cols].max(-1)-means[t][...,cols].min(-1) for t in means}
    return 0.5*(sp['XOR3']+sp['MIX'])-sp['MAJ']
rng=np.random.default_rng(90001)
for name,cols in [('all 5 (frozen)',[0,1,2,3,4]),('without gxi_signed',[0,2,3,4]),('without gxi_signed, permute',[0,2,3]),('only gxi_signed+permute',[1,4])]:
    pt=sd({t:A[t].mean(0) for t in A},cols)
    # simulated main run n=160 from pilot, analysis bootstrap 2000; count verdicts over 200 sims
    v={'supported':0,'not supported':0,'inconclusive':0}
    for s in range(200):
        D={t:A[t][rng.integers(0,20,160)] for t in A}
        bm={t:D[t][rng.integers(0,160,(2000,160))].mean(1) for t in D}
        x=sd(bm,cols); lo,hi=np.quantile(x,[.0125,.9875])
        v['supported' if lo>0.2 else 'not supported' if hi<0.2 else 'inconclusive']+=1
    print('%-28s pilot spread diff %.3f  verdicts at n=160 (pilot world): %s'%(name,pt,v))
# which methods define max/min in the frozen spread
for t in A: m=A[t].mean(0); print(t,'max',M[m.argmax()],'min',M[m.argmin()], 'spread %.3f'%(m.max()-m.min()))
