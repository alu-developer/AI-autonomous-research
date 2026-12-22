"""Folders for blind reviewers and judges, and collection of what they wrote.

    runs.py reviews <text_dir> <run_dir>    one folder per review, opaque names; writes <run_dir>/map.json
    runs.py judges  <bench> <run_dir>       judge folders for every copy with both reviews present
    runs.py collect <run_dir> <results_dir> verdicts.json and flags.json for analysis.py
"""
import hashlib
import json
import random
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPTS = HERE.parent / "prompts"
ARMS = ("plain", "framework")
HEADINGS = ("## Major issues", "## Minor issues", "## Very minor issues")
VERDICTS = ("CONFIRMED_ISSUE", "FP", "AMBIGUOUS")


def opaque(*parts):
    return hashlib.sha256(("rb20261222|" + "|".join(parts)).encode()).hexdigest()[:10]


def reviews(text, run):
    out = {}
    for paper in sorted(p.name for p in text.iterdir()):
        for copy in ("v0", "v1", "v2", "v3"):
            for arm in ARMS:
                rid = opaque(paper, copy, arm)
                d = run / "r" / rid
                d.mkdir(parents=True, exist_ok=True)
                shutil.copy(text / paper / copy / "paper.tex", d / "paper.tex")
                head = (PROMPTS / "scaffold.txt").read_text().format(
                    paper=d / "paper.tex", folder=d, fetch=run / "arxiv_fetch.py", out=d / "review.md")
                (d / "task.md").write_text(head + (PROMPTS / f"arm_{arm}.txt").read_text())
                out[rid] = dict(paper=paper, copy=copy, arm=arm)
    shutil.copy(HERE / "arxiv_fetch.py", run / "arxiv_fetch.py")
    return out


def check_review(md):
    """The headings both prompts demand, in order; raises otherwise (counts as a failed run)."""
    pos = [m.start() if (m := re.search("^" + re.escape(h) + r"\s*$", md, re.M | re.I)) else -1 for h in HEADINGS]
    if -1 in pos or pos != sorted(pos):
        raise ValueError(f"headings missing or out of order: {pos}")
    return pos


def major_issues(md):
    """Numbered items of the Major section. Sub-lists stay inside their item."""
    a, b, _ = check_review(md)
    body = md[a:b].split("\n", 1)[1]
    parts = re.split(r"^(?:#{3,4}\s*|\*\*)?(\d+)[.)]\s*", body, flags=re.M)
    items, want = [], 1
    for num, text in zip(parts[1::2], parts[2::2]):
        if int(num) == want:
            items.append(text.strip()); want += 1
        elif items:
            items[-1] += f"\n{num}. {text.strip()}"
    if not items and not re.search(r"_?No\b.*reported", body, re.I):
        raise ValueError("major section has text but no numbered items")
    return items


def judges(bench, run, mapping):
    by = {}
    for rid, m in mapping.items():
        by.setdefault((m["paper"], m["copy"]), {})[m["arm"]] = (run / "r" / rid / "review.md").read_text()
    index = {}
    for (paper, copy), rev in sorted(by.items()):
        jid = opaque("judge", paper, copy)
        d = run / "j" / jid
        d.mkdir(parents=True, exist_ok=True)
        rng = random.Random(jid)
        if copy == "v0":
            flags = [dict(arm=a, text=t) for a in ARMS for t in major_issues(rev[a])]
            rng.shuffle(flags)
            shutil.copy(run / "r" / opaque(paper, copy, "plain") / "paper.tex", d / "paper.tex")
            (d / "flags.json").write_text(json.dumps([dict(id=i, issue=f["text"]) for i, f in enumerate(flags)], indent=1))
            index[jid] = dict(kind="flags", paper=paper, arms=[f["arm"] for f in flags])
            task, rules = "flag_judge.txt", "flag_rules.txt"
        else:
            order = list(ARMS)
            rng.shuffle(order)
            for label, arm in zip("XY", order):
                check_review(rev[arm])
                (d / f"review_{label}.md").write_text(rev[arm])
            inj = json.loads((bench / "data" / paper / copy / "injections.json").read_text())
            keep = ("module", "severity", "file_path", "original_text", "injected_text", "rationale",
                    "ground_truth_description", "truth")
            (d / "errors.json").write_text(json.dumps([{k: x[k] for k in keep if k in x} for x in inj], indent=1))
            index[jid] = dict(kind="errors", paper=paper, copy=copy, X=order[0], Y=order[1],
                              errors=[[x["module"], x["severity"]] for x in inj])
            task, rules = "judge.txt", "judge_rules.txt"
        (d / "task.md").write_text((PROMPTS / task).read_text().format(folder=d, rules=(PROMPTS / rules).read_text()))
    return index


def collect(run, index):
    verdicts, flags = [], []
    for jid, m in sorted(index.items()):
        d = run / "j" / jid
        if m["kind"] == "errors":
            got = json.loads((d / "verdicts.json").read_text())
            for label in "XY":
                if [[e["module"], e["severity"]] for e in got[label]] != m["errors"]:
                    raise ValueError(f"{jid} {label}: errors missing or reordered")
                for e in got[label]:
                    if not isinstance(e["detected"], bool):
                        raise ValueError(f"{jid} {label}: detected is not true/false")
                    verdicts.append(dict(paper=m["paper"], copy=m["copy"], arm=m[label], **e))
        else:
            got = {int(e["id"]): e for e in json.loads((d / "flag_verdicts.json").read_text())}
            if sorted(got) != list(range(len(m["arms"]))):
                raise ValueError(f"{jid}: flag ids do not match")
            for i, arm in enumerate(m["arms"]):
                if got[i]["verdict"] not in VERDICTS:
                    raise ValueError(f"{jid}: bad verdict {got[i]['verdict']}")
                flags.append(dict(got[i], paper=m["paper"], arm=arm))
    return verdicts, flags


if __name__ == "__main__":
    cmd, a, b = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    dump = lambda p, x: p.write_text(json.dumps(x, indent=1))
    if cmd == "reviews":
        dump(b / "map.json", reviews(a, b))
    elif cmd == "judges":
        dump(b / "judges.json", judges(a, b, json.loads((b / "map.json").read_text())))
    elif cmd == "collect":
        v, f = collect(a, json.loads((a / "judges.json").read_text()))
        dump(b / "verdicts.json", v); dump(b / "flags.json", f)
    else:
        sys.exit(__doc__)
