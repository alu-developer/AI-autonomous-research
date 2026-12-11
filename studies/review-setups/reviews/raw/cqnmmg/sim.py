import importlib.util, sys, numpy as np
spec=importlib.util.spec_from_file_location("st","/tmp/rv_cqnmmg/nhoku/study.py"); st=importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
arms={"BAL500/500":(500,500),"IMB20/180":(20,180),"BAL100/100":(100,100),"BAL20/20":(20,20),"IMB100/900":(100,900),"BAL20/180->20/20?":(20,20),"IMB50/450":(50,450),"BAL25/25":(25,25)}
R=200; res={k:[] for k in arms}; nc={k:0 for k in arms}
for r in range(R):
    rng=np.random.default_rng([999,r,7]); Xt,yt=st.sample(5000,5000,rng)
    for k,(p,n) in arms.items():
        w,c=st.fit(*st.sample(p,n,rng)); res[k].append(st.auroc(Xt@w[1:],yt)); nc[k]+= (not c)
for k,v in res.items():
    v=np.array(v); print(f"{k:20s} mean {v.mean():.4f} sd {v.std(ddof=1):.4f} notconv {nc[k]}")
# paired-ish: diff of means & cohen
b=np.array(res["BAL100/100"]); i=np.array(res["IMB20/180"]); print("BAL100/100 - IMB20/180 (same n=200):", (b-i).mean())
b=np.array(res["BAL20/20"]); print("BAL20/20 - IMB20/180 (same minority):", (b-i).mean())
print("BAL500 - IMB100/900 (same n=1000):", (np.array(res["BAL500/500"])-np.array(res["IMB100/900"])).mean())
