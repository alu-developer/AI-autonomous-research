import sys,numpy as np
sys.path.insert(0,'/tmp/rv_kamn8o/hgvjq')
import study
for nz in (0.0,0.1,0.3):
    study.NOISE=nz
    o=np.array([study.replicate(np.random.default_rng([777,r,9])) for r in range(30)])
    print(nz,o.mean(0).round(4))
