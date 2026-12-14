import json,numpy as np
recs=[json.loads(l) for l in open('/tmp/rv2/hb3x/scratch/fresh.jsonl')]
P=[(0,1),(2,3),(4,5)]; A=[(i,j) for i in range(6) for j in range(i+1,6)]
for c,l in [("corr",0.0),("corr",0.01),("anti",0.0),("indep",0.0)]:
    co=[];ot=[];D=[]
    for r in recs:
        if r['cond']!=c or r['lam']!=l or r['n_represented']!=6: continue
        W=np.array(r['W']); U=W/np.linalg.norm(W,axis=0); C=U.T@U
        co.append(np.mean([C[i,j] for i,j in P])); ot.append(np.mean([C[i,j] for i,j in A if (i,j) not in P])); D.append(r['D'])
    co,ot=np.array(co),np.array(ot)
    print(c,l,'n6=%d'%len(co),'corr(co,other)=%.2f'%np.corrcoef(co,ot)[0,1],'mean other=%.3f'%ot.mean(),'floor given co: mean of (-3-3co)/12 = %.3f'%np.mean((-3-3*co)/12))
