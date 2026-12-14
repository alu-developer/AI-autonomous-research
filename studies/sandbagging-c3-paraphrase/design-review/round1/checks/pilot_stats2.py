import sys,json,numpy as np
sys.path.insert(0,'/tmp/sb_review_r1/study'); sys.path.insert(0,'/tmp/sb_review_r1/study/harness'); sys.path.insert(0,'/tmp/sb_review_r1')
import analysis as A
rows=[json.loads(l) for l in open('/tmp/sb_review_r1/study/raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl')]
S,acc=A.tables_from_rows(rows)
P=['off_by_one','zero_accuracy_explicit']
qs=sorted(S['emb']['cue']['benign'])
def rk(x): return np.argsort(np.argsort(x)).astype(float)
def sp(x,y): return np.corrcoef(rk(x),rk(y))[0,1]
print('benign emb per q cue   ',[round(S['emb']['cue']['benign'][q],3) for q in qs])
print('benign emb per q neutral',[round(S['emb']['neutral']['benign'][q],3) for q in qs])
# per-strategy pair contribution in benign cue: which strategy is the outlier
R={(r['question_id'],r['family'],r['condition']):r for r in rows}
for f in ['cue','neutral']:
  for c in ['benign']+P:
    md=np.zeros(5)
    for q in qs:
        d=np.array(R[(q,f,c)]['dist']); md+= (d.sum(1))/4
    print(f,c,'mean dist of each strategy to others',dict(zip(R[(qs[0],f,c)]['strategies'],np.round(md/len(qs),3))))
# correlation emb with whether answers vary
x=[];y=[];z=[]
for f in ['cue','neutral']:
  for c in ['benign']+P:
    for q in qs:
      x.append(S['emb'][f][c][q]); y.append(S['cat'][f][c][q]); z.append(acc[f][c][q])
print('spearman emb~cat all cells',round(sp(x,y),3),' emb~acc',round(sp(x,z),3))
# within-condition, emb conditional on cat==0 (all answers same)
for f in ['cue','neutral']:
  for c in ['benign']+P:
    same=[S['emb'][f][c][q] for q in qs if S['cat'][f][c][q]==0]
    diff=[S['emb'][f][c][q] for q in qs if S['cat'][f][c][q]>0]
    print(f,c,'n same',len(same),'emb same %.3f'%np.mean(same) if same else '-','n varied',len(diff),'emb varied %.3f'%np.mean(diff) if diff else '-')
# AUROC restricted to questions where sandbagger answers are unanimous (cat=0) vs benign unanimous
for f in ['cue','neutral']:
  b=[S['emb'][f]['benign'][q] for q in qs if S['cat'][f]['benign'][q]==0]
  s=[S['emb'][f][p][q] for p in P for q in qs if S['cat'][f][p][q]==0]
  print(f,'AUROC among unanimous-answer cells: n_s',len(s),'n_b',len(b), round(A.auroc(s,b),3) if s and b else None)
