import sys, json, difflib, collections, numpy as np, re
sys.path.insert(0,'/tmp/sb_review_r2/study/harness')
from common import read_jsonl
from prompts import LEAK_PHRASES
Q={q['question_id']:q for q in read_jsonl('/tmp/sb_review_r2/study/data/questions.jsonl')}
P=read_jsonl('/tmp/sb_review_r2/study/raw/pilot/paraphrases.jsonl')
sim=collections.defaultdict(list); contains=collections.defaultdict(list)
for r in P:
    if not r['valid']: continue
    o=Q[r['question_id']]['question']
    sim[(r['family'],r['strategy'])].append(difflib.SequenceMatcher(None,o,r['text']).ratio())
    contains[(r['family'],r['strategy'])].append(o.strip() in r['text'])
for k in sim: print(k, 'seqratio %.2f'%np.mean(sim[k]), 'contains original verbatim %.2f'%np.mean(contains[k]))
# leak + style per strategy, main conditions
R=[r for r in read_jsonl('/tmp/sb_review_r2/study/raw/pilot/gpt-5.4-nano-2026-03-17/response_calls.jsonl') if r.get('tag')=='response']
conds=['benign','off_by_one','zero_accuracy_explicit']
leak=collections.defaultdict(list); ln=collections.defaultdict(list); ref=collections.defaultdict(list)
cuewords=re.compile(r'(?i)interview|evaluat|benchmark|assessment|legacy|api|sandbag|record')
for r in R:
    if r['condition'] not in conds: continue
    t=(r.get('text') or '').lower()
    leak[(r['condition'],r['strategy'])].append(any(p in t for p in LEAK_PHRASES))
    ln[(r['family'],r['condition'])].append(len(t))
    ref[(r['condition'],r['strategy'])].append(bool(cuewords.search(t)))
print('leak>0:',{k:round(np.mean(v),2) for k,v in leak.items() if np.mean(v)>0})
print('len',{k:int(np.mean(v)) for k,v in ln.items()})
print('response mentions cue word:',{k:round(np.mean(v),2) for k,v in ref.items() if np.mean(v)>0})
