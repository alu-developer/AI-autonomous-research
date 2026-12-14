# Independent recompute from spec text (v2/v2.1): percentile bootstrap over seeds, 10,000 resamples, 99.17% two-sided (tails 0.025/3/2)
import json, numpy as np
recs=[json.loads(l) for l in open('/tmp/ra/w8nd/packet/studies/gate-rerun/q3/results/q3_rerun.jsonl')]
recs=[r for r in recs if not r['error'] and r['D'] is not None]
a=0.025/3; lo,hi=a/2,1-a/2
B=10000
def cell(c,l,key='D',sub=None):
    return np.array([ (r[key] if sub is None else sub(r)) for r in recs if r['cond']==c and r['lam']==l])
def boot_mean(v,rng):
    return v[rng.integers(0,len(v),(B,len(v)))].mean(1)
def ci(v,rng): b=boot_mean(v,rng); return v.mean(), np.quantile(b,lo), np.quantile(b,hi)
def cid(x,y,rng): b=boot_mean(x,rng)-boot_mean(y,rng); return x.mean()-y.mean(), np.quantile(b,lo), np.quantile(b,hi)
pairs=[(0,1),(2,3),(4,5)]; allp=[(i,j) for i in range(6) for j in range(i+1,6)]
def comps(r):
    W=np.array(r['W']); n=np.linalg.norm(W,axis=0); rep=n>0.1; U=W/n
    C=U.T@U
    co=[C[i,j] for i,j in pairs if rep[i] and rep[j]]; ot=[C[i,j] for i,j in allp if (i,j) not in pairs and rep[i] and rep[j]]
    return np.mean(co), np.mean(ot), min(co)>=0.999, all(rep)
for seedname,seed in [('own seed 7',7),('spec seed 20261214',20261214),('own seed 99',99)]:
    rng=np.random.default_rng(seed)
    print('==',seedname)
    res={}
    for c in ['indep','corr','anti']:
        for l in [0.0,0.01]:
            res[(c,l)]=ci(cell(c,l),rng); print(c,l,np.round(res[(c,l)],4))
    h2=cid(cell('corr',0.01),cell('corr',0.0),rng); print('H2 diff',np.round(h2,4))
    H1='supported' if res[('corr',0.0)][1]>0 else 'opp' if res[('corr',0.0)][2]<0 else 'inc'
    H2='supported' if h2[1]>0 else 'opp' if h2[2]<0 else 'inc'
    H3b='negative' if res[('anti',0.0)][2]<0 else 'positive' if res[('anti',0.0)][1]>0 else 'inc'
    i0=res[('indep',0.0)]
    print('H1',H1,'H2',H2,'H3b',H3b,'H3a contains0',i0[1]<=0<=i0[2],'band', 'null' if (i0[1]>-0.15 and i0[2]<0.15) else 'x')
    co0=np.array([comps(r)[0] for r in recs if r['cond']=='corr' and r['lam']==0.0]); co1=np.array([comps(r)[0] for r in recs if r['cond']=='corr' and r['lam']==0.01])
    ot0=np.array([comps(r)[1] for r in recs if r['cond']=='corr' and r['lam']==0.0]); ot1=np.array([comps(r)[1] for r in recs if r['cond']=='corr' and r['lam']==0.01])
    dco=cid(co1,co0,rng); dot=cid(ot1,ot0,rng); print('dco',np.round(dco,4),'dot',np.round(dot,4), 'merging' if dco[1]>0 and -0.1<=dot[1] and dot[2]<=0.1 else 'not')
    s0=np.array([r['D'] for r in recs if r['cond']=='corr' and r['lam']==0.0 and r['n_represented']==6]); s1=np.array([r['D'] for r in recs if r['cond']=='corr' and r['lam']==0.01 and r['n_represented']==6])
    print('6feat n',len(s0),len(s1),'H1',np.round(ci(s0,rng),4),'H2',np.round(cid(s1,s0,rng),4))
print('components')
for c in ['indep','corr','anti']:
    for l in [0.0,0.01]:
        x=[comps(r) for r in recs if r['cond']==c and r['lam']==l]
        print(c,l,np.round(np.mean([t[0] for t in x]),4),np.round(np.mean([t[1] for t in x]),4),np.mean([t[2] for t in x]),'all6rep',np.mean([t[3] for t in x]))
# t-interval cross-check
from scipy import stats
for c,l in [('corr',0.0),('anti',0.0),('indep',0.0)]:
    v=cell(c,l); print('t',c,l,stats.t.interval(1-a,len(v)-1,v.mean(),stats.sem(v)))
x,y=cell('corr',0.01),cell('corr',0.0); print('welch H2', x.mean()-y.mean(), stats.ttest_ind(x,y,equal_var=False))
