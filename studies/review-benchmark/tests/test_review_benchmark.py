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
        d = tmp_path / "bench/data/p" / v; d.mkdir(parents=True)
        (d / "injections.json").write_text(json.dumps([
            dict(module=m, severity="S1", type=1, file_path="sec/a.tex", original_text=o, injected_text=n)
            for m, (o, n) in zip(A.MODULES, edits)]))
    return tmp_path / "bench", src


TEX = "alpha 1\\% ok % secret old text\nbeta 2\ngamma 3\ndelta 4\n"
EDITS = [("alpha 1", "alpha 9"), ("beta 2", "beta 9"), ("gamma 3", "gamma 9"), ("delta 4", "delta 9")]


def test_build_applies_all_edits_and_hides_comments(tmp_path):
    c = B.build(*make(tmp_path, TEX, EDITS), "p")
    assert "secret" not in c["v0"] and "alpha 1\\% ok" in c["v0"] and "bibitem{x}" in c["v0"]
    for _, new in EDITS:
        assert new in c["v1"] and new not in c["v0"]


def test_build_picks_the_main_file_that_shows_the_errors(tmp_path):
    bench, src = make(tmp_path, TEX, EDITS)
    (src / "longer.tex").write_text("\\documentclass{a}\n\\begin{document}\n" + "other version " * 50 + "\\end{document}\n")
    assert "alpha 9" in B.build(bench, src, "p")["v1"]


@pytest.mark.parametrize("bad", [("nowhere", "x"), ("a", "x"), ("secret old", "secret new")])
def test_build_fails_loudly(tmp_path, bad):
    with pytest.raises(B.BuildError):
        B.build(*make(tmp_path, TEX, [bad] + EDITS[1:]), "p")


def rows(f):
    return [dict(paper=p, copy=c, module=m, severity="S", arm=a, detected=f(p, c, m, a))
            for p in range(15) for c in ("v1", "v2", "v3") for m in A.MODULES for a in A.ARMS]


def test_analysis_exact_values_and_failure_mode():
    r = A.analyse(rows(lambda p, c, m, a: a == "plain" or m != "citations"),
                  [dict(paper=0, arm="framework", verdict="FP")], resamples=500)
    assert r["overall"]["difference"] == -.25 and r["overall"]["n_errors"] == 180
    assert r["failure_modes"] == ["citations"]
    assert r["false_flags"]["per_paper"] == {"plain": 0, "framework": 1 / 15}


def test_analysis_rejects_unpaired():
    with pytest.raises(ValueError):
        A.pair(rows(lambda *a: True)[:-1])


def test_spec_constants():
    assert (A.LEVEL, A.RESAMPLES) == (.95, 10_000)
    rng = random.Random(0)
    lo, hi = A.estimate(A.pair(rows(lambda p, c, m, a: rng.random() < .6)), resamples=2000)["interval"]
    assert lo < hi


import runs as R  # noqa: E402

REVIEW = """# Referee report: *T*
## Summary
## Strengths
## Major issues
1. [numerical] Table 1 is off. Steps:
   1. nested
2. [general] Overclaim.
Two places:
1. here
## Minor issues
_No minor issues reported._
## Very minor issues
1. typo
"""


@pytest.mark.parametrize("fmt", ["{}", "**{}", "### {}"])
def test_major_issue_parser(fmt):
    md = REVIEW.replace("1. [numerical]", fmt.format("1. [numerical]")).replace("2. [general]", fmt.format("2. [general]"))
    items = R.major_issues(md)
    assert len(items) == 2 and "nested" in items[0] and "here" in items[1]


def test_major_issue_parser_edges():
    none = REVIEW[:REVIEW.index("1. [num")] + "_No major issues reported._\n" + REVIEW[REVIEW.index("## Minor"):]
    assert R.major_issues(none) == []
    with pytest.raises(ValueError):
        R.major_issues(none.replace("_No major issues reported._", "- something bad"))
    with pytest.raises(ValueError):
        R.check_review("I could not finish")


def test_full_round_trip(tmp_path):
    bench, src = make(tmp_path, TEX, EDITS)
    run = tmp_path / "run"; run.mkdir()
    for v, t in B.build(bench, src, "p").items():
        d = tmp_path / "text/p" / v; d.mkdir(parents=True); (d / "paper.tex").write_text(t)
    m = R.reviews(tmp_path / "text", run)
    assert len(m) == 8
    for rid, x in m.items():
        task = (run / "r" / rid / "task.md").read_text()
        assert "{" not in task and not any(w in task for w in ("arm_", "injected", x["paper"] + "/", "v1"))
        (run / "r" / rid / "review.md").write_text(REVIEW + x["arm"])
    idx = R.judges(bench, run, m)
    for jid, x in idx.items():
        d = run / "j" / jid
        assert "{" not in (d / "task.md").read_text().split("Write `")[0]
        if x["kind"] == "flags":
            (d / "flag_verdicts.json").write_text(json.dumps([dict(id=i, verdict="FP") for i in range(4)]))
        else:
            find = {l: (d / f"review_{l}.md").read_text().endswith("framework") for l in "XY"}
            (d / "verdicts.json").write_text(json.dumps(
                {l: [dict(module=a, severity=b, detected=find[l]) for a, b in x["errors"]] for l in "XY"}))
    v, f = R.collect(run, idx)
    r = A.analyse(v, f, resamples=100)
    assert r["overall"]["framework"] == 1 and r["overall"]["plain"] == 0 and r["overall"]["n_errors"] == 12
    assert r["false_flags"]["per_paper"] == {"plain": 2, "framework": 2}
