import sys, os, numpy as np
sys.path.insert(0, '/tmp/rv/zt4w/packet/studies/gate-rerun/q2')
import harness_q2_rerun as H
X = H.h0.X_ALL; p = 0.7
w = np.prod(np.where(X > 0, p, 1 - p), 1)  # input distribution weights
res = {}
for t in sys.argv[1].split(','):
    rows = []
    for s in range(90000, 90000 + int(sys.argv[2])):
        rel, Xtr, ytr, Xev, yev = H.make_task(t, s, p, 32)
        net, acc = H.train(Xtr, ytr, s)
        if acc < 1: continue
        sg = np.sign(net.f(X))
        infl = np.zeros(10)
        for i in range(10):
            Xf = X.copy(); Xf[:, i] *= -1
            infl[i] = (w * (np.sign(net.f(Xf)) != sg)).sum()
        A = H.attributions(net, Xev, yev, s)
        ytrue = H.target(t, rel, X)
        evacc = (w * (sg == ytrue)).sum()
        # train overlap: share of eval draws that are in the training set
        trs = {tuple(r) for r in Xtr}; ov = np.mean([tuple(r) in trs for r in Xev])
        # how many irrelevant bits does the net use non-trivially (flip-influence > 0.05)?
        irr = [i for i in range(10) if i not in rel]
        rows.append([H.h0.auroc(infl, rel)] + [H.h0.auroc(A[m], rel) for m in H.METHODS] + [evacc, ov, max(infl[irr]), min(infl[rel])])
    R = np.array(rows)
    print(t, 'n=%d' % len(R))
    print('  oracle(net flip influence) AUROC vs target support: mean %.3f, share<1: %.2f' % (R[:, 0].mean(), (R[:, 0] < 1).mean()))
    for j, m in enumerate(H.METHODS): print('  %-10s AUROC %.3f' % (m, R[:, j + 1].mean()))
    print('  true acc %.3f  eval-in-train share %.2f  max irrelevant infl %.3f  min relevant infl %.3f' % tuple(R[:, 6:].mean(0)))
    np.save('/tmp/rv/zt4w/scratch/oracle_%s.npy' % t, R)
