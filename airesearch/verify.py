"""Independent verifier. Computes a verdict ONLY from the frozen spec and the raw results file.

Counters: overstated success (the agent's own summary is never read), implementation drift.
The agent writes outputs/results.json as {claim_id: value}:
- reproduction claims: a number, compared with the published value and the frozen tolerance;
  status reproduced / discrepancy;
- estimate claims (report: estimate): {"estimate", "lo", "hi", "level"}; status 'estimated' and a plain
  reading of what the interval makes likely, relative to the spec's no-effect value if it names one;
- hypothesis claims: {"estimate", "lo", "hi", "level"}; status supported (interval entirely on the
  claimed side, or inside the bounds), not_supported (entirely on the other side / outside), or
  inconclusive. A result whose interval level differs from the frozen one is 'invalid' (this is the
  95%-vs-97.5% mismatch the Q1-Q3 review found).
"""
from pathlib import Path

from . import runlog, spec as specmod
from .util import now_iso, read_json, sha256_file, write_json


class VerifyError(Exception):
    pass


def _within(published: float, value: float, claim: dict) -> bool:
    diff = abs(value - published)
    if "tolerance_abs" in claim and diff <= claim["tolerance_abs"]:
        return True
    if "tolerance_rel" in claim:
        denom = abs(published) if published != 0 else 1.0
        if diff / denom <= claim["tolerance_rel"]:
            return True
    return False


def _check_interval(claim: dict, value):
    """Problem with an {estimate, lo, hi, level} result, or None."""
    if not isinstance(value, dict) or not all(isinstance(value.get(k), (int, float)) and not isinstance(value.get(k), bool)
                                              for k in ("estimate", "lo", "hi", "level")):
        return "result must be {estimate, lo, hi, level}"
    if value["lo"] > value["hi"]:
        return "lo > hi"
    if abs(value["level"] - claim["interval_level"]) > 1e-9:
        return f"interval level {value['level']} differs from the frozen {claim['interval_level']}"
    return None


def _g(x) -> str:
    return f"{x:.3g}"


def reading(claim: dict, value: dict) -> str:
    """Plain-words reading of an estimate. States what the data make likely; no verdict, no guessed threshold."""
    est, lo, hi = _g(value["estimate"]), _g(value["lo"]), _g(value["hi"])
    if value["hi"] - value["lo"] <= 1e-12 * max(1.0, abs(value["estimate"])):
        # A zero-width interval is not precision: it comes from a ceiling or floor (all or none), or from too few
        # distinct outcomes for the resampling (estimate-first test, 2026-12-15).
        return (f"The interval has zero width (estimate {est}, {value['level']:.4g} interval [{lo}, {hi}]). This does "
                f"not show precision: it usually means a ceiling or floor (all or none) or too few distinct outcomes for "
                f"the resampling. Check for that, use an exact interval, and do not read this as a settled value.")
    span = f"most plausibly between {lo} and {hi} (estimate {est}, {value['level']:.4g} interval)"
    ne = claim.get("no_effect")
    if ne is None:
        return f"The value is {span}."
    if value["lo"] > ne:
        return f"No effect ({_g(ne)}) is unlikely given the data: the value is probably above it, {span}."
    if value["hi"] < ne:
        return f"No effect ({_g(ne)}) is unlikely given the data: the value is probably below it, {span}."
    return (f"The data are compatible with no effect ({_g(ne)}) and with values from {lo} to {hi}; they do not settle the direction "
            f"(estimate {est}, {value['level']:.4g} interval).")


def _judge_rule(claim: dict, value) -> tuple:
    problem = _check_interval(claim, value)
    if problem:
        return "invalid", problem
    lo, hi = value["lo"], value["hi"]
    r = claim["rule"]
    if r["type"] == "above":
        t = r["threshold"]
        return ("supported" if lo > t else "not_supported" if hi < t else "inconclusive"), ""
    if r["type"] == "below":
        t = r["threshold"]
        return ("supported" if hi < t else "not_supported" if lo > t else "inconclusive"), ""
    a, b = r["bounds"]
    return ("supported" if a <= lo and hi <= b else "not_supported" if hi < a or lo > b else "inconclusive"), ""


def verify(run_dir: Path) -> dict:
    run_dir = Path(run_dir)
    spec = specmod.load_frozen(run_dir)
    runlog.verify_chain(run_dir)
    results_path = run_dir / "outputs" / "results.json"
    if not results_path.exists():
        raise VerifyError("outputs/results.json not found; nothing to verify")
    results = read_json(results_path)

    claims_out = []
    for c in spec["claims"]:
        cid = c["id"]
        if cid not in results and c.get("report") == "estimate":
            claims_out.append({"id": cid, "report": "estimate", "result": None, "status": "missing", "note": "", "reading": ""})
            continue
        if cid not in results:
            status, value, diff = "missing", None, None
        elif c.get("report") == "estimate":
            value = results[cid]
            problem = _check_interval(c, value)
            claims_out.append({"id": cid, "report": "estimate", "result": value,
                               "status": "invalid" if problem else "estimated",
                               "note": problem or "", "reading": "" if problem else reading(c, value)})
            continue
        elif "rule" in c:
            value, diff = results[cid], None
            status, note = _judge_rule(c, value)
            claims_out.append({"id": cid, "rule": c["rule"], "result": value, "status": status, "note": note})
            continue
        else:
            value = results[cid]
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                status, diff = "invalid", None
            else:
                diff = value - c["published"]
                status = "reproduced" if _within(c["published"], value, c) else "discrepancy"
        claims_out.append({"id": cid, "published": c.get("published"), "reproduced": value, "difference": diff, "status": status})

    extra = sorted(set(results) - {c["id"] for c in spec["claims"]})
    counts = {}
    for c in claims_out:
        counts[c["status"]] = counts.get(c["status"], 0) + 1
    verdict = {
        "run": spec["id"],
        "verified_at": now_iso(),
        "results_sha256": sha256_file(results_path),
        "spec_sha256": specmod.spec_hash(spec),
        "claims": claims_out,
        "counts": counts,
        "unregistered_results": extra,  # numbers reported that were not preregistered: do not treat as findings
        "all_reproduced": all(c["status"] == "reproduced" for c in claims_out),  # meaningful for reproduction runs only
    }
    write_json(run_dir / "verdict.json", verdict)
    runlog.append(run_dir, "verify", "verdict computed", {"counts": counts, "results_sha256": verdict["results_sha256"]})
    return verdict
