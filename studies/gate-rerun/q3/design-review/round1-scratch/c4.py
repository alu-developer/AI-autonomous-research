# per-model identity: average of D over all 15 pairings of 6 features is 0 (checked on every pilot model)
import json, numpy as np, sys
sys.path.insert(0,'/tmp/rv/kq7m/scratch')
exec(open('/tmp/rv/kq7m/scratch/c1.py').read().split("for c in")[0])
mx=0
for r in recs:
    vals=[D(r["W"],m)[0] for m in M]; vals=[v for v in vals if v is not None]
    mx=max(mx,abs(np.mean(vals)))
print("max |mean over 15 pairings of D| across 180 pilot models:",mx)
# random W with all 6 represented and with 5 represented
rng=np.random.default_rng(0); mx=0
for _ in range(2000):
    W=rng.normal(size=(2,6)); 
    if rng.random()<.5: W[:,rng.integers(6)]*=0.01
    vals=[D(W,m)[0] for m in M]; vals=[v for v in vals if v is not None]; mx=max(mx,abs(np.mean(vals)))
print("max over 2000 random W:",mx)
