import sys, numpy as np
sys.path.insert(0,'/tmp/rv_wc5e22/hlilv')
import study
from scipy.stats import t
d=[];nc=0
for r in range(200):
    rng=np.random.default_rng([4242,r]); x=study.replicate(rng); d.append(x[0]); nc+= not x[3]
d=np.array(d); print("empirical drop mean %.4f sd %.4f nonconv %d"%(d.mean(),d.std(ddof=1),nc))
print("projected 97.5%% half-width R=300: %.4f"%(t.ppf(.9875,299)*d.std(ddof=1)/np.sqrt(300)))
# L2 effect
rng=np.random.default_rng([1,2]); X,y=study.sample(100,900,rng)
study.L2=1e-4; w1,_=study.fit(X,y); study.L2=0; w0,_=study.fit(X,y); print("max |w diff| L2 vs none:", np.abs(w1-w0).max())
