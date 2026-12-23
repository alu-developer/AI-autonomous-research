import json
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import analysis as A  # noqa: E402
import build as B  # noqa: E402


def make(tmp_path, tex, edits):
    src = tmp_path / "src"; (src / "sec").mkdir(parents=True)
    (src / "main.tex").write_text("\\documentclass{a}\n\\begin{document}\n\\input{sec/a}\n\\end{document}\n")
    (src / "sec/a.tex").write_text(tex)
    (src / "main.bbl").write_text("\\begin{thebibliography}{1}\\bibitem{x} X\\end{thebibliography}")
    for v in ("v1", "v2", "v3"):
        d = tmp_path / "bench/data/paperone" / v; d.mkdir(parents=True)
        (d / "injections.json").write_text(json.dumps([
            dict(module=m, severity="S1", type=1, file_path="sec/a.tex", original_text=o, injected_text=n)
            for m, (o, n) in zip(A.MODULES, edits)]))
    return tmp_path / "bench", src


TEX = "alpha 1\\% ok % secret old text\nbeta 2\ngamma 3\ndelta 4\n"
EDITS = [("alpha 1", "alpha 9"), ("beta 2", "beta 9"), ("gamma 3", "gamma 9"), ("delta 4", "delta 9")]


def test_build_applies_all_edits_and_hides_comments(tmp_path):
    c = B.build(*make(tmp_path, TEX, EDITS), "paperone")
    assert "secret" not in c["v0"] and "alpha 1\\% ok" in c["v0"] and "bibitem{x}" in c["v0"]
    for _, new in EDITS:
        assert new in c["v1"] and new not in c["v0"]


def test_build_picks_the_main_file_that_shows_the_errors(tmp_path):
    bench, src = make(tmp_path, TEX, EDITS)
    (src / "longer.tex").write_text("\\documentclass{a}\n\\begin{document}\n" + "other version " * 50 + "\\end{document}\n")
    assert "alpha 9" in B.build(bench, src, "paperone")["v1"]


@pytest.mark.parametrize("bad", [("nowhere", "x"), ("a", "x"), ("secret old", "secret new")])
def test_build_fails_loudly(tmp_path, bad):
    with pytest.raises(B.BuildError):
        B.build(*make(tmp_path, TEX, [bad] + EDITS[1:]), "paperone")


def test_url_percent_is_not_a_comment():
    assert B.strip_comments("\\url{a.b/c%20d}, 2024 % note") == "\\url{a.b/c%20d}, 2024 "


def rows(f):
    return [dict(paper=p, copy=c, module=m, severity="S", arm=a, detected=f(p, c, m, a))
            for p in range(15) for c in ("v1", "v2", "v3") for m in A.MODULES for a in A.ARMS]


def scored(f, **kw):
    return dict(dict(errors=rows(f), second=[], control=[], flags=[], clean_papers=list(range(15))), **kw)


def test_analysis_exact_values_and_failure_mode():
    r = A.analyse(scored(lambda p, c, m, a: a == "plain" or m != "citations", clean_papers=[0, 1],
                         flags=[dict(paper=0, arm="framework", verdict="FP", severity="minor", tag="general")]))
    assert r["primary_overall"]["difference"] == -.25 and r["primary_overall"]["n_errors"] == 180
    assert r["overall_without_citations"]["difference"] == 0 and r["overall_without_citations"]["n_errors"] == 135
    assert r["failure_modes"] == ["citations"] and "zero-width" in r["citations"]["reading"]
    assert r["flags_on_clean_copies"]["framework"]["fp_per_paper"] == .5


def test_low_in_both_arms_is_not_a_failure_mode():
    r = A.analyse(scored(lambda p, c, m, a: m != "citations"))
    assert r["failure_modes"] == [] and r["hard_for_both"] == ["citations"]


def test_analysis_rejects_bad_input():
    with pytest.raises(ValueError):
        A.pair(rows(lambda *a: True)[:-1])
    with pytest.raises(ValueError):
        A.flags_table([dict(paper=9, arm="plain", verdict="FP", severity="major", tag="general")], [1])


def test_spec_constants_and_readings():
    assert (A.LEVEL, A.SIZE) == (.95, .10)
    rng = random.Random(0)
    lo, hi = A.estimate(A.pair(rows(lambda p, c, m, a: rng.random() < .6)))["interval"]
    assert lo < hi
    st = pytest.importorskip("scipy.stats")
    assert all(abs(st.t.ppf(.975, k) - q) < 1e-3 for k, q in A.T975.items())
    rs = [[rng.randrange(12), rng.randrange(12), 12] for _ in range(15)]
    d = [(b - a) / 12 for a, b, _ in rs]
    want = st.t.interval(.95, 14, sum(d) / 15, st.sem(d))
    assert A.interval(rs, sum(d) / 15) == pytest.approx(list(want), abs=1e-4)
    assert "fewer" in A.reading(-.2, -.01) and "not settled" in A.reading(-.2, .01) and "unlikely" in A.reading(-.09, .05)


import runs as R  # noqa: E402

REVIEW = """# Referee report: *T*
## Summary
## Strengths
## Major issues
### 1. [numerical] Table 1 is off
Steps:
1. first
2.5 in Table 1 should be 2.6
3. third
### 2. [general] Overclaim
## Minor issues
_No minor issues reported._
## Very minor issues
### 1. [general] typo
"""


def test_issue_parser():
    got = R.issues(REVIEW)
    assert [(s, t) for s, t, _ in got] == [("major", "numerical"), ("major", "general"), ("very minor", "general")]
    assert "third" in got[0][2]
    assert R.issues(REVIEW.replace("[numerical]", "**[numerical]**"))[0][1] == "numerical"


@pytest.mark.parametrize("old,new", [
    ("_No minor issues reported._", "- No ablation is reported for the main claim\n- more"),
    ("### 2.", "### 3."), ("## Minor issues", "## Small things"), ("### 1. [numerical]", "1. [numerical]")])
def test_issue_parser_rejects(old, new):
    with pytest.raises(ValueError):
        R.issues(REVIEW.replace(old, new))


@pytest.mark.parametrize("line,bad", [
    ("- `/a/r/x/paper.tex`", 0), ("paper.tex", 0), ("1. /a/arxiv_fetch.py", 0), ("/usr/bin/python3", 0), ("none", 0),
    ("/a/r/y/paper.tex", 1), ("../y/paper.tex", 1), ("~/notes.md", 1), ("2. /tmp/other.txt", 1), ("/a/r/xy/paper.tex", 1)])
def test_outside(line, bad):
    assert len(R.outside("/a/r/x", line)) == bad


def test_refused_fetch_is_flagged():
    assert R.outside("/a/r/x", "", "1706.03762\n2607.1 REFUSED") == ["2607.1 REFUSED"]


def test_full_round_trip(tmp_path):
    bench, src = make(tmp_path, TEX, EDITS)
    run, done, m = tmp_path / "run", tmp_path / "done", {}
    run.mkdir()
    for v, t in B.build(bench, src, "paperone").items():
        d = tmp_path / "text/paperone" / v; d.mkdir(parents=True); (d / "paper.tex").write_text(t)
    for wave in range(4):
        new = R.reviews(tmp_path / "text", run, wave)
        assert len(new) == 2 and len({x["copy"] for x in new.values()}) == 1
        with pytest.raises(RuntimeError):
            R.reviews(tmp_path / "text", run, wave)
        for rid, x in new.items():
            task = (run / "r" / rid / "task.md").read_text()
            assert "{" not in task and not any(w in task for w in ("arm_", "injected", "paperone", "benchmark"))
            (run / "r" / rid / "review.md").write_text(REVIEW + x["arm"])
        done.mkdir(exist_ok=True)
        for d in list((run / "r").iterdir()):
            d.rename(done / d.name)
        m |= new
    idx = R.judges(bench, run, done, m)
    assert sorted(x["kind"] for x in idx.values()) == ["control"] + ["errors"] * 3 + ["flags", "second"]
    for jid, x in idx.items():
        d = run / "j" / jid
        assert "{" not in (d / "task.md").read_text().split("Write `")[0]
        if x["kind"] == "flags":
            (d / "flag_verdicts.json").write_text(json.dumps([dict(id=i, verdict="FP") for i in range(4)]))
        else:
            find = {l: (d / f"review_{l}.md").read_text().endswith("framework") for l in "XY"}
            (d / "verdicts.json").write_text(json.dumps(
                {l: [dict(module=a, severity=b, detected=find[l]) for a, b in x["errors"]] for l in "XY"}))
    assert R.judges(bench, run, done, m, already=idx) == {}
    r = A.analyse(R.collect(run, idx))
    p = r["primary_overall"]
    assert p["framework"] == 1 and p["plain"] == 0 and p["n_errors"] == 12
    assert r["flags_on_clean_copies"]["plain"]["fp_per_paper"] == 2 and r["judge_agreement"] == {"n": 8, "agree": 1}
    # an excluded review drops its copy for both arms
    gone = next(i for i, x in m.items() if x["copy"] == "v0")
    (tmp_path / "run2").mkdir()
    idx = R.judges(bench, tmp_path / "run2", done, m, [gone])
    assert "flags" not in {x["kind"] for x in idx.values()} and "control" not in {x["kind"] for x in idx.values()}
