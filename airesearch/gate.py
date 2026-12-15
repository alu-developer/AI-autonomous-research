"""Release gate. Decides whether a run may produce a report, and labels it honestly.

The author does not review results (decisions 2026-11-27 and 2026-12-10), so release does NOT wait for a
human. Instead a report is produced only when the machine checks are complete, and it opens with a status
line that says what was checked and that no human expert reviewed it:
  - spec frozen and unchanged, run log intact;
  - verdict computed by script from the current results file;
  - design-review.md (blind review before the main run, docs/design-review.md);
  - results-audit.md (blind audit after the run, docs/results-audit.md).

`approve` stays available for the case that a named human (an expert, an original author) does review a
run: an accept is then named in the status line, and a reject blocks the report. It is optional.
Counters: unverified claims and overclaiming, without a gate that can never open.
"""
from pathlib import Path

from . import runlog, spec as specmod
from .util import now_iso, read_json, sha256_file, write_json

REQUIRED_FILES = {
    "design-review.md": "blind design review before the main run (docs/design-review.md)",
    "results-audit.md": "blind results audit after the run (docs/results-audit.md)",
}


class GateError(Exception):
    pass


def approve(run_dir: Path, reviewer: str, decision: str, note: str = "") -> dict:
    """Optional: record a review by a named human. Sessions never call this on anyone's behalf."""
    run_dir = Path(run_dir)
    if decision not in ("accept", "reject"):
        raise GateError("decision must be 'accept' or 'reject'")
    if not reviewer.strip():
        raise GateError("reviewer name required")
    verdict_path = run_dir / "verdict.json"
    if not verdict_path.exists():
        raise GateError("no verdict.json; run verify first")
    runlog.verify_chain(run_dir)
    review = {
        "reviewer": reviewer.strip(),
        "decision": decision,
        "note": note,
        "reviewed_at": now_iso(),
        "verdict_sha256": sha256_file(verdict_path),
    }
    write_json(run_dir / "review.json", review)
    runlog.append(run_dir, "review", f"{decision} by {reviewer.strip()}", {"verdict_sha256": review["verdict_sha256"]})
    return review


def release_problems(run_dir: Path) -> list:
    """Everything that blocks a report, as plain sentences. Empty list = releasable."""
    run_dir = Path(run_dir)
    problems = []
    try:
        specmod.load_frozen(run_dir)
    except specmod.SpecError as e:
        problems.append(f"spec: {e}")
    try:
        runlog.verify_chain(run_dir)
    except runlog.LogError as e:
        problems.append(f"log: {e}")
    verdict_path = run_dir / "verdict.json"
    results_path = run_dir / "outputs" / "results.json"
    if not verdict_path.exists():
        problems.append("no verdict.json; run verify")
    elif not results_path.exists() or read_json(verdict_path)["results_sha256"] != sha256_file(results_path):
        problems.append("results.json changed after the verdict; run verify again")
    for name, what in REQUIRED_FILES.items():
        if not (run_dir / name).exists():
            problems.append(f"missing {name}: {what}")
    review_path = run_dir / "review.json"
    if review_path.exists() and verdict_path.exists():
        review = read_json(review_path)
        if review["verdict_sha256"] != sha256_file(verdict_path):
            problems.append("verdict changed after the human review; that review no longer applies (delete review.json or review again)")
        elif review["decision"] != "accept":
            problems.append(f"rejected by {review['reviewer']}: {review.get('note', '')}")
    return problems


def status_line(run_dir: Path) -> str:
    run_dir = Path(run_dir)
    review_path = run_dir / "review.json"
    if review_path.exists():
        r = read_json(review_path)
        who = f"reviewed and accepted by {r['reviewer']} on {r['reviewed_at'][:10]}"
    else:
        who = "not reviewed by a human expert"
    return ("Status: machine-checked, " + who + ". Checks passed: frozen spec, intact run log, verdict computed by script, "
            "blind design review (design-review.md), blind results audit (results-audit.md). "
            "Not checked: anything those files list as not covered.")


def report(run_dir: Path) -> str:
    """Plain-language report. Lists ALL claims, failures included, under the status line."""
    run_dir = Path(run_dir)
    problems = release_problems(run_dir)
    if problems:
        raise GateError("not releasable:\n- " + "\n- ".join(problems))
    verdict = read_json(run_dir / "verdict.json")
    lines = [f"# Report: {verdict['run']}", "", status_line(run_dir), ""]
    review_path = run_dir / "review.json"
    if review_path.exists() and read_json(review_path).get("note"):
        lines += [f"Reviewer note: {read_json(review_path)['note']}", ""]
    est = [c for c in verdict["claims"] if c.get("report") == "estimate"]
    repro = [c for c in verdict["claims"] if "rule" not in c and c.get("report") != "estimate"]
    hyp = [c for c in verdict["claims"] if "rule" in c]
    if est:
        lines += ["| claim | estimate [interval] | what the data make likely |", "|---|---|---|"]
        for c in est:
            r = c.get("result") or {}
            iv = f"{r.get('estimate')} [{r.get('lo')}, {r.get('hi')}] at {r.get('level')}" if isinstance(r, dict) and r else "missing"
            lines.append(f"| {c['id']} | {iv} | {c.get('reading') or c['status'] + ' ' + c.get('note', '')} |")
        lines.append("")
    if repro:
        lines += ["| claim | published | reproduced | difference | status |", "|---|---|---|---|---|"]
        for c in repro:
            lines.append(f"| {c['id']} | {c['published']} | {c['reproduced']} | {c['difference']} | {c['status']} |")
        lines.append("")
    if hyp:
        lines += ["| claim | rule | estimate [interval] | status |", "|---|---|---|---|"]
        for c in hyp:
            r = c.get("result") or {}
            est = f"{r.get('estimate')} [{r.get('lo')}, {r.get('hi')}] at {r.get('level')}" if isinstance(r, dict) and r else "missing"
            lines.append(f"| {c['id']} | {c['rule']} | {est} | {c['status']} |")
        lines.append("")
    if verdict["unregistered_results"]:
        lines += ["Unregistered numbers (not preregistered, not findings): " + ", ".join(verdict["unregistered_results"]), ""]
    lines += [f"Counts: {verdict['counts']}. Full log: log.jsonl (hash-chained)."]
    return "\n".join(lines) + "\n"
