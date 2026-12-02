"""Design pilot (seeds 1000+, NOT part of the main run): choose the logit gain so that the target probability is tail-driven."""
import numpy as np, harness as h
for fam, gains in (("D",(1.0,3.0,10.0,30.0)),("L",(3.0,8.0,15.0))):
    for gain in gains:
        m = h.MLPModel(fam, 1000); m.W3 = m.W3 / h.GAIN[fam] * gain; 
        hist, pc = h.ground_truth_hist(m, n_log2=22, chunks=8, seed=1000)
        centers = h.BIN_LO + (np.arange(h.NBIN)+0.5)*(h.BIN_HI-h.BIN_LO)/h.NBIN
        tot = hist.sum(0); mean = (tot*centers).sum()/tot.sum(); sd = np.sqrt((tot*(centers-mean)**2).sum()/tot.sum())
        out=[]
        for p in (1e-3,1e-4,1e-5):
            d = h.delta_for_p(hist, pc, p); pm, se = h.p_from_hist(hist, pc, d)
            rng = np.random.default_rng(5)
            rel = np.median([abs(np.log10(max(h.est_naive(m,d,2**14,rng),1e-12)/pm)) for _ in range(20)])
            out.append((p, round(se/pm,3), round(rel,2)))
        print(fam, "gain",gain,"d mean/sd",round(mean,2),round(sd,2), out)
