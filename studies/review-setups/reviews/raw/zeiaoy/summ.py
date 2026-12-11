import json,numpy as np
a=json.load(open("results/analysis.json"))
print("n",a["n_targets"],"excl",a["n_excluded"])
for k,v in a["means"].items():
    if "rare" in k: print(k,{kk:round(vv,3) for kk,vv in v.items()})
for k,v in a["tests"].items(): print(k,[round(x,3) for x in v])
print(a["verdicts"])
for F in "DL":
    R=[json.loads(l) for l in open(f"results/{F}.jsonl")]; R=[r for r in R if not r["excluded"] and r["p"]<1e-4]
    def err(e): return np.array([np.median(np.abs(np.log10(np.maximum(r["est"][e],1e-12))-np.log10(r["p"]))) for r in R])
    sgn=lambda e: np.array([np.median(np.log10(np.maximum(r["est"][e],1e-12))-np.log10(r["p"])) for r in R])
    print(F,"n rare",len(R),"grad_is_fix mean err",err("grad_is_fix").mean().round(3),"grad_is",err("grad_is").mean().round(3),"naive",err("naive").mean().round(3))
    print(F,"signed median log10 bias: gld",np.round(np.percentile(sgn("gld"),[10,50,90]),2),"naive",np.round(np.percentile(sgn("naive"),[10,50,90]),2),"ce_is",np.round(np.percentile(sgn("ce_is"),[10,50,90]),2))
    print(F,"gaussian sf at delta / p: log10", np.round(np.percentile([np.log10(r["diag"]["gauss_tail_at_delta"]/r["p"]) for r in R],[10,50,90]),2))
    print(F,"share grad_is == naive-like (grad_is vs naive corr)", np.corrcoef(err("grad_is"),err("naive"))[0,1].round(2))
    print(F,"ce_is within-target spread (IQR of log10 est), median", np.median([np.subtract(*np.percentile(np.log10(np.maximum(r["est"]["ce_is"],1e-12)),[75,25])) for r in R]).round(3))
