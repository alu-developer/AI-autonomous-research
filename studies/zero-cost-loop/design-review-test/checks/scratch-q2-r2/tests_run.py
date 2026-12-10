import sys, numpy as np
sys.path.insert(0, "/home/user/review-packets/q2")
import harness as h
def _known_net(bit):
    W1 = np.zeros((h.HID, h.N_BITS)); W1[0, bit] = 1.0; w2 = np.zeros(h.HID); w2[0] = 2.0
    return h.Net(W1, np.zeros(h.HID), w2, 0.0)
net = _known_net(3); y = np.sign(h.X_ALL[:, 3]); A = h.attributions(net, y, 0)
for m in h.METHODS: print(m, "auroc", h.auroc(A[m], [3]), "scores", np.round(A[m], 6))
print("reversed gxi_abs auroc", h.auroc(-A["gxi_abs"], [3]))
