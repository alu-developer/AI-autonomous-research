import json, numpy as np
R=json.load(open('pilot.json'))
rng=np.random.default_rng(0)
for c in ['indep','corr','anti']:
  for l in (0.0,0.01):
    r=[x for x in R if x['c']==c and x['l']==l]
    D=np.array([x['D'] for x in r if x['D'] is not None]); n=np.array([x['n'] for x in r])
    b=[D[rng.integers(0,len(D),len(D))].mean() for _ in range(5000)]
    print(c,l,'nused',len(D),'D mean %.3f sd %.3f CI [%.3f,%.3f]'%(D.mean(),D.std(),*np.quantile(b,[.0125,.9875])),'nrep mean %.2f'%n.mean(),'loss %.4f'%np.mean([x['loss'] for x in r]), 'excl',sum(x['D'] is None for x in r))
# angular structure in corr: pair cosines
for c in ['corr','anti']:
  r=[x for x in R if x['c']==c and x['l']==0.0]
  cs=[]
  for x in r:
    W=np.array(x['W']);nm=np.linalg.norm(W,axis=0)
    for i,j in [(0,1),(2,3),(4,5)]:
      if nm[i]>.1 and nm[j]>.1: cs.append(W[:,i]@W[:,j]/nm[i]/nm[j])
  print(c,'pair cos quantiles',np.round(np.quantile(cs,[.1,.25,.5,.75,.9]),2))
