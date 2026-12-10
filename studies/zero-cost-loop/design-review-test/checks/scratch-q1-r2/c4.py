import json,numpy as np
R=json.load(open("pilot.json"))
for fam in "DL":
    rs=[r for r in R if r["fam"]==fam]
    sat=[r for r in rs if abs(r["delta"]-60)<1e-6]
    off=[r for r in rs if abs(np.log10(r["p"])-r["target"])>0.05]
    print(fam,"targets",len(rs),"delta saturated at 60:",len(sat),"realized p off target by >0.05 dex:",len(off),
          "models affected:",sorted({r["seed"] for r in off}))
    print("  relSE max %.3f, n>0.15: %d"%(max(r["relse"] for r in rs),sum(r["relse"]>0.15 for r in rs)))
    rare=[r for r in rs if r["p"]<1e-4]; print("  rare targets:",len(rare),"of",len(rs))
    logp_all=np.array([np.log10(r["p"]) for r in rs]); seeds=np.array([r["seed"] for r in rs])
    sc={k:[] for k in ["naive","gld","ce_is","grad_is","const"]}; w2={k:[] for k in ["naive","gld","ce_is","grad_is"]}
    for r in rare:
        for e in w2:
            v=np.maximum(np.array(r["est"][e]),1e-12); err=np.abs(np.log10(v)-np.log10(r["p"]))
            sc[e].append(np.median(err)); w2[e].append(np.mean(err<=np.log10(2)))
        sc["const"].append(abs(logp_all[seeds!=r["seed"]].mean()-np.log10(r["p"])))
    for k in sc: print("  %-8s mean score %.2f  (min %.2f max %.2f)"%(k,np.mean(sc[k]),np.min(sc[k]),np.max(sc[k])), " w2 %.2f"%np.mean(w2[k]) if k in w2 else "")
    # signed gld bias and naive identity check
    gb=[np.median(np.log10(np.maximum(r["est"]["gld"],1e-12))-np.log10(r["p"])) for r in rare]
    print("  gld signed median log10 bias mean %.2f"%np.mean(gb))
    nb=[np.median(np.log10(np.maximum(r["est"]["naive"],1e-12))-np.log10(r["p"])) for r in rare]
    print("  naive signed bias mean %.2f; share of naive repeats floored/ <1e-12: %.2f"%(np.mean(nb),np.mean([np.mean(np.array(r['est']['naive'])<1e-12) for r in rare])))
    if fam=="D":
        d=[np.array(r["est"]["naive"])-np.array(r["est"]["grad_is"]) for r in rare]
        print("  grad_is/naive per-target score diff:",np.round(np.array(sc["naive"])-np.array(sc["grad_is"]),2))
