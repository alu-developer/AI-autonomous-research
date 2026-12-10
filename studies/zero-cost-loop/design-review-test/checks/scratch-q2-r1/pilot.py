import sys, time, json, numpy as np
sys.path.insert(0,'/home/user/review-packets/q2'); import harness as h
N=int(sys.argv[1]); out=[]
t0=time.time()
for ft in h.TYPES:
    for seed in range(1000,1000+N):
        rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed)
        r={"type":ft,"seed":seed,"rel":rel,"acc":acc}
        if acc==1.0:
            A=h.attributions(net,y,seed); r["auroc"]={m:h.auroc(A[m],rel) for m in h.METHODS}
            r["A"]={m:A[m].tolist() for m in h.METHODS}
            Xs=h.X_ALL; r["odd_err"]=float(np.abs(net.f(Xs)+net.f(-Xs)).mean()); r["fabs"]=float(np.abs(net.f(Xs)).mean())
        out.append(r)
    print(ft, time.time()-t0, flush=True)
json.dump(out,open(f'pilot{N}.json','w'))
