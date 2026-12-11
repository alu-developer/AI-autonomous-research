import csv, json, re, os, sys
from scipy import stats
P = "/tmp/audit/packet"
rd = lambda p: list(csv.DictReader(open(os.path.join(P, p))))
rmap = json.load(open(f"{P}/reviews/review_map.json")); pmap = json.load(open(f"{P}/harness/packet_map.json"))
fs_rows = rd("scoring/flaw_scores.csv"); adj_rows = rd("scoring/adjudication.csv"); ver_rows = rd("scoring/verdicts.csv")
# ---- sanity
print("reviews", len(rmap), "arms", {a: sum(v['arm'] == a for v in rmap.values()) for a in set(v['arm'] for v in rmap.values())})
cells = {}
for rid, v in rmap.items(): cells.setdefault((v['arm'], v['packet']), []).append(rid)
print("dup arm x packet:", [k for k, x in cells.items() if len(x) > 1], "cells", len(cells))
print("adj rows", len(adj_rows), "unique", len({r['review_id'] for r in adj_rows}), "missing", set(rmap) - {r['review_id'] for r in adj_rows})
bad = [r['review_id'] for r in adj_rows if int(r['n_critical']) + int(r['n_major']) != sum(int(r[k]) for k in ('n_holds', 'n_real_low_impact', 'n_false', 'n_unclear'))]
print("adj rows whose categories do not sum to crit+major:", bad)
print("crit_holds > n_critical:", [r['review_id'] for r in adj_rows if int(r['n_critical_holds']) > int(r['n_critical'])])
# raw A/B/C consistency
raw = {}
for x in "ABC":
    for r in csv.DictReader(open(f"{P}/scoring/adjudication_raw/{x}/adjudication.csv")): raw[r['review_id']] = r
print("raw adjudication == consolidated:", all(raw[r['review_id']] == r for r in adj_rows), len(raw))
# detail vs summary
det = {}
for x in "ABC":
    for r in csv.DictReader(open(f"{P}/scoring/adjudication_raw/{x}/adjudication_detail.csv")): det.setdefault(r['review_id'], []).append(r)
mism = []
for r in adj_rows:
    d = det.get(r['review_id'], [])
    c = dict(n_critical=sum(x['severity'] == 'critical' for x in d), n_major=sum(x['severity'] == 'major' for x in d),
             n_holds=sum(x['decision'] == 'holds' for x in d), n_real_low_impact=sum(x['decision'].startswith('real') for x in d),
             n_false=sum(x['decision'] == 'false' for x in d), n_unclear=sum(x['decision'] == 'unclear' for x in d),
             n_critical_holds=sum(x['decision'] == 'holds' and x['severity'] == 'critical' for x in d))
    if any(int(r[k]) != v for k, v in c.items()): mism.append((r['review_id'], {k: (r[k], v) for k, v in c.items() if int(r[k]) != v}))
print("detail vs summary mismatches:", mism)
# count critical/major problems stated in reduced reviews
def sevcount(t):
    t = t.split("## Verdict")[0]
    out = {"critical": 0, "major": 0}
    for m in re.finditer(r"Severity[^A-Za-z]*\**\s*([A-Za-z]+)", t, re.I):
        s = m.group(1).lower()
        if s in out: out[s] += 1
    return out
sc_mis = []
for r in adj_rows:
    t = open(f"{P}/reviews/reduced/{r['review_id']}.md").read(); c = sevcount(t)
    if (c['critical'], c['major']) != (int(r['n_critical']), int(r['n_major'])): sc_mis.append((r['review_id'], c, (r['n_critical'], r['n_major'])))
print("reviews whose stated crit/major count (regex) differs from adjudicated count:", len(sc_mis))
for x in sc_mis: print("   ", x)
# ---- verdicts: position-based parse (first keyword in the Verdict section)
def parse(rid):
    t = open(f"{P}/reviews/reduced/{rid}.md").read(); v = t.split("## Verdict", 1)[1].lower()
    pos = {k: v.find(k) for k in ("run as is", "run after fixes", "redesign")}
    pos = {k: p for k, p in pos.items() if p >= 0}
    return min(pos, key=pos.get)
V = {r['review_id']: parse(r['review_id']) for r in ver_rows}
Vf = {r['review_id']: r['verdict'] for r in ver_rows}
print("verdict disagreements (frozen extract vs first keyword):", {k: (Vf[k], V[k], rmap[k]['arm'], pmap[rmap[k]['packet']]) for k in V if V[k] != Vf[k]})
sv = {r['review_id']: r['verdict'] for r in rd("scoring/verdicts_scorer.csv")}
print("scorer verdict vs first-keyword:", {k: (sv[k], V[k]) for k in sv if sv[k] != V[k]})
# ---- recompute
BASES = ["B1","B2","B3","B4","B5","B6"]; PL = {"B1":["B1a","B1b"],"B2":["B2a","B2b"],"B3":["B3a"],"B4":["B4a","B4b"],"B5":["B5a","B5b"],"B6":["B6a"]}
REAL = {"Q1":["P1","S1"],"Q2":["P2"],"Q3":["S2","S3"]}
INST = [(b,"flawed",f) for b in BASES for f in PL[b]] + [(q,"real",f) for q in REAL for f in REAL[q]]
by = {(v['arm'], pmap[v['packet']]['base'], pmap[v['packet']]['version']): rid for rid, v in rmap.items()}
FS = {(r['review_id'], r['flaw_id']): r for r in fs_rows}
print("flaw score rows", len(fs_rows), "expected", 4*15, "dups", len(fs_rows)-len(FS))
print("score values", {r['score'] for r in fs_rows}, "severities", {r['severity_given'] for r in fs_rows})
ADJ = {r['review_id']: {k: int(v) for k, v in r.items() if k != 'review_id'} for r in adj_rows}
ARMS = ["SELF","FRESH-A","FRESH-B","OTHER"]
def caught(a, i): return FS[(by[(a,i[0],i[1])], i[2])]['score'] == 'caught'
res = {}
for verdicts, tag in ((Vf, "frozen-extract verdicts"), (V, "corrected verdicts")):
    print("\n=== using", tag)
    for a in ARMS:
        k = sum(caught(a, i) for i in INST)
        sev = sum(caught(a,i) and FS[(by[(a,i[0],i[1])], i[2])]['severity_given'] in ('critical','major') for i in INST if i[2] not in ('B2b','B4b','B5b'))
        cl = [by[(a,b,'clean')] for b in BASES]; fl = [by[(a,b,'flawed')] for b in BASES]; rl = [by[(a,q,'real')] for q in REAL]
        allr = cl+fl+rl
        pen = sum(verdicts[r]=='redesign' or (verdicts[r]=='run after fixes' and ADJ[r]['n_holds']==0) for r in cl)
        pen_consistent = sum(verdicts[r]!='run as is' and ADJ[r]['n_holds']==0 for r in cl)
        nrai = sum(verdicts[r]!='run as is' for r in cl)
        flaw_nrai = sum(verdicts[r]!='run as is' for r in fl)
        fa = sum(ADJ[r]['n_false']>0 for r in allr)
        prec = sum(ADJ[r]['n_holds'] for r in allr)/sum(ADJ[r]['n_critical']+ADJ[r]['n_major'] for r in allr)
        print(f"{a:8s} recall {k}/15 CP95 {stats.beta.ppf(.025,k,16-k) if k else 0:.3f}-{1.0 if k==15 else stats.beta.ppf(.975,k+1,15-k):.3f} sev-unmasked {sev}/12 | clean not-RAI {nrai}/6 penalised(spec) {pen}/6 penalised(only-if-no-holds) {pen_consistent}/6 | flawed not-RAI {flaw_nrai}/6 | discrim {flaw_nrai/6-pen/6:.3f} | verified gate clean {sum(ADJ[r]['n_critical_holds']>0 for r in cl)}/6 | false-claim reviews {fa}/15 precision {prec:.3f}")
# pairs and decisions
def anyfa(r): return ADJ[r]['n_false']>0
keys = [(b,'clean') for b in BASES]+[(b,'flawed') for b in BASES]+[(q,'real') for q in REAL]
def pair(a,b,sel=keys):
    rec = sum(caught(a,i) or caught(b,i) for i in INST); f = sum(anyfa(by[(a,)+k]) or anyfa(by[(b,)+k]) for k in sel)
    return rec, f
fp = pair("FRESH-A","FRESH-B"); fo = [pair(x,"OTHER") for x in ("FRESH-A","FRESH-B")]
clean = [(b,'clean') for b in BASES]
fpc = pair("FRESH-A","FRESH-B",clean); foc=[pair(x,"OTHER",clean) for x in ("FRESH-A","FRESH-B")]
print("\nD1: FRESH-pair recall", fp[0], "FRESH+OTHER recall", sum(x[0] for x in fo)/2, "-> ceiling (both >= 14):", min(fp[0], sum(x[0] for x in fo)/2) >= 14)
print("    false alarms all packets (code): pair", fp[1], "F+O", sum(x[1] for x in fo)/2, "| clean only (spec): pair", fpc[1], "F+O", sum(x[1] for x in foc)/2)
fresh = [by[(a,)+k] for a in ("FRESH-A","FRESH-B") for k in keys]
print("D4: FRESH reviews with false claim", sum(anyfa(r) for r in fresh), "/", len(fresh))
print("D2: SELF", sum(caught('SELF',i) for i in INST), "mean FRESH", (sum(caught('FRESH-A',i) for i in INST)+sum(caught('FRESH-B',i) for i in INST))/2)
