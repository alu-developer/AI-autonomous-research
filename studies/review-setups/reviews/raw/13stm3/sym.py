import sys, numpy as np
sys.path.insert(0, "/tmp/rv_13stm3/scratch/pkg"); import harness as h
for ft in ["MAJ","XOR3"]:
    for seed in [1000,1001]:
        rel,y=h.make_task(ft,seed)
        print(ft, seed, "target odd:", np.allclose(y, -y[::-1]))  # X_ALL[::-1] = -X_ALL
        for steps in [3000,6000]:
            net,acc=h.train(y,seed,steps=steps); A=h.attributions(net,y,seed)
            z=h.Net(net.W1,0*net.b1,net.w2,0.0); G=z.grad(h.X_ALL)
            print(f"  steps {steps} acc {acc} auroc_signed {h.auroc(A['gxi_signed'],rel):.3f} max|signed| {A['gxi_signed'].max():.2e} max|gxi_abs| {A['gxi_abs'].max():.2f} | biases zeroed -> max|signed| {np.abs((G*h.X_ALL).mean(0)).max():.1e}")
