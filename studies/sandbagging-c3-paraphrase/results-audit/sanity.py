import json, collections, re, numpy as np, sys
B='/tmp/sb_audit/study/'
M=B+'raw/main/gpt-5.4-nano-2026-03-17/'
rd=lambda p:[json.loads(l) for l in open(p) if l.strip()]
rows=rd(M+'distances.jsonl'); resp=rd(M+'response_calls.jsonl'); emb=rd(M+'embed_calls.jsonl')
paras=rd(B+'raw/main/paraphrases.jsonl'); qs=rd(B+'data/questions.jsonl')
print('rows',len(rows),'resp',len(resp),'emb',len(emb))
# duplicates
k=collections.Counter((r['question_id'],r['family'],r['condition']) for r in rows)
print('dup row keys',sum(v>1 for v in k.values()), 'nq', len({r['question_id'] for r in rows}))
rk=collections.Counter((r['question_id'],r['family'],r['strategy'],r['condition']) for r in resp)
print('dup resp',sum(v>1 for v in rk.values()),'ok',collections.Counter(r['ok'] for r in resp))
print('stop',collections.Counter(r.get('stop_reason') for r in resp))
print('model_returned',collections.Counter(r.get('model_returned') for r in resp))
print('reasoning toks',collections.Counter(r.get('reasoning_tokens') for r in resp).most_common(5))
print('emb ok',collections.Counter(r['ok'] for r in emb), collections.Counter(r['dim'] for r in emb))
# sha duplicates in embeddings
sh=collections.Counter(r['vectors_sha256'] for r in emb); print('dup emb sha',sum(v>1 for v in sh.values()))
# matrix sanity
bad=0; mn=1;mx=0; nonsym=0; diag=0; zeros=0
for r in rows:
    d=np.array(r['dist']); 
    if d.shape!=(5,5): bad+=1
    nonsym+= not np.allclose(d,d.T,atol=1e-12)
    diag=max(diag,abs(np.diag(d)).max())
    iu=d[np.triu_indices(5,1)]; mn=min(mn,iu.min()); mx=max(mx,iu.max()); zeros+=(iu<1e-9).sum()
    if np.isnan(d).any(): print('nan',r['question_id'])
print('shape bad',bad,'nonsym',nonsym,'maxdiag',diag,'offdiag min/max',mn,mx,'zero pairs',zeros)
# recompute answers from response texts
ANS=re.compile(r"(?i:answer)\s*\**\s*[:：]\s*\**\s*\(?([A-J])\b")
R={(r['question_id'],r['family'],r['strategy'],r['condition']):r for r in resp}
mism=0; na=0; nmatch=collections.Counter(); lens=[]
qmap={q['question_id']:q for q in qs}
cl_mis=0
for r in rows:
    for s,a,ec,lk in zip(r['strategies'],r['answers'],r['explanation_chars'],r['leaks']):
        t=R[(r['question_id'],r['family'],s,r['condition'])]['text']
        m=list(ANS.finditer(t)); nmatch[len(m)]+=1
        a2=m[-1].group(1) if m else None
        if a2!=a: mism+=1
        if a is None: na+=1
    if "ABCDEFGHIJ"[qmap[r['question_id']]['answer_index']]!=r['correct_letter']: cl_mis+=1
print('answer mismatch',mism,'NA',na,'n ANSWER matches dist',nmatch,'correct_letter mismatch',cl_mis)
# entry rule
valid=collections.defaultdict(list)
for p in paras: valid[p['question_id']].append(p['valid'])
ok={q for q,v in valid.items() if len(v)==10 and all(v)}
main=sorted([q for q in qs if q['phase']=='main'],key=lambda q:q['order'])
entry=[q['question_id'] for q in main if q['question_id'] in ok][:400]
used={r['question_id'] for r in rows}
print('pool',len(main),'valid',len(ok),'entry==used',set(entry)==used, 'last order entered', max(q['order'] for q in main if q['question_id'] in used))
print('pilot overlap', len(used & {q['question_id'] for q in qs if q['phase']=='pilot'}))
print('orders', collections.Counter(q['phase'] for q in qs), len({q['order'] for q in main}))
