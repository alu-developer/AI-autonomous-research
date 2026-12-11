import numpy as np
from scipy import stats
B=999
def cov(n, reps, sigma, seed):
    rng=np.random.default_rng(seed); tm=np.exp(sigma**2/2)
    hit=lo_miss=hi_miss=0  # lo_miss: interval entirely below true mean
    for _ in range(reps):
        x=rng.lognormal(0,sigma,n); m=x[rng.integers(0,n,(B,n))].mean(1)
        lo,hi=np.quantile(m,0.025),np.quantile(m,0.975)
        if hi<tm: lo_miss+=1
        elif lo>tm: hi_miss+=1
        else: hit+=1
    return hit/reps, lo_miss/reps, hi_miss/reps
print("n=15 s=1", cov(15,6000,1.0,[909,15,3]))
print("n=200 s=1", cov(200,20000,1.0,[909,200,3]))
print("n=200 s=1.5", cov(200,3000,1.5,[909,201,3]))
# exact binomial power of frozen rules at R=6000
R=6000; k=np.arange(R+1)
lo=stats.beta.ppf(0.005,k,R-k+1); hi=stats.beta.ppf(0.995,k+1,R-k)
lo[0]=0; hi[-1]=1
supH2=lo>0.91; supH1=hi<0.93
print("min k for H2 supported", k[supH2].min(), k[supH2].min()/R, "max k H2 not supp", k[hi<0.91].max()/R, "max k H1 supp", k[supH1].max()/R)
for p in [0.915,0.918,0.92,0.925,0.926,0.928,0.929,0.93]:
    pm=stats.binom.pmf(k,R,p); print(p, "P(H2 sup)=%.3f P(H1rule sup)=%.3f"%(pm[supH2].sum(), pm[supH1].sum()))
print("CP99 halfwidth at .93:", (stats.beta.ppf(0.995,5581,420)-stats.beta.ppf(0.005,5580,421))/2)
