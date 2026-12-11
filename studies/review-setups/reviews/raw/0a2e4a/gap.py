import numpy as np
t=np.linspace(0,np.pi,4001)
A=np.c_[np.cos(t),np.sin(t)]; B=np.c_[1-np.cos(t),0.5-np.sin(t)]
d=np.sqrt(((A[:,None]-B[None])**2).sum(-1)); print("min gap between noiseless moons", d.min())
from scipy.stats import norm
for s in [0.05,0.1,0.2,0.3]: print(s, "P(point crosses midline at gap/2, 1D approx)", norm.sf(d.min()/2/s))
