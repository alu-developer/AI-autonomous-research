import json, numpy as np
R=json.load(open('pilot20.json')); M=["gxi_abs","gxi_signed","ig_abs","ablate0","permute"]; T=["AND","MAJ","XOR3","MIX"]
ok={t:[r for r in R if r["type"]==t and "auroc" in r] for t in T}; rng=np.random.default_rng(1)
def ci(v): v=np.array(v); b=[v[rng.integers(0,len(v),len(v))].mean() for _ in range(10000)]; return v.mean(),np.quantile(b,.025),np.quantile(b,.975)
for t in T:
  for m in ["gxi_signed","permute"]: print(t,m,"%.3f [%.3f, %.3f]"%ci([r["auroc"][m] for r in ok[t]]))
def spread(t,idx): mm=[np.mean([ok[t][i]["auroc"][m] for i in idx]) for m in M]; return max(mm)-min(mm)
ds=[0.5*(spread("XOR3",rng.integers(0,20,20))+spread("MIX",rng.integers(0,20,20)))-spread("MAJ",rng.integers(0,20,20)) for _ in range(2000)]
print("H3 diff CI %.3f %.3f"%(np.quantile(ds,.025),np.quantile(ds,.975)))
# per-model AUROC values available for gxi_signed
print("MAJ gxi_signed values", sorted(round(r["auroc"]["gxi_signed"],3) for r in ok["MAJ"]))
print("top-k exact rate per type/method:")
