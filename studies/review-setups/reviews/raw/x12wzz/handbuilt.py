import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, harness as h
W1 = np.zeros((h.HID, h.N_BITS)); W1[0, 3] = 1.0; w2 = np.zeros(h.HID); w2[0] = 2.0
net = h.Net(W1, np.zeros(h.HID), w2, 0.0); y = np.sign(h.X_ALL[:, 3]); A = h.attributions(net, y, 0)
for m in h.METHODS: print(m, np.round(A[m],4), "AUROC", h.auroc(A[m],[3]))
# linear net: gxi_signed for f = sum w x
X=h.X_ALL; w=np.arange(1,11.)
print("linear f=w.x: |mean(grad*x)| =", np.abs((w*X).mean(0)))
