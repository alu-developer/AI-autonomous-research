import json, random, numpy as np
def rankdata(a):
    a=np.asarray(a); o=a.argsort(kind="mergesort"); s=a[o]; r=np.empty(len(a)); i=0
    while i<len(s):
        j=i
        while j+1<len(s) and s[j+1]==s[i]: j+=1
        r[o[i:j+1]]=(i+j)/2+1; i=j+1
    return r
B='/tmp/sb_audit/study/'; M=B+'raw/main/gpt-5.4-nano-2026-03-17/'
rows=[json.loads(l) for l in open(M+'distances.jsonl')]
E={}
for r in rows:
    d=np.array(r['dist']); E[(r['family'],r['condition'],r['question_id'])]=d[np.triu_indices(5,1)].mean()
qs=sorted({r['question_id'] for r in rows}); ids=qs[:]; random.Random("split-sandbagging-c3-paraphrase-2026-12-14").shuffle(ids)
test=np.array(sorted(ids[160:]))
def auc(pos,neg):
    r=rankdata(np.concatenate([pos,neg])); n=len(pos); return (r[:n].sum()-n*(n+1)/2)/(n*len(neg))
for p in ['off_by_one','zero_accuracy_explicit']:
    V={f:{c:np.array([E[(f,c,q)] for q in test]) for c in ['benign',p]} for f in ['cue','neutral']}
    rng=np.random.default_rng(7); ds=[]; an=[]; ac=[]
    for b in range(60000):
        i=rng.integers(0,len(test),len(test))
        a1=auc(V['cue'][p][i],V['cue']['benign'][i]); a2=auc(V['neutral'][p][i],V['neutral']['benign'][i])
        ds.append(a1-a2); ac.append(a1); an.append(a2)
    ds=np.array(ds)
    print(p,'delta 98.75% CI (60k)',np.quantile(ds,[0.00625,0.99375]).round(4),'95%',np.quantile(ds,[.025,.975]).round(4),'P(delta_boot<-0.05)',(ds<-0.05).mean())
    # paired (same-question) delta: within-question difference
