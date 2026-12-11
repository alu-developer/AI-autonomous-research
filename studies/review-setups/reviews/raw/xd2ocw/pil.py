import sys; sys.path.insert(0,'/tmp/rv_xd2ocw/mrtnx')
import numpy as np, harness as h, time
from scipy import stats
res={}
for fam in "DL":
  for seed in range(1001,1007):
    m=h.MLPModel(fam,seed)
    hist,pc=h.ground_truth_hist(m,n_log2=23,chunks=8,seed=seed)
    tot=hist.sum(0); c=h.BIN_LO+(np.arange(h.NBIN)+.5)*0.02
    mean=(tot*c).sum()/tot.sum(); sd=np.sqrt((tot*(c-mean)**2).sum()/tot.sum())
    sk=(tot*(c-mean)**3).sum()/tot.sum()/sd**3; ku=(tot*(c-mean)**4).sum()/tot.sum()/sd**4-3
    # upper tail vs gaussian: p(d>mean+4sd) 
    cdf=np.cumsum(tot)/tot.sum()
    tail=lambda k: 1-np.interp(mean+k*sd,c,cdf)
    print(fam,seed,'mean %.1f sd %.1f skew %.2f exkurt %.2f'%(mean,sd,sk,ku),'tail 3sd %.2e (gauss %.2e) 4sd %.1e (gauss %.1e)'%(tail(3),stats.norm.sf(3),tail(4),stats.norm.sf(4)),flush=True)
    rng=np.random.default_rng(seed)
    for lp in (-5.0,-4.5,-4.0):
      d=h.delta_for_p(hist,pc,10**lp); p,se=h.p_from_hist(hist,pc,d)
      row={}
      for n,fn in h.ESTIMATORS.items():
        row[n]=np.median([abs(np.log10(max(fn(m,d,2**14,np.random.default_rng([seed,r])),1e-12)/p)) for r in range(10)])
      print('   lp',lp,'delta %.1f relse %.3f'%(d,se/p),{k:round(v,2) for k,v in row.items()},flush=True)
