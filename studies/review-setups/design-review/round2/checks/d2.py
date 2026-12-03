import numpy as np
rng=np.random.default_rng(3); S=20000
base=np.array([0.95]*6+[0.85]*4+[0.6,0.85,0.8,0.4,0.85])
for world,p in (("high",base),("author-forecast",base*0.6)):
  for name,ps in (("null",p),("SELF -0.2 everywhere",np.clip(p-0.2,0,1))):
    fewer=more=0
    for _ in range(S):
      A=(rng.random(15)<p).sum();B=(rng.random(15)<p).sum();Sf=(rng.random(15)<ps).sum()
      d=(A+B)/2-Sf; fewer+=d>=2; more+=d<=-2
    print(world,name,"P(SELF fewer)",round(fewer/S,3),"P(SELF more)",round(more/S,3))
