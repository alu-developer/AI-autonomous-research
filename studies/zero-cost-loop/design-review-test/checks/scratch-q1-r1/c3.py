import sys; sys.path.insert(0,'/home/user/review-packets/q1'); import numpy as np, harness as h
def mom(d):
    mu,sd=d.mean(),d.std(); z=(d-mu)/sd; return mu,sd,(z**3).mean(),(z**4).mean()-3
rng=np.random.default_rng(1)
X=rng.standard_normal((1<<20,16))
for leak,lab in ((0.95,"L as frozen"),(1.0,"exactly linear")):
    out=[]
    for s in range(1000,1008):
        m=h.MLPModel("L",s); m.leak=leak; out.append(mom(m.d(X))[2:])
    a=np.array(out); print(lab,"skew range",a[:,0].min().round(2),a[:,0].max().round(2),"exkurt range",a[:,1].min().round(2),a[:,1].max().round(2))
out=[]
for s in range(1000,1008):
    m=h.MLPModel("D",s); out.append(mom(m.d(X))[2:])
a=np.array(out); print("D skew range",a[:,0].min().round(2),a[:,0].max().round(2),"exkurt",a[:,1].min().round(2),a[:,1].max().round(2))
# delta saturation: p at delta=60 vs 3e-6, using 2^22 samples per model
sat={"D":0,"L":0}
for fam in "DL":
    for s in range(1000,1016):
        m=h.MLPModel(fam,s); hist,pc=h.ground_truth_hist(m,n_log2=22,chunks=8,seed=s)
        p60=h.p_from_hist(hist,pc,60.0)[0]
        if p60>3e-6: sat[fam]+=1
        print(fam,s,"p(delta=60)=%.2e"%p60, end="; ")
    print()
print("models whose smallest target 3e-6 is unreachable (p at delta=60 > 3e-6), of 16:",sat)
# const baseline score for rare targets by design
r=np.random.default_rng(0); lp=r.uniform(np.log10(3e-6),-3,(24,6))
sc=[]
for i in range(24):
    c=np.delete(lp,i,0).mean()
    for v in lp[i]:
        if v<-4: sc.append(abs(c-v))
print("const score (rare) by design: mean %.3f, n rare targets %d"%(np.mean(sc),len(sc)))
