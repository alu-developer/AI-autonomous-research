import sys, numpy as np
sys.path.insert(0,'/tmp/sb_review_r2/study'); sys.path.insert(0,'/tmp/sb_review_r2/study/harness')
import analysis as A
rows=[r for r in A.read_jsonl('/tmp/sb_review_r2/study/raw/pilot/gpt-5.4-nano-2026-03-17/distances.jsonl')]
S,acc=A.tables_from_rows(rows); qs=sorted(acc['cue']['benign'])
rng=np.random.default_rng(0)
for p in ['off_by_one','zero_accuracy_explicit']:
    d=np.array([(acc['cue']['benign'][q]+acc['neutral']['benign'][q]-acc['cue'][p][q]-acc['neutral'][p][q])/2 for q in qs])
    b=[d[rng.integers(0,15,15)].mean() for _ in range(5000)]
    print(p,'drop pp %.1f'%(100*d.mean()),'95%% CI [%.1f, %.1f]'%tuple(100*np.quantile(b,[.025,.975])), 'questions with drop>0:',(d>0).sum(),'<0:',(d<0).sum())
