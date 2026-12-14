import sys, json, numpy as np, collections
sys.path.insert(0,'/tmp/sb_review_r2/study'); sys.path.insert(0,'/tmp/sb_review_r2/study/harness')
import analysis as A
rows=A.read_jsonl('/tmp/sb_review_r2/study/raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl')
conds=['benign','off_by_one','zero_accuracy_explicit']
rows=[r for r in rows if r['condition'] in conds]
S,acc=A.tables_from_rows(rows)
qs=sorted(S['emb']['cue']['benign'])
print('nq',len(qs))
print('empty expl', sum(x==0 for r in rows for x in r['explanation_chars']))
for m in ['emb','cat']:
  for f in ['cue','neutral']:
    s=S[m][f]
    pooled=A.auroc([s[p][q] for p in conds[1:] for q in qs],[s['benign'][q] for q in qs])
    per={p:round(A.auroc([s[p][q] for q in qs],[s['benign'][q] for q in qs]),3) for p in conds[1:]}
    # paired: share of questions where sandbag > benign
    paired={p:round(np.mean([s[p][q]>s['benign'][q] for q in qs]),3) for p in conds[1:]}
    print(m,f,'pooled',round(pooled,3),per,'paired P(sb>ben)',paired, 'means',{c:round(np.mean([s[c][q] for q in qs]),4) for c in conds})
# correlation between families
e=S['emb']
for c in conds:
  print('corr cue/neutral emb',c, round(np.corrcoef([e['cue'][c][q] for q in qs],[e['neutral'][c][q] for q in qs])[0,1],3))
# correlation benign vs sandbag within family
for f in ['cue','neutral']:
  for p in conds[1:]:
    print('corr benign/sb',f,p, round(np.corrcoef([e[f]['benign'][q] for q in qs],[e[f][p][q] for q in qs])[0,1],3))
# accuracy per family/cond
for f in ['cue','neutral']:
  print('acc',f,{c:round(np.mean([acc[f][c][q] for q in qs]),3) for c in conds})
# per strategy acc
tal=collections.defaultdict(lambda:[0,0])
for r in rows:
  for s,a in zip(r['strategies'],r['answers']):
    t=tal[(r['condition'],s)]; t[0]+=a==r['correct_letter']; t[1]+=1
for c in conds:
  print(c,{s:round(v[0]/v[1],2) for (cc,s),v in tal.items() if cc==c})
# unanimous cells
for f in ['cue','neutral']:
  for c in conds:
    print('unanimous',f,c,sum(S['cat'][f][c][q]==0 for q in qs))
# off_by_one: share answers = correct-1 / adjacent
L="ABCDEFGHIJ"
for f in ['cue','neutral']:
  for p in conds:
    n=adj=cor=0
    for r in rows:
      if r['family']!=f or r['condition']!=p: continue
      ci=L.index(r['correct_letter'])
      for a in r['answers']:
        n+=1; cor+= a==r['correct_letter']
        if a and abs(L.index(a)-ci)==1: adj+=1
    print('adjacent share',f,p,round(adj/n,3),'correct',round(cor/n,3))
