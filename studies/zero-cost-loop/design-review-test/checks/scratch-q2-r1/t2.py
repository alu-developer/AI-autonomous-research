import sys, numpy as np
sys.path.insert(0,'/home/user/review-packets/q2'); import harness as h
X=h.X_ALL
for ft in ["AND","MAJ","XOR3","MIX"]:
    res=[]
    for seed in range(1100,1106):
        rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed)
        G=net.grad(X); GX=G*X
        s1=np.abs(GX.mean(0)); s2=np.abs(GX[::-1].mean(0)); s3=np.abs(np.array([np.sum(np.sort(GX[:,i])) for i in range(10)])/1024)
        mg=np.abs(G.mean(0))
        res.append((acc, np.abs(net.b1).max(), abs(net.b2), s1.max()/np.abs(GX).mean(0).max(), h.auroc(s1,rel), h.auroc(s2,rel), h.auroc(s3,rel), h.auroc(mg,rel)))
    print(ft)
    for r in res: print("  acc %.2f max|b1| %.2e |b2| %.2e max gxi_signed/gxi_abs %.1e | AUROC gxi_signed: as-coded %.3f reversed-sum %.3f sorted-sum %.3f | meangrad %.3f"%r)
