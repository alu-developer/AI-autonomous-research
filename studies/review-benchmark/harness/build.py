"""Build the 4 text copies (v0 clean, v1-v3 with 4 injected errors each) of one benchmark paper.

    python3 -I build.py <benchmark_repo> <sources_dir> <out_dir> <arxiv_id> [...]

<sources_dir>/<arxiv_id>/ holds the unpacked arXiv source. Each injection must match its file exactly once
(or the build fails loudly); each copy is flattened (\\input/\\include, .bbl) and comments are stripped, because
comments could reveal the original text. Papers are not redistributed: outputs stay outside the repo.
"""
import difflib
import json
import re
import sys
from pathlib import Path


class BuildError(RuntimeError):
    pass


def strip_comments(tex):
    out = []
    for line in tex.split("\n"):
        m = re.search(r"(?<!\\)(?:\\\\)*%", re.sub(r"\\(?:url|href)\{[^}]*\}", lambda u: "u" * len(u.group(0)), line))
        if m:
            kept = line[: m.end() - 1]
            if not kept.strip():
                continue
            line = kept
        out.append(line)
    return re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", "\n".join(out), flags=re.S)


def read_tree(src):
    files = {}
    for p in sorted(src.rglob("*")):
        if p.is_file() and not p.is_symlink() and p.suffix.lower() in (".tex", ".bbl", ".bib"):
            files[p.relative_to(src).as_posix()] = p.read_bytes().decode("utf-8", errors="replace").replace("\r\n", "\n")
    return files


def main_files(files):
    c = [f for f, t in files.items() if f.endswith(".tex") and re.search(r"^[^%\n]*\\documentclass", t, re.M)
         and "\\begin{document}" in t]
    if not c:
        raise BuildError("no main tex file")
    return sorted(c, key=lambda f: -len(flatten(files, f)))  # several candidates: most text first


def flatten(files, main):
    def resolve(name, base):
        name = name.strip().strip('"')
        for cand in (name, name + ".tex", f"{base}/{name}", f"{base}/{name}.tex"):
            cand = re.sub(r"^\./", "", cand)
            if cand in files:
                return cand
        return None

    def go(f, depth):
        if depth > 12:
            raise BuildError("input nesting too deep")
        base = f.rsplit("/", 1)[0] if "/" in f else "."

        def sub(m):
            t = resolve(m.group(1), base)
            return go(t, depth + 1) if t else m.group(0)
        return re.sub(r"\\(?:input|include|subfile)\s*\{([^}]+)\}", sub, strip_comments(files[f]))

    text = go(main, 0)
    if "\\begin{thebibliography}" not in text:
        stem = main[:-4] + ".bbl"
        bbl = files.get(stem) or next((t for f, t in files.items() if f.endswith(".bbl")), None)
        if bbl is None:
            bbl = "\n".join(t for f, t in files.items() if f.endswith(".bib"))
        text += "\n\n% REFERENCES\n" + strip_comments(bbl)
    return text


def apply(files, injections):
    out = dict(files)
    for inj in injections:
        f = inj["file_path"]
        if f not in out:
            raise BuildError(f"missing file {f}")
        n = out[f].count(inj["original_text"])
        if n != 1:
            raise BuildError(f"{inj['module']}-{inj['severity']}: original text found {n} times in {f}")
        out[f] = out[f].replace(inj["original_text"], inj["injected_text"])
    return out


def build(bench, src, pid):
    files = read_tree(src)
    injections = {v: json.loads((bench / "data" / pid / v / "injections.json").read_text()) for v in ("v1", "v2", "v3")}
    problems = []
    for main in main_files(files):  # the file the benchmark used is the one in which every error shows
        clean = flatten(files, main)
        copies, bad = {"v0": clean}, []
        for v, inj in injections.items():
            if len(inj) != 4:
                raise BuildError(f"{v}: {len(inj)} injections")
            copies[v] = flatten(apply(files, inj), main)
            bad += [f"{main} {v} {x['module']}-{x['severity']}: not visible in the flattened text"
                    for x in inj if flatten(apply(files, [x]), main) == clean]
        if not bad:
            return copies
        problems += bad
    raise BuildError("; ".join(problems))


def main(argv):
    bench, srcs, out = map(Path, argv[:3])
    bad = 0
    for pid in argv[3:]:
        try:
            copies = build(bench, srcs / pid, pid)
        except (BuildError, OSError) as e:
            print(f"{pid} FAILED: {e}")
            bad += 1
            continue
        for v, t in copies.items():
            d = out / pid / v
            d.mkdir(parents=True, exist_ok=True)
            (d / "paper.tex").write_text(t)
        n = {v: sum(l.startswith("+ ") for l in difflib.ndiff(copies["v0"].split("\n"), copies[v].split("\n")))
             for v in ("v1", "v2", "v3")}
        print(f"{pid} ok, {len(copies['v0'])} characters, changed lines {n}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
