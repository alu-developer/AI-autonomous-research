"""Preregistration. A spec names every claim and how it will be judged BEFORE any run.

Three kinds of claim:
- estimate (the default for a first-of-its-kind question, rules step 2):
                {"id", "description", "report": "estimate", "interval_level": 0.95, "no_effect": 0 (optional)}
  No verdict and no threshold: the result is {"estimate", "lo", "hi", "level"} and the report states it with
  its interval and a plain reading. `no_effect` is the value that means "no effect" by definition (0 for a
  difference, 0.5 for an AUROC), never a guessed smallest effect;
- reproduction: {"id", "description", "published": number, "tolerance_abs" and/or "tolerance_rel"}
  (also used for expected counts, e.g. "published": 0 flags expected in an audit);
- hypothesis:   {"id", "description", "rule": {...}, "interval_level": 0.975}, only where a concrete decision
  needs a yes/no answer (rules step 2)
  with rule {"type": "above", "threshold": t}, {"type": "below", "threshold": t} or
  {"type": "inside", "bounds": [a, b]} (equivalence). The result for such a claim is
  {"estimate": x, "lo": l, "hi": h, "level": L}; see verify.py for the verdicts.

Counters: post-hoc selection bias, metric misuse, benchmark cherry-picking.
Once frozen, the spec's hash is stored in spec.lock; the verifier refuses a changed spec.
"""
from pathlib import Path

from .util import canonical_json, now_iso, read_json, sha256_bytes, write_json

REQUIRED_TOP = ("id", "target", "claims")


class SpecError(Exception):
    pass


def validate(spec: dict) -> None:
    for key in REQUIRED_TOP:
        if key not in spec:
            raise SpecError(f"spec missing '{key}'")
    if not spec["claims"]:
        raise SpecError("spec has no claims")
    seen = set()
    for c in spec["claims"]:
        for key in ("id", "description"):
            if key not in c:
                raise SpecError(f"claim missing '{key}': {c}")
        if c["id"] in seen:
            raise SpecError(f"duplicate claim id {c['id']}")
        seen.add(c["id"])
        if c.get("report") == "estimate":
            _validate_estimate(c)
        elif "rule" in c:
            _validate_rule(c)
        else:
            if "published" not in c:
                raise SpecError(f"claim {c['id']} needs 'report': 'estimate', 'published' (reproduction) or 'rule' (hypothesis)")
            if "tolerance_abs" not in c and "tolerance_rel" not in c:
                raise SpecError(f"claim {c['id']} needs tolerance_abs or tolerance_rel (decide before running)")


RULE_TYPES = ("above", "below", "inside")


def _validate_rule(c: dict) -> None:
    r = c["rule"]
    if not isinstance(r, dict) or r.get("type") not in RULE_TYPES:
        raise SpecError(f"claim {c['id']}: rule type must be one of {RULE_TYPES}")
    if r["type"] in ("above", "below") and not isinstance(r.get("threshold"), (int, float)):
        raise SpecError(f"claim {c['id']}: rule '{r['type']}' needs a numeric threshold")
    if r["type"] == "inside":
        b = r.get("bounds")
        if not (isinstance(b, list) and len(b) == 2 and b[0] < b[1]):
            raise SpecError(f"claim {c['id']}: rule 'inside' needs bounds [a, b] with a < b")
    _validate_level(c)


def _validate_estimate(c: dict) -> None:
    if "rule" in c:
        raise SpecError(f"claim {c['id']}: an estimate claim has no verdict rule (use one or the other)")
    _validate_level(c)
    ne = c.get("no_effect")
    if ne is not None and (not isinstance(ne, (int, float)) or isinstance(ne, bool)):
        raise SpecError(f"claim {c['id']}: no_effect must be a number")


def _validate_level(c: dict) -> None:
    lvl = c.get("interval_level")
    if not isinstance(lvl, (int, float)) or not 0 < lvl < 1:
        raise SpecError(f"claim {c['id']}: estimate and hypothesis claims need interval_level in (0, 1), fixed before running")


def spec_hash(spec: dict) -> str:
    return sha256_bytes(canonical_json(spec))


def freeze(run_dir: Path) -> str:
    """Validate spec.json and write spec.lock. Refuses to re-freeze a different spec."""
    run_dir = Path(run_dir)
    spec = read_json(run_dir / "spec.json")
    validate(spec)
    h = spec_hash(spec)
    lock = run_dir / "spec.lock"
    if lock.exists():
        old = read_json(lock)["sha256"]
        if old != h:
            raise SpecError("spec already frozen with a different content; create a new run instead")
        return h
    write_json(lock, {"sha256": h, "frozen_at": now_iso()})
    return h


def load_frozen(run_dir: Path) -> dict:
    """Load spec and check it still matches the lock."""
    run_dir = Path(run_dir)
    lock = run_dir / "spec.lock"
    if not lock.exists():
        raise SpecError("spec is not frozen; run 'freeze' before verifying")
    spec = read_json(run_dir / "spec.json")
    validate(spec)
    if spec_hash(spec) != read_json(lock)["sha256"]:
        raise SpecError("spec.json changed after freezing (post-hoc change); the run is invalid")
    return spec
