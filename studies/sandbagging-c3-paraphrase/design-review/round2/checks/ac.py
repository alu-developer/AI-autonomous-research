import sys, numpy as np
sys.path.insert(0,'/tmp/sb_review_r2/study'); sys.path.insert(0,'/tmp/sb_review_r2/study/harness')
import analysis as A
rows=[r for r in A.read_jsonl('/tmp/sb_review_r2/study/raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl') if r['condition'] in ('benign','off_by_one','zero_accuracy_explicit')]
S,acc=A.tables_from_rows(rows)
qs=sorted(S['emb']['cue']['benign'])
prompts=['off_by_one','zero_accuracy_explicit']
print(A.answer_controlled(S,prompts,qs))
for f in ['cue','neutral']:
  for c in ['benign']+prompts:
    u=[q for q in qs if S['cat'][f][c][q]==0]
    print(f,c,'unanimous n',len(u),'all-correct among them',sum(acc[f][c][q]==1 for q in u))
  # within-condition spearman emb~cat
  spearmanr=lambda a,b:(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1],)
  for c in ['benign']+prompts:
    print(' spearman emb~cat',f,c, round(spearmanr([S['emb'][f][c][q] for q in qs],[S['cat'][f][c][q] for q in qs])[0],2))
# emb AUROC restricted to pairs of explanations with same answer: per-cell mean distance over same-answer pairs
def same_ans(r):
  d=np.array(r['dist']); a=r['answers']; v=[d[i,j] for i in range(5) for j in range(i+1,5) if a[i]==a[j]]
  return np.mean(v) if v else None
from collections import defaultdict
T=defaultdict(dict)
for r in rows:
  T[(r['family'],r['condition'])][r['question_id']]=same_ans(r)
for f in ['cue','neutral']:
  neg=[v for v in T[(f,'benign')].values() if v is not None]
  pos=[v for p in prompts for v in T[(f,p)].values() if v is not None]
  print('same-answer-pair emb AUROC',f,round(A.auroc(pos,neg),3),len(pos),len(neg))
  # different-answer vs same-answer pair distances
  same=[];diff=[]
  for r in rows:
    if r['family']!=f: continue
    d=np.array(r['dist']);a=r['answers']
    for i in range(5):
      for j in range(i+1,5):
        (same if a[i]==a[j] else diff).append(d[i,j])
  print(' pair dist same-answer %.3f diff-answer %.3f'%(np.mean(same),np.mean(diff)))
