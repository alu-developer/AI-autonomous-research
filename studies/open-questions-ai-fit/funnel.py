"""Apply the frozen candidate definition (spec.md) to items.csv. Run: python funnel.py"""
import csv, collections, sys
CAP = {"T1":"near","T2":"near","T3":"partial","T4":"partial","T5":"near","T6":"near","T7":"partial",
       "T8":"near","T9":"partial","T10":"partial","T11":"unknown","T12":"unknown"}  # from capability-map.md
# G5 check, done only for items that pass every other filter (see report.md, section G5)
ANS = {k:"partly" for k in ["S3-2.1","S3-2.2","S3-2.3","S3-3.1","S3-4.2","S3-5.2","S4-01","S4-06","S4-08","S4-09","S4-16","S4-18"]}
def run(cap=CAP, req_min=1, verbose=True, strict=True):
    rows = list(csv.DictReader(open("items.csv", encoding="utf-8")))
    steps = [("CHK>=2", lambda r: int(r["CHK"]) >= 2), ("DO=yes", lambda r: r["DO"] == "yes"),
             ("IMP>=2", lambda r: int(r["IMP"]) >= 2), (f"REQ>={req_min}", lambda r: int(r["REQ"]) >= req_min),
             ("HARM=pass", lambda r: r["HARM"] == "pass"), ("CAP near/above", lambda r: cap[r["TT"]] in ("near","above"))]
    alive = rows; out = []
    for name, f in steps:
        alive = [r for r in alive if f(r)]; out.append((name, len(alive)))
    missing = [r["id"] for r in alive if r["id"] not in ANS]
    if not strict: return len(alive)  # sensitivity: count before G5
    assert not missing, f"G5 not checked for {missing}"
    good = [r for r in alive if ANS[r["id"]] != "answered"]
    out.append(("ANS!=answered", len(good)))
    if verbose:
        print("items", len(rows))
        for n, k in out: print(f"  after {n:15s} {k}")
        src = collections.Counter(r["source"] for r in rows); gs = collections.Counter(r["source"] for r in good)
        for s in src: print(f"  {s:28s} {src[s]:3d} items, {gs[s]} good")
        rank = sorted(good, key=lambda r: (-int(r["IMP"]), -int(r["REQ"]), -int(r["CHK"])))
        for r in rank: print("  ", r["id"], r["CHK"], r["item"])
    return len(good)
if __name__ == "__main__":
    n = run()
    print("STOP RULE:", "direction dropped (<5)" if n < 5 else f"continue ({n} >= 5)")
    print("Sensitivity (not preregistered):")
    print("  T6 rated partial ->", run({**CAP, "T6":"partial"}, verbose=False))
    print("  REQ>=2 required ->", run(req_min=2, verbose=False))
    print("  T3,T4,T9,T10 rated near ->", run({**CAP, "T3":"near","T4":"near","T9":"near","T10":"near"}, verbose=False, strict=False), "(before the G5 check)")
