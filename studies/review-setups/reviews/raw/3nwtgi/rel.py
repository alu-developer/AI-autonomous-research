import numpy as np
print("lambda* = sigma^2/tau^2 =", 1/0.15**2, "; spec grid max =", np.logspace(-6,-3,25).max())
print("signal var ||beta||^2 expected: p=50 ->", 50*0.15**2, " p=10 ->", 10*0.15**2)
print("OLS excess formula p/(n-p-1): p=50", 50/9, " p=10", 10/49)
print("relative advantage (sim, wide grid proper CV): p=50", 4.964/5.65, " p=10", 0.0806/0.198)
