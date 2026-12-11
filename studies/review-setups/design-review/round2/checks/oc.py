import numpy as np
rng = np.random.default_rng(7); S = 20000
F = [0.95]*6; N = [0.85]*4; R = [0.6, 0.85, 0.8, 0.4, 0.85]   # P1,P2,S1,S2,S3
base = np.array(F+N+R)
def draw(p, src=None, c=0.0):
    x = rng.random(len(p)) < p
    if src is not None:
        m = rng.random(len(p)) < c; x = np.where(m, src, x)
    return x
def run(pO, pS, cAB=0.5, cAO=0.25, qO=0.7, qS=0.7):
    out = {"O+S": 0, "trade-off": 0, "2xOpus": 0, "none": 0}; ceil = 0; fa_d = []
    for _ in range(S):
        A = draw(pO); B = draw(pO, A, cAB); O = draw(np.clip(pS, 0, 1), A, cAO)
        fp = (A | B).sum(); fo = ((A | O).sum() + (B | O).sum()) / 2; d = fo - fp
        fA = rng.random(6) < qO; fB = rng.random(6) < qO; fO = rng.random(6) < qS
        dfa = ((fA | fO).sum() + (fB | fO).sum()) / 2 - (fA | fB).sum()
        if d >= 2 and dfa < 2: out["O+S"] += 1
        elif d >= 2: out["trade-off"] += 1
        elif d <= -2: out["2xOpus"] += 1
        else: out["none"] += 1
        ceil += fp >= 14
    return {k: round(v/S, 3) for k, v in out.items()}, round(ceil/S, 3)
print("expected single Opus recall", base.mean()*15)
for name, pS, kw in [("null (Sonnet = Opus), corr A-B .5, A-O .25", base, {}),
                     ("null, no correlation", base, dict(cAB=0, cAO=0)),
                     ("null, strong same-model corr A-B .8", base, dict(cAB=.8, cAO=.3)),
                     ("Sonnet worse by .15", base-.15, {}),
                     ("Sonnet worse by .30", base-.30, {}),
                     ("Sonnet better by .10", base+.10, {}),
                     ("Sonnet same recall, FA q .7 vs .4 (Opus noisier)", base, dict(qO=.7, qS=.4)),
                     ("Sonnet same recall, FA q .4 Opus vs .7 Sonnet", base, dict(qO=.4, qS=.7))]:
    print(name, *run(base, pS, **kw))
# lower-recall world (author's forecast ~9/15)
low = base*0.6
print("author-forecast world (single ~", round(low.sum(),1), ")")
for name, pS in [("null", low), ("Sonnet worse .15", low-.15), ("Sonnet better .15", low+.15)]:
    print(" ", name, *run(low, pS))
