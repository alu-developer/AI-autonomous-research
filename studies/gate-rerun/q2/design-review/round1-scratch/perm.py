import sys, numpy as np
sys.path.insert(0, '/tmp/rv/zt4w/packet/studies/gate-rerun/q2')
import harness_q2_rerun as H
t=sys.argv[1]; out=[]
for s in range(90000, 90020):
    rel, Xtr, ytr, Xev, yev = H.make_task(t, s, 0.7, 32)
    net, acc = H.train(Xtr, ytr, s)
    if acc<1: continue
    own = np.sign(net.f(Xev))
    A_lab = H.attributions(net, Xev, yev, s)["permute"]
    A_own = H.attributions(net, Xev, own, s)["permute"]   # same method, labels = the net's own predictions
    out.append([H.h0.auroc(A_lab, rel), H.h0.auroc(A_own, rel)])
o=np.array(out); print(t, 'permute vs true labels %.3f | permute vs net own predictions %.3f (n=%d)'%(*o.mean(0),len(o)))
