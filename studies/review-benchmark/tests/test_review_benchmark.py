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
