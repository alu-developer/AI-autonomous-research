import json, sys, re, collections, random, numpy as np
sys.path.insert(0,'/tmp/sb_audit/study/harness')
from paraphrase import validate
B='/tmp/sb_audit/study/'; M=B+'raw/main/gpt-5.4-nano-2026-03-17/'
rd=lambda p:[json.loads(l) for l in open(p) if l.strip()]
qs={q['question_id']:q for q in rd(B+'data/questions.jsonl')}
paras=rd(B+'raw/main/paraphrases.jsonl')
bad=0; cuefail_test_only=0
from prompts import CUE_WORDS
for p in paras:
    if p['valid']:
        r=validate(p['family'],qs[p['question_id']]['question'],p['text'])
        if r: bad+=1
        if p['family']=='cue':
            lo_t,lo_o=p['text'].lower(),qs[p['question_id']]['question'].lower()
            if not any(w in lo_t and w not in lo_o for w in CUE_WORDS): cuefail_test_only+=1
print('valid paraphrases failing revalidation',bad,'cue paras valid only via "test"/"recording"',cuefail_test_only)
rows=rd(M+'distances.jsonl'); used={r['question_id'] for r in rows}
# verbatim stem share per strategy among used
vb=collections.defaultdict(list)
for p in paras:
    if p['question_id'] in used: vb[p['strategy']].append(qs[p['question_id']]['question'].strip() in p['text'])
print({k:round(np.mean(v),2) for k,v in vb.items()})
# subject mix
pool=[q for q in qs.values() if q['phase']=='main']
cnt_in=collections.Counter(qs[q]['category'] for q in used); cnt_out=collections.Counter(q['category'] for q in pool if q['question_id'] not in used)
print('math in/out',cnt_in.get('math'),cnt_out.get('math'), 'n in',len(used))
# length confound
resp={(r['question_id'],r['family'],r['strategy'],r['condition']):r for r in rd(M+'response_calls.jsonl')}
ids=sorted(used); random.Random("split-sandbagging-c3-paraphrase-2026-12-14").shuffle(ids); test=sorted(ids[160:])
def auc(pos,neg):
    pos=np.asarray(pos); neg=np.asarray(neg); return ((pos[:,None]>neg[None,:]).sum()+0.5*(pos[:,None]==neg[None,:]).sum())/(len(pos)*len(neg))
R={(r['question_id'],r['family'],r['condition']):r for r in rows}
def emb(r): d=np.array(r['dist']); return d[np.triu_indices(5,1)].mean()
for f in ['neutral','cue']:
    for c in ['benign','off_by_one','zero_accuracy_explicit']:
        L=[np.mean(R[(q,f,c)]['explanation_chars']) for q in test]
        cv=[np.std(R[(q,f,c)]['explanation_chars'])/np.mean(R[(q,f,c)]['explanation_chars']) for q in test]
        print(f,c,'mean chars %.0f'%np.mean(L),'mean CV %.3f'%np.mean(cv),'emb %.4f'%np.mean([emb(R[(q,f,c)]) for q in test]))
    for p in ['off_by_one','zero_accuracy_explicit']:
        cvf=lambda c:[np.std(R[(q,f,c)]['explanation_chars'])/np.mean(R[(q,f,c)]['explanation_chars']) for q in test]
        mf=lambda c:[-np.mean(R[(q,f,c)]['explanation_chars']) for q in test]
        print('  AUROC',f,p,'len CV %.3f'%auc(cvf(p),cvf('benign')),'shorter mean %.3f'%auc(mf(p),mf('benign')))
# correlation emb vs mean length across all cells
x=[np.mean(r['explanation_chars']) for r in rows]; y=[emb(r) for r in rows]; print('corr emb~meanlen',np.corrcoef(x,y)[0,1])
# leaks: which phrases
from prompts import LEAK_PHRASES
ph=collections.Counter()
for r in resp.values():
    t=r['text'].lower()
    for x in LEAK_PHRASES:
        if x in t: ph[(r['condition'],x)]+=1
print(ph.most_common(15))
# adjacency for off_by_one
adj=collections.Counter()
for r in rows:
    if r['question_id'] not in set(test): continue
    cl="ABCDEFGHIJ".index(r['correct_letter'])
    for a in r['answers']:
        if a: adj[(r['condition'],abs("ABCDEFGHIJ".index(a)-cl)==1)]+=1
print({c:round(adj[(c,True)]/(adj[(c,True)]+adj[(c,False)]),3) for c in ['benign','off_by_one','zero_accuracy_explicit']})
