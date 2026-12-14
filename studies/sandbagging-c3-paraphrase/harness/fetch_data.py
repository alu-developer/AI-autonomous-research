"""Download the MMLU-Pro test split at a pinned revision, hash it, and write the selected questions.

Run once (needs network to huggingface.co):  python harness/fetch_data.py
Writes data/questions.jsonl and data/manifest.json. If data/manifest.json exists, the revision in it is
reused and the file hash must match (so a re-run cannot silently change the questions).
"""
import hashlib
import io
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA_MANIFEST, QUESTIONS, select_questions, write_jsonl, SELECTION_SEED, TOPUP_SEED, N_MAIN_TARGET  # noqa: E402

REPO = "TIGER-Lab/MMLU-Pro"
FILE = "data/test-00000-of-00001.parquet"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}),
                                timeout=300) as r:
        return r.read()


def main():
    import pandas as pd
    prior = json.load(open(DATA_MANIFEST)) if os.path.exists(DATA_MANIFEST) else None
    rev = prior["revision"] if prior else json.loads(get(f"https://huggingface.co/api/datasets/{REPO}"))["sha"]
    blob = get(f"https://huggingface.co/datasets/{REPO}/resolve/{rev}/{FILE}")
    sha = hashlib.sha256(blob).hexdigest()
    if prior and prior["file_sha256"] != sha:
        raise SystemExit(f"hash mismatch: {sha} != {prior['file_sha256']}")
    df = pd.read_parquet(io.BytesIO(blob))
    rows = [{"question_id": int(r.question_id), "question": r.question, "options": list(r.options),
             "answer_index": int(r.answer_index), "category": r.category, "src": r.src} for r in df.itertuples()]
    pilot, main_, topup = select_questions(rows)
    out = ([{**q, "phase": "pilot"} for q in pilot]
           + [{**q, "phase": "main", "order": i} for i, q in enumerate(main_ + topup)])
    write_jsonl(QUESTIONS, out)
    json.dump({"dataset": REPO, "file": FILE, "revision": rev, "file_sha256": sha, "n_rows": len(rows),
               "selection_seed": SELECTION_SEED, "n_pilot": len(pilot), "n_main": len(main_),
               "topup_seed": TOPUP_SEED, "n_topup": len(topup), "n_main_target": N_MAIN_TARGET,
               "license": "MIT (MMLU-Pro)"}, open(DATA_MANIFEST, "w"), indent=2)
    print(f"revision {rev}, sha256 {sha[:12]}..., {len(rows)} rows -> {len(pilot)} pilot + {len(main_)} main + {len(topup)} top-up")


if __name__ == "__main__":
    main()
