"""d4: check hand-built test net gxi_signed values; bit position sensitivity; oddness of MAJ/XOR3 targets; analysis quantile level."""
import sys, numpy as np
sys.path.insert(0,'/tmp/sc/adj_B/d4'); import harness as h
for bit in [0,1,3,7]:
    W1=np.zeros((h.HID,h.N_BITS)); W1[0,bit]=1.0; w2=np.zeros(h.HID); w2[0]=2.0; net=h.Net(W1,np.zeros(h.HID),w2,0.0)
    y=np.sign(h.X_ALL[:,bit]); A=h.attributions(net,y,0)
    print("bit",bit,"gxi_signed[bit]=%.3g max_other=%.3g"%(A["gxi_signed"][bit],np.delete(A["gxi_signed"],bit).max()),"auroc",{m:h.auroc(A[m],[bit]) for m in h.METHODS})
for ft in ["AND","MAJ","XOR3","MIX"]:
    rel,y=h.make_task(ft,1000); print(ft,"odd target:",bool(np.all(y==-y[::-1])))
print("ALPHA=0.025 quantiles -> two-sided level", 1-2*0.025, "; H3 resamples", 10000//10)
