import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, harness as h
for bit in range(10):
    W1 = np.zeros((h.HID, h.N_BITS)); W1[0, bit] = 1.0; w2 = np.zeros(h.HID); w2[0] = 2.0
    net = h.Net(W1, np.zeros(h.HID), w2, 0.0); y = np.sign(h.X_ALL[:, bit]); A = h.attributions(net, y, 0)
    print(bit, A["gxi_signed"][bit], "AUROC", h.auroc(A["gxi_signed"],[bit]))
