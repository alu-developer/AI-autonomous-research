import numpy as np, harness as h, sys
for ft in ("MAJ","XOR3"):
  for seed in (1000,1001,1002):
    rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed); A=h.attributions(net,y,seed)
    print(ft,seed,repr(float(net.b1[0])), round(h.auroc(A["gxi_signed"],rel),4), A["gxi_signed"][:3])
