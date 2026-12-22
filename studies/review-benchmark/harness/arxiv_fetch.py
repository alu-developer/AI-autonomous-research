"""Fetch the text of a CITED arXiv paper for a reviewer: python3 -I arxiv_fetch.py <arxiv_id> <folder>
Refuses the benchmark papers themselves, so no reviewer can compare with the clean original. Logs every call."""
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

BLOCKED = set("""2607.13468 2607.13475 2607.13511 2607.13613 2607.13618 2607.13749 2607.14004 2607.14008
2607.14024 2607.14176 2607.14287 2607.14293 2607.14315 2607.14375 2607.20554""".split())


def main(raw, folder):
    pid = re.sub(r"v\d+$", "", raw.strip())
    if not re.fullmatch(r"\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?/\d{7}", pid):
        return "not an arXiv id"
    out = Path(folder)
    with open(out / "fetch.log", "a") as f:
        f.write(pid + (" REFUSED" if pid in BLOCKED else "") + "\n")
    if pid in BLOCKED:
        return "refused: benchmark paper"
    name = "cited_" + pid.replace("/", "_")
    with urllib.request.urlopen(f"https://arxiv.org/pdf/{pid}", timeout=60) as r:
        (out / f"{name}.pdf").write_bytes(r.read())
    subprocess.run(["pdftotext", "-layout", str(out / f"{name}.pdf"), str(out / f"{name}.txt")], check=True)
    return f"saved {name}.txt"


if __name__ == "__main__":
    print(main(*sys.argv[1:3]))
