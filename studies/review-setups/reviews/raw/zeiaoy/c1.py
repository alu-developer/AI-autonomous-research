import sys; sys.path.insert(0,'/tmp/rv_zeiaoy/fvtfy'); import numpy as np, harness as h, time
for fam in "DL":
    m=h.MLPModel(fam,1000)
    d,g=m.d_and_grad(np.zeros(16)); print(fam,"d(0)=",round(d,3),"|grad d(0)|=",np.linalg.norm(g))
# time a forward pass
m=h.MLPModel("D",1000); X=np.random.default_rng(0).standard_normal((1<<20,16)).astype(np.float32)
t=time.time(); m.d(X); print("1M f32 pass s",time.time()-t)
