"""After all reviews: build reviews/review_map.json (arm, packet, cost, outside-file flag) from review_map_full.json and the run log,
reduce each review to its Problems and Verdict sections (reviews/reduced/<rid>.md), and extract verdicts mechanically to scoring/verdicts.csv.
Usage: python harness/extract.py   (reads reviews/raw/<rid>/review.md and reviews/run_log.json)"""
import csv, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", "reviews")


def section(text, name):
    m = re.search(r"^##\s*" + name + r".*?$(.*?)(?=^##\s|\Z)", text, re.S | re.M | re.I)
    return m.group(1).strip() if m else ""


def verdict_of(text):
    v = section(text, "Verdict").lower()
    # Audit fix (2026-12-11): take the verdict keyword that appears first, not the first in a fixed list.
    hits = [(v[:200].find(k), k) for k in ("run as is", "run after fixes", "redesign") if k in v[:200]]
    return min(hits)[1] if hits else "unparsed"


def main():
    full = json.load(open(os.path.join(R, "review_map_full.json"))); log = json.load(open(os.path.join(R, "run_log.json")))
    rmap, rows = {}, []
    os.makedirs(os.path.join(R, "reduced"), exist_ok=True); os.makedirs(os.path.join(HERE, "..", "scoring"), exist_ok=True)
    for rid, v in full.items():
        p = os.path.join(R, "raw", rid, "review.md")
        if not os.path.exists(p): continue
        text = open(p).read(); L = log.get(rid, {})
        rmap[rid] = {"arm": v["arm"], "packet": v["packet"], "tokens": L.get("tokens"), "seconds": L.get("seconds"), "outside_files": L.get("outside_files", False)}
        open(os.path.join(R, "reduced", f"{rid}.md"), "w").write(f"# Review {rid}\n\n## Problems\n{section(text, 'Problems')}\n\n## Verdict\n{section(text, 'Verdict')}\n")
        rows.append([rid, verdict_of(text)])
    json.dump(rmap, open(os.path.join(R, "review_map.json"), "w"), indent=1)
    with open(os.path.join(HERE, "..", "scoring", "verdicts.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["review_id", "verdict"]); w.writerows(rows)
    print(len(rmap), "reviews;", sum(r[1] == "unparsed" for r in rows), "verdicts unparsed (set by hand from the Verdict section, logged in deviations.md)")


if __name__ == "__main__":
    main()
