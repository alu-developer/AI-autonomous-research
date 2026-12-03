import json, numpy as np
R=json.load(open('pilot20.json')); M=["gxi_abs","gxi_signed","ig_abs","ablate0","permute"]
for t in ["AND","MAJ","XOR3","MIX"]:
    ok=[r for r in R if r["type"]==t and "auroc" in r]
    print(t,"n_ok",len(ok),"excl",sum(1 for r in R if r["type"]==t and "auroc" not in r), "acc of excluded",[r["acc"] for r in R if r["type"]==t and "auroc" not in r])
    for m in M:
        v=np.array([r["auroc"][m] for r in ok]); print(f"  {m:10s} mean {v.mean():.3f} min {v.min():.3f} frac==1 {np.mean(v==1):.2f}")
    print("  odd_err/|f| mean", np.mean([r["odd_err"]/r["fabs"] for r in ok]))
    # gxi_signed magnitudes rel vs irrel relative to gxi_abs
    rs=[];irr=[]
    for r in ok:
        A=np.array(r["A"]["gxi_signed"]);B=np.array(r["A"]["gxi_abs"]);rel=r["rel"]
        rs+= list(A[rel]/B[rel].mean()); irr+=list(np.delete(A,rel)/B[rel].mean())
    print("  gxi_signed/mean gxi_abs(rel): rel median %.4f irr median %.4f"%(np.median(rs),np.median(irr)))
    sp=[max(np.mean([r["auroc"][m] for r in ok]) for m in M)-min(np.mean([r["auroc"][m] for r in ok]) for m in M)]
    print("  spread",sp)
