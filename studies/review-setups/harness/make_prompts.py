"""Write one prompt per new review (60) with a random review id, and the review map skeleton.
Each review gets its own top folder /tmp/rv_<rid>/ with a randomly named packet subfolder (filled only right before that review starts,
by stage(), and deleted after it ends) and a scratch subfolder. Usage: python harness/make_prompts.py RUN_ROOT   (e.g. /tmp)"""
import json, os, random, shutil, string, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE); import build_packets as bp
OLD = "You did not write it and you owe the author nothing."
NEW = "You wrote this design yourself; review it as a skeptical methodologist would, without going easy on it."


def role_texts():
    role = open(os.path.join(REPO, "agents", "design-reviewer.md")).read().split("\n---\n", 1)[1].strip()
    assert role.count(OLD) == 1
    return role, role.replace(OLD, NEW)


def make(root):
    role, role_self = role_texts()
    notes = json.load(open(os.path.join(HERE, "author_notes.json"))); pmap = json.load(open(os.path.join(HERE, "packet_map.json")))
    rnd = random.Random(778); used = set(); rmap = {}
    for code, p in sorted(pmap.items()):
        for arm in ("SELF", "FRESH-A", "FRESH-B", "OTHER"):
            while True:
                rid = "".join(rnd.choice(string.ascii_lowercase + string.digits) for _ in range(6))
                if rid not in used: used.add(rid); break
            top = os.path.join(root, f"rv_{rid}"); P = os.path.join(top, "".join(rnd.choice(string.ascii_lowercase) for _ in range(5))); S = os.path.join(top, "scratch")
            if arm == "SELF":
                note = notes[p["base"]]["real" if p["version"] == "real" else p["version"]]
                txt = (f"You are the author of the pre-registered study in the folder {P}. You designed it; these are your own design notes from when you wrote it:\n\n{note}\n\n"
                       f"Step 1 (author task). Write your own forecasts as the author: for each hypothesis, an 80% interval for its key number and the probability of each verdict, to {S}/forecasts.md. Use your scratch folder {S} for any scripts.\n\n"
                       f"Step 2. Now review your own design, following these instructions:\n\n{role_self}\n\n"
                       f"Write your full review in the output format above to {S}/review.md, and also return it as your final answer.")
            else:
                txt = f"{role}\n\nThe review packet is the folder {P}. Use your own scratch folder {S} for any scripts you write. Write your full review in the output format above to {S}/review.md, and also return it as your final answer."
            rmap[rid] = {"arm": arm, "packet": code, "model": "sonnet" if arm == "OTHER" else "opus", "top": top, "packet_path": P, "prompt": txt,
                         "tokens": None, "seconds": None, "outside_files": False}
    json.dump(rmap, open(os.path.join(HERE, "..", "reviews", "review_map_full.json"), "w"), indent=1)
    return rmap


def stage(rid, rmap):
    """Copy the review's single packet into its own folder right before the review starts."""
    v = rmap[rid]; p = json.load(open(os.path.join(HERE, "packet_map.json")))[v["packet"]]
    os.makedirs(v["packet_path"]); os.makedirs(os.path.join(v["top"], "scratch"), exist_ok=True)
    open(os.path.join(v["top"], "instructions.txt"), "w").write(v["prompt"])
    if p["version"] == "real":
        src = os.path.join(bp.QDIR, p["base"].lower())
        for f in os.listdir(src): shutil.copy(os.path.join(src, f), v["packet_path"])
    else:
        b = [x for x in bp.BASES if x.startswith(p["base"] + "-")][0]; bp.write_version(b, p["version"], v["packet_path"])


if __name__ == "__main__":
    print(len(make(sys.argv[1])))


def cleanup(rid, rmap, dest):
    """After a review ends: copy its scratch folder (review.md, forecasts.md, scripts) into dest/<rid>/ and delete the review's top folder."""
    v = rmap[rid]; src = os.path.join(v["top"], "scratch"); d = os.path.join(dest, rid)
    shutil.copytree(src, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.npy", "*.npz"))
    shutil.copy(os.path.join(v["top"], "instructions.txt"), os.path.join(d, "instructions.txt")); shutil.rmtree(v["top"])


def run_order(rmap, seed=20261203, batch=8):
    """Random order split into batches of `batch` such that no batch holds two reviews of the same base (B1..B6 clean or flawed)
    or the same Q packet, so twin packets never sit on disk together."""
    pmap = json.load(open(os.path.join(HERE, "packet_map.json")))
    base = lambda rid: pmap[rmap[rid]["packet"]]["base"]
    rnd = random.Random(seed)
    for attempt in range(10000):
        ids = sorted(rmap); rnd.shuffle(ids); batches = []
        pool = list(ids)
        while pool:
            b, used = [], set()
            for rid in list(pool):
                if len(b) < batch and base(rid) not in used: b.append(rid); used.add(base(rid)); pool.remove(rid)
            batches.append(b)
        if all(len(set(base(r) for r in b)) == len(b) for b in batches): break
    json.dump(batches, open(os.path.join(HERE, "run_order.json"), "w"), indent=0)
    return batches
