"""Exploratory (run-log.md): builds the flag-judge control folders. One-off; paths are those of the run container."""
import json,re,sys,random
from pathlib import Path
sys.path.insert(0,'/home/user/ai-autonomous-research/studies/review-benchmark/harness')
import runs
R=Path('/home/user/rb');priv=R/'priv'
sc=json.load(open('/home/user/ai-autonomous-research/studies/review-benchmark/results/scored.json'))
B=Path('/home/user/inigozubeldia/skepthical-benchmark/data')
W=lambda t:set(re.findall(r'[A-Za-z0-9.]{3,}',t.lower()))
rng=random.Random(20261222)
papers=sorted(sc['clean_papers']);rng.shuffle(papers);papers=papers[:5]
key={}
for p in papers:
    planted=[]
    for e in sc['errors']:
        if e['paper']!=p or not e['detected'] or e['module']not in('numerics','mathematics') : continue
        rid=runs.opaque(p,e['copy'],e['arm'])
        iss=[x for s,t,x in runs.issues((priv/'done'/rid/'review.md').read_text()) if s!='very minor']
        ev=W(e['matching_evidence'])
        ov=[len(ev&W(x))/max(1,len(ev)) for x in iss]
        i=max(range(len(iss)),key=lambda k:ov[k])
        planted.append((ov[i],iss[i],e))
    seen=set();pick=[]
    for o,x,e in sorted(planted,key=lambda z:-z[0]):
        k=(e['copy'],e['module'])
        if k in seen: continue
        seen.add(k);pick.append((x,e,o))
    jid=[j for j,m in json.load(open(priv/'judges.json')).items() if m['kind']=='flags' and m['paper']==p][0]
    real=[f['issue'] for f in json.load(open(priv/'j'/jid/'flags.json'))]
    rng.shuffle(real)
    fl=[('real',x,None) for x in real[:8]]+[('planted',x,dict(copy=e['copy'],module=e['module'],arm=e['arm'],severity=e['severity'],overlap=round(o,2))) for x,e,o in pick]
    rng.shuffle(fl)
    d=R/'run/ctl'/runs.opaque('ctl',p);d.mkdir(parents=True)
    P=runs.PROMPTS
    (d/'task.md').write_text((P/'flag_judge.txt').read_text().format(folder=d,rules=(P/'flag_rules.txt').read_text()))
    (d/'paper.tex').write_text((priv/'j'/jid/'paper.tex').read_text())
    (d/'flags.json').write_text(json.dumps([dict(id=i,issue=x) for i,(_,x,_2) in enumerate(fl)],indent=1))
    key[d.name]=dict(paper=p,flags=[(k,m) for k,_,m in fl])
    for x,e,o in pick:
        inj=[z for z in json.load(open(B/p/e['copy']/'injections.json')) if z['module']==e['module'] and z['severity']==e['severity']][0]
        print(p,e['copy'],e['module'],round(o,2),'\n  INJ:',inj['injected_text'][:260].replace('\n',' '),'\n  ORIG:',inj['original_text'][:260].replace('\n',' '),'\n  FLAG:',x[:450].replace('\n',' '))
json.dump(key,open(priv/'ctl_key.json','w'),indent=1);print({k:len(v['flags']) for k,v in key.items()})
