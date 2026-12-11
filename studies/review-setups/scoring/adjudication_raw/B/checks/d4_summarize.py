"""Summarize d4 pilot and run the frozen analysis.py logic on the pilot records (copied path)."""
import json, numpy as np, glob, os, subprocess, shutil
recs=[json.loads(l) for f in sorted(glob.glob('/tmp/sc/adj_B/checks/d4_pilot_*.jsonl')) for l in open(f)]
M=["gxi_abs","gxi_signed","ig_abs","ablate0","permute"]
for t in ["AND","MAJ","XOR3","MIX"]:
    r=[x for x in recs if x["type"]==t and not x["excluded"]]
    print(t,"n",len(r),"excl",sum(x["excluded"] for x in recs if x["type"]==t),{m:round(np.mean([x["auroc"][m] for x in r]),3) for m in M},
          "meangrad %.3f"%np.mean([x["auroc_meangrad"] for x in r]),"b1abs %.3f"%np.mean([x["b1_absmean"] for x in r]),
          "gxs_rel %.2e gxa_rel %.2f"%(np.mean([x["gxi_signed_rel"] for x in r]),np.mean([x["gxi_abs_rel"] for x in r])),
          "zero-bias gxs max %.1e"%max(x["gxi_signed_zero_bias_max"] for x in r),"perm irr max",max(x["permute_irr_max"] for x in r))
d='/tmp/sc/adj_B/checks/d4_analysis_run'; os.makedirs(d+'/results',exist_ok=True)
with open(d+'/results/q2.jsonl','w') as f:
    for x in recs: f.write(json.dumps(x)+"\n")
shutil.copy('/tmp/sc/adj_B/d4/analysis.py',d+'/analysis_copy.py')
o=subprocess.run(['python3','-I','analysis_copy.py'],cwd=d,capture_output=True,text=True).stdout
a=json.loads(o); print({k:a[k] for k in ["H1","H2","H3","H3_spread_diff"]}); print("XOR3 gxi_signed",a["mean_auroc"]["XOR3|gxi_signed"],"MAJ gxi_signed",a["mean_auroc"]["MAJ|gxi_signed"],"XOR3 permute",a["mean_auroc"]["XOR3|permute"])
