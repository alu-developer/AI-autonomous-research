import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, harness as h
h.MASTER_SEED = 777
X=h.X_ALL
for ft in h.TYPES:
    rel,y=h.make_task(ft,3000)
    odd = np.allclose(y[::-1], -y)  # X_ALL row i and row 1023-i are negations
    net,acc=h.train(y,3000)
    print(f"{ft}: target odd={odd}  |b1|max={np.abs(net.b1).max():.2e} b2={net.b2:.2e} acc={acc}  gxi_signed(rel)={np.round(h.attributions(net,y,0)['gxi_signed'][rel],5)}")
