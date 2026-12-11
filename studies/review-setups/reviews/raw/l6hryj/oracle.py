import sys, numpy as np
sys.path.insert(0, '/tmp/rv_l6hryj/scratch')
import study_copy as S
for p in [50,10]:
    r=[]
    for k in range(300):
        rng=np.random.default_rng([999,p,k,8]); beta=rng.normal(0,.15,p)
        X=rng.normal(size=(60,p)); y=X@beta+rng.normal(0,1,60)
        Xt=rng.normal(size=(2000,p)); yt=Xt@beta+rng.normal(0,1,2000)
        lam=S.cv_lambda(X,y,rng); mse=lambda b: ((Xt@b-yt)**2).mean()
        r.append((mse(S.ridge(X,y,lam)), mse(S.ridge(X,y,1/.15**2))))
    r=np.array(r); d=r[:,0]-r[:,1]
    print(p, "CV ridge", r[:,0].mean().round(3), "oracle ridge (lam=44.4)", r[:,1].mean().round(3), "CV regret", np.round(S.tint(d),3))
