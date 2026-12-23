"""Fetch the text of a CITED arXiv paper for a reviewer: python3 -I arxiv_fetch.py <arxiv_id> <folder>
Logs every call."""
import hashlib
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

BLOCKED = set("""af8b4666c8061947 063c569d889c6c65 0c2dffdbaab4080d b8ffef58d0d0f05c 76a0eb97bcbe0909
32054b0d9328f046 a8a1ba29fe44ee8f af32dde7e574b97b 2edb0dca79f4ef28 e13e4afe606d1f5c
117ebb5826c089f5 d2b21373a18b29eb 6f7f6e4eac2834df df0a292da9378adf 1e80c6f431b0dd15""".split())


def main(raw, folder):
    pid = re.sub(r"v\d+$", "", raw.strip())
    if not re.fullmatch(r"\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?/\d{7}", pid):
        return "not an arXiv id"
    blocked = hashlib.sha256(pid.encode()).hexdigest()[:16] in BLOCKED
    out = Path(folder)
    with open(out / "fetch.log", "a") as f:
        f.write(pid + (" REFUSED" if blocked else "") + "\n")
    if blocked:
        return "refused"
    name = "cited_" + pid.replace("/", "_")
    with urllib.request.urlopen(f"https://arxiv.org/pdf/{pid}", timeout=60) as r:
        (out / f"{name}.pdf").write_bytes(r.read())
    subprocess.run(["pdftotext", "-layout", str(out / f"{name}.pdf"), str(out / f"{name}.txt")], check=True)
    return f"saved {name}.txt"


if __name__ == "__main__":
    print(main(*sys.argv[1:3]))
