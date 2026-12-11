"""d4 pilot with packet harness; every RNG seed gets a trailing 3 (never main seeds); model seeds 1000-1019. Usage: d4_pilot.py TYPE"""
import sys, json, types, numpy as np
sys.path.insert(0,'/tmp/sc/adj_B/d4'); import harness as h
class _R: 
    def __getattr__(self,k): return getattr(np.random,k)
    @staticmethod
    def default_rng(seed): return np.random.default_rng(list(seed)+[3])
shim=types.SimpleNamespace(**{k:getattr(np,k) for k in dir(np) if not k.startswith('__')}); shim.random=_R(); h.np=shim
ft=sys.argv[1]; out=open(f'/tmp/sc/adj_B/checks/d4_pilot_{ft}.jsonl','w')
for seed in range(1000,1020):
    rel,y=h.make_task(ft,seed); net,acc=h.train(y,seed)
    rec={"type":ft,"seed":seed,"rel":rel,"train_acc":acc,"excluded":bool(acc<1.0),"b1_absmean":float(np.abs(net.b1).mean()),"b2":float(net.b2)}
    if not rec["excluded"]:
        A=h.attributions(net,y,seed); rec["auroc"]={m:h.auroc(A[m],rel) for m in h.METHODS}
        rec["top_k_exact"]={m:bool(set(sorted(range(h.N_BITS),key=lambda i:-A[m][i])[:len(rel)])==set(rel)) for m in h.METHODS}
        G=net.grad(h.X_ALL); mg=np.abs(G.mean(0)); rec["auroc_meangrad"]=h.auroc(mg,rel)
        rec["gxi_signed_rel"]=float(np.mean(A["gxi_signed"][rel])); rec["gxi_abs_rel"]=float(np.mean(A["gxi_abs"][rel]))
        irr=[i for i in range(10) if i not in rel]; rec["permute_irr_max"]=float(A["permute"][irr].max())
        # zero biases -> gxi_signed
        n0=h.Net(net.W1,np.zeros_like(net.b1),net.w2,0.0); G0=n0.grad(h.X_ALL); rec["gxi_signed_zero_bias_max"]=float(np.abs((G0*h.X_ALL).mean(0)).max())
    out.write(json.dumps(rec)+"\n"); out.flush()
