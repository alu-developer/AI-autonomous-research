import json, numpy as np, sys
sys.path.insert(0,"/tmp/rv_aokh06/crwpy"); import harness as h
recs=[json.loads(l) for l in open("pilot.jsonl")]
# co-pair cosine distribution at corr
for l in (0.0,0.01):
    cs=[]
    for r in recs:
        if r["cond"]!="corr" or r["lam"]!=l: continue
        W=np.array(r["W"]); n=np.linalg.norm(W,axis=0); U=W/np.maximum(n,1e-12)
        cs+= [U[:,i]@U[:,j] for i,j in h.PAIRS if n[i]>.1 and n[j]>.1]
    cs=np.array(cs); print("corr lam",l,"co-pair cos: >0.95 %.2f, <-0.5 %.2f, between %.2f (n=%d)"%((cs>.95).mean(),(cs<-.5).mean(),((cs<=.95)&(cs>=-.5)).mean(),len(cs)))
# threshold sensitivity
for c in h.CONDS:
  for l in (0.0,0.01):
    out=[]
    for t in (0.1,0.3,0.5):
        D=[h.placement_statistic(np.array(r["W"]),min_norm=t)[0] for r in recs if r["cond"]==c and r["lam"]==l]
        D=[d for d in D if d is not None]; out.append("t=%.1f n=%d D=%+.3f"%(t,len(D),np.mean(D)))
    allnorm=np.concatenate([np.linalg.norm(np.array(r["W"]),axis=0) for r in recs if r["cond"]==c and r["lam"]==l])
    print(c,l," | ".join(out)," norms in (0.05,0.3):",int(((allnorm>0.05)&(allnorm<0.3)).sum()))
# D bounds for ideal geometries
def Dang(ang):
    W=np.vstack([np.cos(np.radians(ang)),np.sin(np.radians(ang))]); return h.placement_statistic(W)[0]
print("collapsed pairs at 120deg:",Dang([0,0,120,120,240,240]),"collapsed at 0/90/180:",Dang([0,0,90,90,180,180]),"anti antipodal hexagon:",Dang([0,180,60,240,120,300]))
# planted-defect test values
ang=np.array([0,0.2,2.1,2.3,4.2,4.4]); W=np.vstack([np.cos(ang),np.sin(ang)])
print("test D",h.placement_statistic(W)[0],"bad",h.placement_statistic(W,co_pairs=[(0,2),(1,4),(3,5)])[0])
