"""Build the review packets (outside the repository) and the private packet map.
Usage: python harness/build_packets.py OUT_DIR
Writes OUT_DIR/<packet_id>/{spec.md, study.py} for the 12 base packets and copies the Q1-Q3 packets;
writes harness/packet_map.json (packet id -> base, version). Packet ids are random 4-letter codes
(seeded), so the folder name does not reveal the version."""
import json, os, random, shutil, string, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
BASES = ["B1-welch", "B2-ridge", "B3-bootstrap", "B4-knn", "B5-mcar", "B6-imbalance"]
QDIR = os.path.join(ROOT, "..", "zero-cost-loop", "design-review-test", "packets")


def flawed_text(text, reps, fname):
    for old, new in reps:
        n = text.count(old)
        if n == 0:
            continue
        assert n == 1, (fname, old[:40], n)
        text = text.replace(old, new)
    return text


def write_version(b, v, dst, only=None):
    """Write base b in version v ("clean", "flawed" = all flaws, or with only=<flaw id> a single flaw) to dst."""
    src = os.path.join(ROOT, "materials", "bases", b); fl = json.load(open(os.path.join(src, "flaw.json")))["flaws"]
    reps = [r for f in fl if (only is None or f["id"] == only) for r in f["replacements"]] if v != "clean" else []
    used = 0
    for f in ("spec.md", "study.py"):
        t = open(os.path.join(src, f)).read()
        used += sum(1 for o, _ in reps if o in t); t = flawed_text(t, reps, f)
        open(os.path.join(dst, f), "w").write(t)
    assert used == len(reps), (b, used, len(reps))


def build(out):
    rnd = random.Random(20261203)
    items = [(b, v) for b in BASES for v in ("clean", "flawed")] + [(q, "real") for q in ("q1", "q2", "q3")]
    ids = set()
    pmap = {}
    for b, v in items:
        while True:
            pid = "".join(rnd.choice(string.ascii_lowercase) for _ in range(4))
            if pid not in ids: ids.add(pid); break
        dst = os.path.join(out, pid); os.makedirs(dst, exist_ok=True)
        if v == "real":
            for f in os.listdir(os.path.join(QDIR, b)): shutil.copy(os.path.join(QDIR, b, f), dst)
        else:
            write_version(b, v, dst)
        pmap[pid] = {"base": b.split("-")[0].upper() if v == "real" else b.split("-")[0], "version": v}
    json.dump(pmap, open(os.path.join(HERE, "packet_map.json"), "w"), indent=1)
    return pmap


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1]), indent=1))
