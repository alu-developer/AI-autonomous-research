import json, sys, os
sys.path.insert(0, os.getcwd())
from multiprocessing import Pool
import run_q3_rerun as R
PLAN={("indep",0.0):400,("corr",0.0):100,("corr",0.01):100,("anti",0.0):100,("indep",0.01):100,("anti",0.01):100}
jobs=[(c,l,91000+i) for (c,l),n in PLAN.items() for i in range(n)]
if __name__=="__main__":
    with Pool(4) as p, open('/tmp/rv2/hb3x/scratch/fresh.jsonl','w') as f:
        for r in p.imap(R.one, jobs, chunksize=10): f.write(json.dumps(r)+"\n")
