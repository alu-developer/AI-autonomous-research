"""Folders for blind reviewers and judges, and collection of what they wrote.

    runs.py reviews <text_dir> <run_dir> <private_dir> <wave 0-3>   opaque folders, one copy per paper and wave
    runs.py check   <run_dir>                                       format and opened-files check of a wave
    runs.py judges  <bench> <run_dir> <private_dir>                 main, second, control and flag judges
    runs.py collect <run_dir> <private_dir> <results_dir>           scored.json for analysis.py

private_dir (map, finished reviews in done/, excluded.json) is packed away while reviewers run.
"""
import hashlib
import json
import os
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


def reviews(text, run, wave):
    """Folders for one wave: both arms of ONE copy per paper, so no reviewer can find another copy of its paper."""
    if (run / "r").exists() and any((run / "r").iterdir()):
        raise RuntimeError("archive the previous wave first")
    out = {}
    for i, paper in enumerate(sorted(p.name for p in text.iterdir())):
        copy = ("v0", "v1", "v2", "v3")[(i + wave) % 4]
        for arm in ARMS:
            rid = opaque(paper, copy, arm)
            d = run / "r" / rid
            d.mkdir(parents=True)
            shutil.copy(text / paper / copy / "paper.tex", d / "paper.tex")
            head = (PROMPTS / "scaffold.txt").read_text().format(
                paper=d / "paper.tex", folder=d, fetch=run / "arxiv_fetch.py", out=d / "review.md")
            (d / "task.md").write_text(head + (PROMPTS / f"arm_{arm}.txt").read_text())
            out[rid] = dict(paper=paper, copy=copy, arm=arm)
    shutil.copy(HERE / "arxiv_fetch.py", run / "arxiv_fetch.py")
    return out


def issues(md):
    """[(severity, tag, text)] from the three issue sections; raises if the demanded format is not met."""
    pos = [m.start() if (m := re.search("^" + re.escape(h) + r"\s*$", md, re.M | re.I)) else -1 for h in HEADINGS]
    if -1 in pos or pos != sorted(pos):
        raise ValueError(f"headings missing or out of order: {pos}")
    out = []
    for sev, a, b in zip(("major", "minor", "very minor"), pos, pos[1:] + [len(md)]):
        body = md[a:b].split("\n", 1)[1] if "\n" in md[a:b] else ""
        parts = re.split(r"^###\s*(\d+)\.\s*", body, flags=re.M)
        if parts[0].strip() and not (len(parts) == 1 and re.fullmatch(r"[_*\s]*No\b[^\n]*", parts[0].strip())):
            raise ValueError(f"{sev}: text outside numbered issues: {parts[0].strip()[:60]!r}")
        nums = [int(n) for n in parts[1::2]]
        if nums != list(range(1, len(nums) + 1)):
            raise ValueError(f"{sev}: numbering {nums}")
        for t in parts[2::2]:
            tag = re.match(r"[*_\s]*\[(citation|numerical|mathematical|general)", t, re.I)
            out.append((sev, tag.group(1).lower() if tag else "untagged", t.strip()))
    return out


def outside(folder, opened, fetchlog=""):
    """Paths a reviewer reports having opened outside its folder, and refused fetches (either voids the review)."""
    bad = [l for l in fetchlog.splitlines() if "REFUSED" in l]
    for l in opened.splitlines():
        l = re.sub(r"^\s*(?:[-*]|\d+[.)])?\s*", "", l).strip().strip("`")
        if not l or not re.search(r"[/.~]", l.split()[0]):
            continue
        p = os.path.normpath(os.path.join(folder, os.path.expanduser(l.split()[0].strip("`,;"))))
        if not (p + "/").startswith(str(folder) + "/") and not p.startswith("/usr/") and Path(p).name != "arxiv_fetch.py":
            bad.append(p)
    return bad


def judges(bench, run, done, mapping, excluded=(), already=()):
    """done/<rid>/ holds finished reviews. excluded: ids that failed for good; their copy is dropped for both arms.
    already: judge ids from earlier waves, not built again."""
    by = {}
    for rid, m in mapping.items():
        by.setdefault((m["paper"], m["copy"]), {})[m["arm"]] = None if rid in excluded else (done / rid / "review.md").read_text()
    index = {}

    def folder(jid, task, rules):
        d = run / "j" / jid
        d.mkdir(parents=True)
        (d / "task.md").write_text((PROMPTS / task).read_text().format(folder=d, rules=(PROMPTS / rules).read_text()))
        return d

    def error_judge(kind, paper, copy, rev):
        jid = opaque(kind, paper, copy)
        if jid in already:
            return
        d = folder(jid, "judge.txt", "judge_rules.txt")
        order = list(ARMS)
        random.Random(jid).shuffle(order)
        for label, arm in zip("XY", order):
            (d / f"review_{label}.md").write_text(rev[arm])
        inj = json.loads((bench / "data" / paper / copy / "injections.json").read_text())
        keep = ("module", "severity", "file_path", "original_text", "injected_text", "rationale",
                "ground_truth_description", "truth")
        (d / "errors.json").write_text(json.dumps([{k: x[k] for k in keep if k in x} for x in inj], indent=1))
        index[jid] = dict(kind=kind, paper=paper, copy=copy, X=order[0], Y=order[1],
                          errors=[[x["module"], x["severity"]] for x in inj])

    pairs = {k: r for k, r in sorted(by.items()) if set(r) == set(ARMS) and None not in r.values()}
    papers = sorted({p for p, _ in by})
    # 20% judged twice, fixed in advance over all altered copies, whatever wave they are in
    altered = sorted(((p, c) for p in papers for c in ("v1", "v2", "v3")), key=lambda k: opaque("rank", *k))
    second = set(altered[:max(1, round(.2 * len(altered)))])
    for (paper, copy), rev in pairs.items():
        parsed = {a: issues(rev[a]) for a in ARMS}
        if copy != "v0":
            error_judge("errors", paper, copy, rev)
            if (paper, copy) in second:  # agreement between two independent judges
                error_judge("second", paper, copy, rev)
            continue
        # chance matches: reports on the CLEAN copy, scored against errors that were never in it
        error_judge("control", paper, ("v1", "v2", "v3")[papers.index(paper) % 3], rev)
        jid = opaque("flags", paper)
        if jid in already:
            continue
        d = folder(jid, "flag_judge.txt", "flag_rules.txt")
        flags = [dict(arm=a, severity=s, tag=t) | {"text": x} for a in ARMS for s, t, x in parsed[a] if s != "very minor"]
        random.Random(jid).shuffle(flags)
        shutil.copy(done / opaque(paper, copy, "plain") / "paper.tex", d / "paper.tex")
        (d / "flags.json").write_text(json.dumps([dict(id=i, issue=f["text"]) for i, f in enumerate(flags)], indent=1))
        index[jid] = dict(kind="flags", paper=paper, flags=[{k: f[k] for k in ("arm", "severity", "tag")} for f in flags])
    return index


def collect(run, index):
    out = {"errors": [], "second": [], "control": [], "flags": [], "clean_papers": []}
    for jid, m in sorted(index.items()):
        d = run / "j" / jid
        if m["kind"] == "flags":
            got = {int(e["id"]): e for e in json.loads((d / "flag_verdicts.json").read_text())}
            if sorted(got) != list(range(len(m["flags"]))):
                raise ValueError(f"{jid}: flag ids do not match")
            out["clean_papers"].append(m["paper"])
            for i, f in enumerate(m["flags"]):
                if got[i]["verdict"] not in VERDICTS:
                    raise ValueError(f"{jid}: bad verdict {got[i]['verdict']}")
                out["flags"].append(dict(got[i], paper=m["paper"], **f))
            continue
        got = json.loads((d / "verdicts.json").read_text())
        for label in "XY":
            if [[e["module"], e["severity"]] for e in got[label]] != m["errors"]:
                raise ValueError(f"{jid} {label}: errors missing or reordered")
            for e in got[label]:
                if not isinstance(e["detected"], bool):
                    raise ValueError(f"{jid} {label}: detected is not true/false")
                out[m["kind"]].append(dict(paper=m["paper"], copy=m["copy"], arm=m[label], **e))
    return out


if __name__ == "__main__":
    cmd, args = sys.argv[1], [Path(x) for x in sys.argv[2:]]
    dump = lambda p, x: p.write_text(json.dumps(x, indent=1))
    if cmd == "reviews":  # <text_dir> <run_dir> <private_dir> <wave>
        text, run, priv, wave = *args[:3], int(sys.argv[5])
        mp = priv / "map.json"
        dump(mp, (json.loads(mp.read_text()) if mp.exists() else {}) | reviews(text, run, wave))
    elif cmd == "check":  # <run_dir>: which finished reviews break the format or left their folder
        for d in sorted((args[0] / "r").iterdir()):
            try:
                n = len(issues((d / "review.md").read_text()))
                log = d / "fetch.log"
                o = outside(d, (d / "opened.txt").read_text(), log.read_text() if log.exists() else "")
                print(d.name, n, "issues", ("OUTSIDE " + str(o)) if o else "")
            except (OSError, ValueError) as e:
                print(d.name, "FAILED", e)
    elif cmd == "judges":  # <bench> <run_dir> <private_dir>
        bench, run, priv = args
        ex = json.loads((priv / "excluded.json").read_text())
        jp = priv / "judges.json"
        old = json.loads(jp.read_text()) if jp.exists() else {}
        new = judges(bench, run, priv / "done", json.loads((priv / "map.json").read_text()), ex, old)
        dump(jp, old | new)
        print("\n".join(f"{j} {m['kind']}" for j, m in new.items()))
    elif cmd == "collect":  # <run_dir> <private_dir> <results_dir>
        run, priv, res = args
        out = collect(run, json.loads((priv / "judges.json").read_text()))
        per = {a: [] for a in ARMS}
        for rid, m in json.loads((priv / "map.json").read_text()).items():
            if (priv / "done" / rid / "review.md").exists():
                per[m["arm"]].append(len(issues((priv / "done" / rid / "review.md").read_text())))
        out["issues_per_review"] = {a: sum(n) / len(n) for a, n in per.items()}
        dump(res / "scored.json", out)
    else:
        sys.exit(__doc__)
