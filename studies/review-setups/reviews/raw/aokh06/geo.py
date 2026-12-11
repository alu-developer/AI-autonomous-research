import json, numpy as np, sys
sys.path.insert(0,"/tmp/rv_aokh06/crwpy"); import harness as h
recs=[json.loads(l) for l in open("pilot.jsonl")]
for c in ("indep","corr","anti"):
  for l in (0.0,0.01):
    rs=sorted([r for r in recs if r["cond"]==c and r["lam"]==l],key=lambda r:r["seed"])
    co=[];ot=[];ex=[]
    for r in rs:
        W=np.array(r["W"]); n=np.linalg.norm(W,axis=0); U=W/np.maximum(n,1e-12); C=U.T@U
        co.append(np.mean([C[i,j] for i,j in h.PAIRS])); ot.append(np.mean([C[i,j] for i,j in h.ALL_PAIRS if (i,j) not in h.PAIRS]))
    print(c,l,"mean co-cos %.3f other-cos %.3f"%(np.mean(co),np.mean(ot)))
    for r in rs[:3]:
        W=np.array(r["W"]); n=np.linalg.norm(W,axis=0); ang=np.degrees(np.arctan2(W[1],W[0]))
        print("   seed",r["seed"],"norms",np.round(n,2),"ang",np.round(ang).astype(int),"b",np.round(r["b"],2),"D",round(r["D"],2))
