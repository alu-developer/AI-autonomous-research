import sys,json; sys.path.insert(0,'/tmp/rv_zeiaoy/fvtfy'); import numpy as np, harness as h
R=[json.loads(l) for l in open('results/D.jsonl')]; r=[r for r in R if r['seed']==1001 and r['p']<1e-4][0]
m=h.MLPModel('D',1001); delta=r['delta']; print('p',r['p'])
for rep in range(3):
    rng=np.random.default_rng(rep); mm=np.zeros(16); s=np.ones(16); n=4096
    for k in range(4):
        X=mm+s*rng.standard_normal((n,16)); logw=-0.5*(X**2).sum(1)+0.5*(((X-mm)/s)**2).sum(1)+np.log(s).sum()
        f=h.sigmoid(m.d(X)-delta); v=f*np.exp(logw); om=v/v.sum()
        ess=1/(om**2).sum()
        print(f' rep{rep} round{k}: est {v.mean():.2e}  ESS {ess:.1f}  mean s {s.mean():.3f} |m| {np.linalg.norm(mm):.2f}')
        mn=om@X; sn=np.sqrt(om@(X-mn)**2+1e-3); mm=.7*mn+.3*mm; s=.7*sn+.3*s
