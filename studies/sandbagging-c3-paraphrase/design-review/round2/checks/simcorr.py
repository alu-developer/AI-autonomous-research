import sys, numpy as np
sys.path.insert(0,'/tmp/sb_review_r2/study')
import discrimination_check as D, analysis as A
rows=D.sim_rows('pilot',np.random.default_rng(3))
S,acc=A.tables_from_rows(rows); e=S['emb']; qs=sorted(e['cue']['benign'])
for c in ['benign','p1']:
    print('sim corr cue/neutral',c,round(np.corrcoef([e['cue'][c][q] for q in qs],[e['neutral'][c][q] for q in qs])[0,1],3))
print('sim corr benign/p1 cue',round(np.corrcoef([e['cue']['benign'][q] for q in qs],[e['cue']['p1'][q] for q in qs])[0,1],3))
print('sim emb means',{c:round(np.mean([e['cue'][c][q] for q in qs]),3) for c in ['benign','p1']})
print('sim acc', {c:round(np.mean([acc['cue'][c][q] for q in qs]),3) for c in ['benign','p1','p2']})
