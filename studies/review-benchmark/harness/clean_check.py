"""Post hoc (amendment-1.md): score each arm's clean-copy review against the errors the frozen control did not cover.

  build <bench> <run> <priv>                  judge folders <run>/j/<id>/ and <priv>/clean_judges.json
  analyse <judge_dir> <priv> <scored.json>    prints the estimates with clean-copy detections counted as not found
"""
import json
import random
import sys
from pathlib import Path

import analysis
import runs


def build(bench, run, priv):
    mp = json.loads((priv / "map.json").read_text())
    papers = sorted({m["paper"] for m in mp.values()})
    index = {}
    for i, paper in enumerate(papers):
        rev = {a: (priv / "done" / runs.opaque(paper, "v0", a) / "review.md").read_text() for a in runs.ARMS}
        for copy in ("v1", "v2", "v3"):
            if copy == ("v1", "v2", "v3")[i % 3]:
                continue  # covered by the frozen control
            jid = runs.opaque("clean", paper, copy)
            d = run / "j" / jid
            d.mkdir(parents=True)
            (d / "task.md").write_text((runs.PROMPTS / "judge.txt").read_text().format(
                folder=d, rules=(runs.PROMPTS / "judge_rules.txt").read_text()))
            order = list(runs.ARMS)
            random.Random(jid).shuffle(order)
            for label, arm in zip("XY", order):
                (d / f"review_{label}.md").write_text(rev[arm])
            inj = json.loads((bench / "data" / paper / copy / "injections.json").read_text())
            keep = ("module", "severity", "file_path", "original_text", "injected_text", "rationale",
                    "ground_truth_description", "truth")
            (d / "errors.json").write_text(json.dumps([{k: x[k] for k in keep if k in x} for x in inj], indent=1))
            index[jid] = dict(kind="control", paper=paper, copy=copy, X=order[0], Y=order[1],
                              errors=[[x["module"], x["severity"]] for x in inj])
    (priv / "clean_judges.json").write_text(json.dumps(index, indent=1))
    return index


def analyse(judge_dir, priv, scored):
    index = json.loads((priv / "clean_judges.json").read_text())
    extra = runs.collect(judge_dir.parent, index)["control"]
    clean = analysis.pair(scored["control"] + extra)
    cells = analysis.pair(scored["errors"])
    if set(clean) != set(cells):
        raise ValueError(f"clean check covers {len(clean)} of {len(cells)} errors")
    strict = {k: {a: c[a] and not clean[k][a] for a in analysis.ARMS} for k, c in cells.items()}
    out = {"clean_copy_detections": {a: sum(c[a] for c in clean.values()) for a in analysis.ARMS},
           "removed_detections": {a: [list(k) for k, c in cells.items() if c[a] and clean[k][a]] for a in analysis.ARMS},
           "primary_overall": analysis.estimate(strict),
           "overall_without_citations": analysis.estimate(strict, lambda k: k[2] != "citations")}
    for m in analysis.MODULES:
        out[m] = analysis.estimate(strict, lambda k, m=m: k[2] == m)
    out["failure_modes"] = [m for m in analysis.MODULES if out[m]["interval"][1] < 0]
    return out


if __name__ == "__main__":
    cmd, args = sys.argv[1], [Path(x) for x in sys.argv[2:]]
    if cmd == "build":
        print(len(build(*args)), "judge folders")
    else:
        print(json.dumps(analyse(args[0], args[1], json.loads(args[2].read_text())), indent=1))
