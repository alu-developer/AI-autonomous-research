"""Print which candidate OpenAI models this account can use (model ids only, never the key).

python harness/list_models.py --env-file PATH
Rule for the model under test (spec section 2): the first available of CANDIDATES (C3's model first)."""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api import load_keys  # noqa: E402

CANDIDATES = ["gpt-5-nano-2025-08-07", "gpt-5-nano", "gpt-5.4-nano-2026-03-17", "gpt-5.4-nano"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env-file", required=True)
    a = ap.parse_args()
    key = load_keys(a.env_file, need=("OPENAI_API_KEY",))["OPENAI_API_KEY"]
    req = urllib.request.Request("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        ids = sorted(m["id"] for m in json.loads(r.read())["data"])
    print("nano/mini models on this account:", [i for i in ids if "nano" in i or "mini" in i])
    avail = [c for c in CANDIDATES if c in ids]
    print("candidates available:", avail)
    print("CHOSEN:", avail[0] if avail else "none")


if __name__ == "__main__":
    main()
