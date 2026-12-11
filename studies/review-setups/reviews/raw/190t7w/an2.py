import json, numpy as np
R=json.load(open('pilot.json'))
for c in ['indep','corr','anti']:
  for l in (0.0,0.01):
    nm=np.array([x['norms'] for x in R if x['c']==c and x['l']==l])
    print(c,l,'min norm quantiles',np.round(np.quantile(nm.min(1),[.1,.5,.9]),2),'median norm',np.round(np.median(nm),2),'frac in (0.05,0.2)',np.mean((nm>.05)&(nm<.2)).round(3))
# indep: CI half-width needed; n seeds for +-0.15 equivalence
sd=0.52
for n in (30,100,200,300): print(n,'97.5% half-width',round(2.24*sd/np.sqrt(n),3))
# ceiling: three pairs at 120 deg
print('ceiling D if 3 clusters at 120deg:',1-(-0.5))
# test planted bug
import sys; sys.path.insert(0,'/tmp/rv_190t7w/rvsjr'); import harness as h
ang=np.array([0,0.2,2.1,2.3,4.2,4.4]);W=np.vstack([np.cos(ang),np.sin(ang)])
print(h.placement_statistic(W), h.placement_statistic(W,co_pairs=[(0,2),(1,4),(3,5)]))
