"""Stage the blind scoring and adjudication folders outside the repository (after all reviews).
Usage: python harness/stage_scoring.py OUT_DIR
OUT_DIR/scoring/: key.md (flaw table and rules, without the Adjudication section) and one folder per flawed base and Q packet with its reduced reviews.
OUT_DIR/adj_A|B|C/: rules.md (the Adjudication rule paragraph of key.md, verbatim) and d1..d5, each with one design's files and its reduced reviews,
in an order shuffled per adjudicator (seeded), so folder names reveal neither base nor version."""
import json, os, random, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); import build_packets as bp
BASE = {b.split("-")[0]: b for b in bp.BASES}
ASSIGN = {"A": [("B1", "clean"), ("B2", "flawed"), ("B3", "clean"), ("B4", "flawed"), ("q1", "real")],
          "B": [("B1", "flawed"), ("B2", "clean"), ("B5", "clean"), ("B6", "flawed"), ("q2", "real")],
          "C": [("B3", "flawed"), ("B4", "clean"), ("B5", "flawed"), ("B6", "clean"), ("q3", "real")]}

def reviews_of(base, version):
    pmap = json.load(open(os.path.join(HERE, "packet_map.json"))); rmap = json.load(open(os.path.join(ROOT, "reviews", "review_map.json")))
    code = [c for c, v in pmap.items() if v["base"].lower() == base.lower() and v["version"] == version][0]
    return [rid for rid, v in rmap.items() if v["packet"] == code]

def design_files(base, version, dst):
    if base.startswith("q"):
        src = os.path.join(bp.QDIR, base)
        for f in os.listdir(src): shutil.copy(os.path.join(src, f), dst)
    else:
        bp.write_version(BASE[base], version, dst)

def main(out):
    key = open(os.path.join(ROOT, "materials", "key.md")).read()
    adj = key[key.index("## Adjudication"):]
    rules = adj.split("\n", 1)[1].strip().split("\n\n")[0]
    red = os.path.join(ROOT, "reviews", "reduced")
    s = os.path.join(out, "scoring"); os.makedirs(os.path.join(s, "out"), exist_ok=True)
    open(os.path.join(s, "key.md"), "w").write(key[:key.index("## Adjudication")])
    for b in list(BASE) + ["q1", "q2", "q3"]:
        ver = "real" if b.startswith("q") else "flawed"; d = os.path.join(s, b.upper()); os.makedirs(d, exist_ok=True)
        for rid in reviews_of(b, ver): shutil.copy(os.path.join(red, rid + ".md"), d)
    rnd = random.Random(20261210); log = {}
    for a, items in ASSIGN.items():
        items = items[:]; rnd.shuffle(items); top = os.path.join(out, f"adj_{a}")
        os.makedirs(os.path.join(top, "out"), exist_ok=True); os.makedirs(os.path.join(top, "checks"), exist_ok=True)
        open(os.path.join(top, "rules.md"), "w").write(rules + "\n")
        for i, (b, v) in enumerate(items, 1):
            d = os.path.join(top, f"d{i}"); os.makedirs(d, exist_ok=True); design_files(b, v, d)
            for rid in reviews_of(b, v): shutil.copy(os.path.join(red, rid + ".md"), d)
            log[f"{a}/d{i}"] = f"{b} {v}"
    json.dump(log, open(os.path.join(HERE, "adjudication_map.json"), "w"), indent=1); print(log)

if __name__ == "__main__":
    main(sys.argv[1])
