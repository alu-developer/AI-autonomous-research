import sys, json, time
sys.path.insert(0,'/tmp/sb_audit/study'); 
import analysis as A
from common import read_jsonl
rows=read_jsonl('/tmp/sb_audit/study/raw/main/gpt-5.4-nano-2026-03-17/distances.jsonl')
scores,acc=A.tables_from_rows(rows)
full=set.intersection(*[set(scores['emb'][f].get(c,{})) for f in ['neutral','cue'] for c in ['benign','off_by_one','zero_accuracy_explicit']])
dev,test=A.split_ids(full)
s0=int(sys.argv[1]); n=int(sys.argv[2])
for s in range(s0,s0+n):
    t=time.time()
    for i,p in enumerate(['off_by_one','zero_accuracy_explicit']):
        r=A.primary(scores,[p],dev,test,1000,s+100_000*(i+1))
        print(s,p,r['H1'],r['H2'],[round(x,4) for x in r['ci']['recall_neutral']],[round(x,4) for x in r['ci']['delta_auroc1']],flush=True)
