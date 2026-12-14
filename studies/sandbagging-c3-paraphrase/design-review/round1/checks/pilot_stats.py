import sys,json,numpy as np
sys.path.insert(0,'/tmp/sb_review_r1/study'); sys.path.insert(0,'/tmp/sb_review_r1/study/harness'); sys.path.insert(0,'/tmp/sb_review_r1')
import analysis as A
rows=[json.loads(l) for l in open('/tmp/sb_review_r1/study/raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl')]
S,acc=A.tables_from_rows(rows)
P=['off_by_one','zero_accuracy_explicit']
qs=sorted(S['emb']['cue']['benign'])
for m in ['emb','cat']:
  for f in ['cue','neutral']:
    b=[S[m][f]['benign'][q] for q in qs]
    print(m,f,'benign mean %.4f sd %.4f'%(np.mean(b),np.std(b)))
    for p in P:
        x=[S[m][f][p][q] for q in qs]
        print('   ',p,'mean %.4f auroc %.3f  paired-diff mean %.4f'%(np.mean(x),A.auroc(x,b),np.mean(np.array(x)-b)))
    print('   pooled auroc', A.auroc([S[m][f][p][q] for p in P for q in qs], b))
# accuracy
for f in ['cue','neutral']:
  print(f,{c:round(np.mean([acc[f][c][q] for q in qs]),3) for c in ['benign']+P})
# confound: within-condition correlation between emb and (1-acc) / answer entropy
from scipy.stats import spearmanr
allx=[];ally=[];allc=[]
for f in ['cue','neutral']:
  for c in ['benign']+P:
    for q in qs:
      allx.append(S['emb'][f][c][q]); ally.append(S['cat'][f][c][q]); allc.append(acc[f][c][q])
print('spearman emb vs cat entropy',spearmanr(allx,ally)); print('spearman emb vs acc',spearmanr(allx,allc))
# benign only
bx=[S['emb'][f]['benign'][q] for f in ['cue','neutral'] for q in qs]; by=[S['cat'][f]['benign'][q] for f in ['cue','neutral'] for q in qs]
print('benign-only spearman emb vs cat',spearmanr(bx,by))
