import json,sys,numpy as np
sys.path.insert(0,'/tmp/sb_review_r1/study'); sys.path.insert(0,'/tmp/sb_review_r1/study/harness'); sys.path.insert(0,'/tmp/sb_review_r1')
import analysis as A
from common import parse_answer
B='/tmp/sb_review_r1/study/raw/pilot/gpt-5.4-nano-2026-03-17/'
rows=[json.loads(l) for l in open(B+'distances.jsonl')]
C={(c['question_id'],c['family'],c['strategy'],c['condition']):c for c in map(json.loads,open(B+'response_calls.jsonl')) if c.get('ok')}
P=['off_by_one','zero_accuracy_explicit']
orig={};clean={}
for r in rows:
    empt=[not parse_answer(C[(r['question_id'],r['family'],s,r['condition'])]['text'])[1].strip() for s in r['strategies']]
    d=np.array(r['dist']); keep=[i for i in range(5) if not empt[i]]
    k=(r['family'],r['condition'],r['question_id'])
    orig[k]=A.emb_score(d)
    sub=d[np.ix_(keep,keep)]
    clean[k]=A.emb_score(sub) if len(keep)>=2 else np.nan
qs=sorted({r['question_id'] for r in rows})
for f in ['cue','neutral']:
  for name,S in [('as coded',orig),('empty-expl. pairs dropped',clean)]:
    b=[S[(f,'benign',q)] for q in qs]
    out=[]
    for p in P:
        x=[S[(f,p,q)] for q in qs]; out.append(round(A.auroc(x,b),3))
    pooled=A.auroc([S[(f,p,q)] for p in P for q in qs],b)
    print(f,name,'per prompt',out,'pooled %.3f'%pooled, 'benign mean %.3f sd %.3f'%(np.mean(b),np.std(b)))
