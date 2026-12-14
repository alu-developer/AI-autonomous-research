import json, collections, re, numpy as np
B='/tmp/sb_audit/study/'; M=B+'raw/main/gpt-5.4-nano-2026-03-17/'
rd=lambda p:[json.loads(l) for l in open(p) if l.strip()]
rows=rd(M+'distances.jsonl'); resp=rd(M+'response_calls.jsonl')
ANS=re.compile(r"(?i:answer)\s*\**\s*[:：]\s*\**\s*\(?([A-J])\b")
na=collections.Counter(); two=[]
for r in resp:
    m=list(ANS.finditer(r['text']))
    if not m: na[(r['family'],r['condition'])]+=1; print('NA',r['condition'],repr(r['text'][-200:]))
    if len(m)==2: two.append(r)
print(na)
for r in two[:19]: print('TWO',r['condition'],[ (x.group(0),x.group(1)) for x in ANS.finditer(r['text'])], repr(r['text'][-150:]))
