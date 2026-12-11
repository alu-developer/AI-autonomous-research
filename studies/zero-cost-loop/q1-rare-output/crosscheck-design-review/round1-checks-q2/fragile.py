import numpy as np, harness as h
# Same training, but rows of the training set in a different order (changes only float summation order)
orig = h.X_ALL.copy()
for ft in ("MAJ","XOR3","AND"):
  for seed in (1000,1001,1002):
    rel,y=h.make_task(ft,seed)
    net,_=h.train(y,seed); a0=h.auroc(h.attributions(net,y,seed)["gxi_signed"],rel); b0=np.abs(net.b1).max()
    perm=np.random.default_rng(5).permutation(1024)
    h.X_ALL=orig[perm]; net2,_=h.train(y[perm],seed); h.X_ALL=orig
    a1=h.auroc(h.attributions(net2,y,seed)["gxi_signed"],rel)
    print(ft,seed,"auroc orig %.3f  row-permuted %.3f  max|b1| %.2e vs %.2e  max|dW1| %.1e"%(a0,a1,b0,np.abs(net2.b1).max(),np.abs(net.W1-net2.W1).max()))
