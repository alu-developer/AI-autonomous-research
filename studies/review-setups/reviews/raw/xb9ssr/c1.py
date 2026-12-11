import sys; sys.path.insert(0,'/tmp/rv_xb9ssr/ulbbl')
import numpy as np, harness as h
# 1. gradient at x=0 and grad_is start point
for fam in "DL":
    m=h.MLPModel(fam,1000)
    d,g=m.d_and_grad(np.zeros(16)); print(fam,"d(0)",d,"|grad d(0)|",np.linalg.norm(g))
    # replicate Adam and report final x norm
    x=np.zeros(16);mom=np.zeros(16);vel=np.zeros(16);delta=0
    for t in range(1,101):
        dd,gg=m.d_and_grad(x);grad=h.sigmoid(-(dd-delta))*gg-x
        mom=.9*mom+.1*grad;vel=.999*vel+.001*grad**2
        x=x+.1*(mom/(1-.9**t))/(np.sqrt(vel/(1-.999**t))+1e-8)
    print(fam,"|x*| after 100 Adam steps",np.linalg.norm(x))
