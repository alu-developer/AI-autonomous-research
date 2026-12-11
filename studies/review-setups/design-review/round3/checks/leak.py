import json, random, string, itertools
P='/tmp/rs-dr4/packet/harness/'
pmap=json.load(open(P+'packet_map.json')); order=json.load(open(P+'run_order.json'))
rnd=random.Random(778); used=set(); rmap={}
for code,p in sorted(pmap.items()):
    for arm in ("SELF","FRESH-A","FRESH-B","OTHER"):
        while True:
            rid="".join(rnd.choice(string.ascii_lowercase+string.digits) for _ in range(6))
            if rid not in used: used.add(rid); break
        "".join(rnd.choice(string.ascii_lowercase) for _ in range(5))
        rmap[rid]=(arm,p['base'],p['version'])
print(len(order), len(rmap), set(order)==set(rmap))
batches=[order[i:i+8] for i in range(0,len(order),8)]
twin=same=0
for bi,b in enumerate(batches):
    items=[rmap[r] for r in b]
    for (x,y) in itertools.combinations(items,2):
        if x[1]==y[1] and x[2]!=y[2]: twin+=1; print("batch",bi,"twin:",x,y)
        if x[1]==y[1] and x[2]==y[2]: same+=1
print("twin pairs concurrent:",twin,"same-packet pairs concurrent:",same)
# reviews exposed to a concurrent twin
exp=set()
for b in batches:
    for r in b:
        if any(rmap[s][1]==rmap[r][1] and rmap[s][2]!=rmap[r][2] for s in b if s!=r): exp.add(r)
print("reviews with a concurrent twin packet on disk:",len(exp),"of",len(order))
