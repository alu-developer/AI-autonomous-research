import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, harness as h
h.MASTER_SEED = 777
for steps in [300, 1000, 6000]:
    for ft in ["MAJ","XOR3"]:
        au=[]; acc_ok=0; ga=[]; gs=[]
        for seed in range(2000,2020):
            rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed,steps=steps)
            if acc<1: continue
            acc_ok+=1; A=h.attributions(net,y,seed); au.append(h.auroc(A["gxi_signed"],rel))
            ga.append(np.mean(A["gxi_abs"][rel])); gs.append(np.mean(A["gxi_signed"][rel]))
        print(f"steps {steps} {ft}: ok {acc_ok}/20 gxi_signed AUROC mean {np.mean(au):.3f}; relevant-bit gxi_abs {np.median(ga):.2e} gxi_signed {np.median(gs):.2e}")
