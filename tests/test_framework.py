import json
from pathlib import Path

import pytest

from airesearch import budget, cli, discrimination, gate, runlog, sanity, spec, verify
from airesearch.util import write_json

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def root(tmp_path):
    (tmp_path / "budget").mkdir()
    write_json(tmp_path / "budget" / "config.json", {"monthly_cap_eur": 50, "per_run_cap_eur": 10})
    return tmp_path


def make_run(root, tol=0.01):
    cli.main(["new-run", "r1"], root=root)
    d = root / "runs" / "r1"
    s = json.loads((d / "spec.json").read_text())
    s["claims"] = [
        {"id": "a", "description": "A", "published": 1.0, "tolerance_abs": tol},
        {"id": "b", "description": "B", "published": 2.0, "tolerance_rel": 0.05},
    ]
    write_json(d / "spec.json", s)
    cli.main(["freeze", "r1"], root=root)
    return d


def add_reviews(d):
    (d / "design-review.md").write_text("review log\n")
    (d / "results-audit.md").write_text("audit log\n")


def test_full_flow_and_report_without_human(root):
    d = make_run(root)
    write_json(d / "outputs" / "results.json", {"a": 1.005, "b": 2.5})
    cli.main(["verify", "r1"], root=root)
    v = json.loads((d / "verdict.json").read_text())
    assert [c["status"] for c in v["claims"]] == ["reproduced", "discrepancy"]
    assert not v["all_reproduced"]
    with pytest.raises(gate.GateError) as e:  # no report while the blind review and audit files are missing
        gate.report(d)
    assert "design-review.md" in str(e.value) and "results-audit.md" in str(e.value)
    add_reviews(d)
    text = gate.report(d)  # no human needed
    assert "discrepancy" in text  # failures are reported, not hidden
    assert "not reviewed by a human expert" in text


def test_optional_human_accept_is_named(root):
    d = make_run(root)
    write_json(d / "outputs" / "results.json", {"a": 1.0, "b": 2.0})
    verify.verify(d)
    add_reviews(d)
    cli.main(["approve", "r1", "--reviewer", "Alice", "--decision", "accept"], root=root)
    assert "accepted by Alice" in gate.report(d)


def test_results_changed_after_verdict_blocks_report(root):
    d = make_run(root)
    write_json(d / "outputs" / "results.json", {"a": 1.0, "b": 2.0})
    verify.verify(d)
    add_reviews(d)
    write_json(d / "outputs" / "results.json", {"a": 1.0, "b": 9.0})  # edited after verify
    with pytest.raises(gate.GateError):
        gate.report(d)


def test_spec_change_after_freeze_is_rejected(root):
    d = make_run(root)
    s = json.loads((d / "spec.json").read_text())
    s["claims"][0]["tolerance_abs"] = 0.5  # loosen tolerance after seeing results
    write_json(d / "spec.json", s)
    write_json(d / "outputs" / "results.json", {"a": 1.3, "b": 2.0})
    with pytest.raises(spec.SpecError):
        verify.verify(d)


def test_unregistered_and_missing_results(root):
    d = make_run(root)
    write_json(d / "outputs" / "results.json", {"a": 1.0, "zzz": 9.9})
    v = verify.verify(d)
    assert v["counts"] == {"reproduced": 1, "missing": 1}
    assert v["unregistered_results"] == ["zzz"]


def test_spec_requires_tolerance_before_run(root):
    cli.main(["new-run", "r2"], root=root)
    d = root / "runs" / "r2"
    s = json.loads((d / "spec.json").read_text())
    del s["claims"][0]["tolerance_abs"]
    write_json(d / "spec.json", s)
    with pytest.raises(spec.SpecError):
        spec.freeze(d)


def test_log_tamper_detected(root):
    d = make_run(root)
    cli.main(["log", "r1", "failure", "first attempt crashed"], root=root)
    assert runlog.verify_chain(d) >= 3
    lines = (d / "log.jsonl").read_text().splitlines()
    tampered = json.loads(lines[-1])
    tampered["message"] = "everything fine"
    lines[-1] = json.dumps(tampered, sort_keys=True)
    (d / "log.jsonl").write_text("\n".join(lines) + "\n")
    with pytest.raises(runlog.LogError):
        runlog.verify_chain(d)


def test_deleted_log_entry_detected(root):
    d = make_run(root)
    cli.main(["log", "r1", "failure", "crash"], root=root)
    lines = (d / "log.jsonl").read_text().splitlines()
    (d / "log.jsonl").write_text("\n".join(lines[:1] + lines[2:]) + "\n")
    with pytest.raises(runlog.LogError):
        runlog.verify_chain(d)


def test_rejected_review_blocks_report(root):
    d = make_run(root)
    write_json(d / "outputs" / "results.json", {"a": 1.0, "b": 2.0})
    verify.verify(d)
    add_reviews(d)
    gate.approve(d, "Bob", "reject", "suspicious")
    with pytest.raises(gate.GateError):
        gate.report(d)


def test_verdict_changed_after_review_blocks_report(root):
    d = make_run(root)
    write_json(d / "outputs" / "results.json", {"a": 1.0, "b": 2.0})
    verify.verify(d)
    add_reviews(d)
    gate.approve(d, "Bob", "accept")
    write_json(d / "outputs" / "results.json", {"a": 5.0, "b": 2.0})
    verify.verify(d)  # new verdict
    with pytest.raises(gate.GateError):
        gate.report(d)


def test_budget_caps(root):
    budget.spend(root, "r1", 8, "api", when="2026-11-02T00:00:00Z")
    with pytest.raises(budget.BudgetError):
        budget.spend(root, "r1", 3, "api", when="2026-11-03T00:00:00Z")  # per-run cap 10
    for i in range(2, 6):
        budget.spend(root, f"r{i}", 10, "api", when="2026-11-04T00:00:00Z")  # total 48
    with pytest.raises(budget.BudgetError):
        budget.spend(root, "r9", 5, "api", when="2026-11-05T00:00:00Z")  # monthly cap 50
    budget.spend(root, "r9", 5, "api", when="2026-12-01T00:00:00Z")  # new month is fine


def make_hyp_run(root):
    cli.main(["new-run", "h1"], root=root)
    d = root / "runs" / "h1"
    s = json.loads((d / "spec.json").read_text())
    s["claims"] = [
        {"id": "up", "description": "effect > 0", "rule": {"type": "above", "threshold": 0}, "interval_level": 0.975},
        {"id": "eq", "description": "control null", "rule": {"type": "inside", "bounds": [-0.15, 0.15]}, "interval_level": 0.975},
        {"id": "down", "description": "effect < 0", "rule": {"type": "below", "threshold": 0}, "interval_level": 0.975},
    ]
    write_json(d / "spec.json", s)
    cli.main(["freeze", "h1"], root=root)
    return d


def test_hypothesis_rules(root):
    d = make_hyp_run(root)
    write_json(d / "outputs" / "results.json", {
        "up": {"estimate": 0.31, "lo": 0.25, "hi": 0.37, "level": 0.975},
        "eq": {"estimate": -0.09, "lo": -0.29, "hi": 0.11, "level": 0.975},
        "down": {"estimate": 0.2, "lo": 0.1, "hi": 0.3, "level": 0.975}})
    v = verify.verify(d)
    assert [c["status"] for c in v["claims"]] == ["supported", "inconclusive", "not_supported"]
    add_reviews(d)
    assert "inconclusive" in gate.report(d)


def test_interval_level_mismatch_is_invalid(root):
    d = make_hyp_run(root)
    r = {"estimate": 0.3, "lo": 0.2, "hi": 0.4, "level": 0.95}  # spec says 0.975 (the Q1-Q3 bug)
    write_json(d / "outputs" / "results.json", {"up": r, "eq": r, "down": r})
    assert {c["status"] for c in verify.verify(d)["claims"]} == {"invalid"}


def test_hypothesis_rule_validated_at_freeze(root):
    cli.main(["new-run", "h2"], root=root)
    d = root / "runs" / "h2"
    s = json.loads((d / "spec.json").read_text())
    s["claims"] = [{"id": "x", "description": "x", "rule": {"type": "inside", "bounds": [1, 0]}, "interval_level": 0.975}]
    write_json(d / "spec.json", s)
    with pytest.raises(spec.SpecError):
        spec.freeze(d)


def test_sanity_checks():
    with pytest.raises(sanity.SanityError):
        sanity.same_draws_differ([0.1, 0.2], [0.1, 0.2])
    sanity.same_draws_differ([0.1, 0.3], [0.1, 0.2])
    with pytest.raises(sanity.SanityError):
        sanity.share_at_bounds([60.0, 3.0, -60.0], -60, 60)
    assert sanity.share_at_bounds([60.0, 3.0, 2.0], -60, 60, max_share=0.5) == 1
    with pytest.raises(sanity.SanityError):
        sanity.not_degenerate([1e-4, -2e-4, 3e-4], reference=[8.1, 2.0, 0.5])  # rounding residue next to a real score
    sanity.not_degenerate([2.7, 0.1, 0.0], reference=[8.1, 2.0, 0.5])
    with pytest.raises(sanity.SanityError):
        sanity.interval_level(0.025, 0.975, 0.975)
    sanity.interval_level(0.0125, 0.9875, 0.975)
    with pytest.raises(sanity.SanityError):
        sanity.resample_count(1000, 10000)


def test_required_inputs(tmp_path):
    ok = tmp_path / "a.csv"; ok.write_text("x\n1\n")
    empty = tmp_path / "b.csv"; empty.write_text("")
    sanity.required_inputs([ok])
    with pytest.raises(sanity.SanityError):
        sanity.required_inputs([ok, tmp_path / "missing.csv"])
    with pytest.raises(sanity.SanityError):
        sanity.required_inputs([empty])


def test_discrimination_flags_unreachable_bound():
    import statistics as st

    def sim(world, rng):
        mu = {"null": 0.0, "effect": 0.3}[world]
        return [rng.gauss(mu, 0.57) for _ in range(30)]  # Q3 control: 30 seeds, per-seed sd 0.57

    def ana(x):
        m, h = st.mean(x), 2.24 * st.stdev(x) / len(x) ** 0.5
        return {"H3a": "supported" if -0.15 <= m - h and m + h <= 0.15 else "not_met",
                "H1": "supported" if m - h > 0 else "not_supported"}

    t = discrimination.run(sim, ana, ["null", "effect"], n=300)
    problems = discrimination.check(t, expect={"H3a": {"null": "supported"}, "H1": {"effect": "supported"}})
    assert any(p.startswith("H3a") for p in problems)  # equivalence bound unreachable with 30 seeds
    assert not any(p.startswith("H1") for p in problems)  # a large effect is detected


def test_gate_blocks_underpowered_primary_and_passes_powered_one():
    import statistics as st

    def sim(world, rng):
        n, mu = {"small_n": (20, 0.2), "big_n": (400, 0.2)}[world]
        return [rng.gauss(mu, 1.0) for _ in range(n)]

    def ana(x):
        m, h = st.mean(x), 1.96 * st.stdev(x) / len(x) ** 0.5
        v = "supported" if m - h > 0 else "not_supported" if m + h < 0 else "inconclusive"
        return {"H1": v}

    t = discrimination.run(sim, ana, ["small_n", "big_n"], n=300)
    assert discrimination.gate(t, ["H1"], world="small_n")       # d = 0.2, n = 20: power about 0.14
    assert not discrimination.gate(t, ["H1"], world="big_n")     # n = 400: power about 0.98
    assert "not simulated" in discrimination.gate(t, ["H1"], world="expected")[0]
    assert discrimination.decisive_rate({"H": {"w": {"inconclusive": 0.3, "supported": 0.7}}}, "H", "w") == 0.7


def test_safeguard_is_below_point_estimate_for_small_pilot():
    import random as r
    rng = r.Random(1)
    pilot = [rng.gauss(0.5, 1.0) for _ in range(15)]
    sg = discrimination.safeguard(pilot)
    assert sg < sum(pilot) / len(pilot)
    assert discrimination.safeguard(pilot, side="upper") > sum(pilot) / len(pilot)


# --- gate fixes P1-P4 (2026-12-14), replaying the cases of studies/gate-rerun/ ---------------------------------

def test_p3_gate_fails_review_setups_d1_coin_flip():
    """Review-setups D1 after calibration (recall 0.6, 15 instances): decisive 98%, but 'add Sonnet' in 32% of the
    no-difference world (studies/gate-rerun/review-setups/gate_results.json)."""
    import json, os
    here = os.path.dirname(os.path.abspath(__file__))
    d = json.load(open(os.path.join(here, "..", "studies", "gate-rerun", "review-setups", "gate_results.json")))
    t = d["15"]["table"]
    assert not discrimination.gate(t, ["D1"], world="calibrated_0.6")            # old gate: passes
    p = discrimination.gate(t, ["D1"], world="calibrated_0.6", null_world="calibrated_0.6",
                            wrong={"D1": ["recommend Opus + Sonnet"]})
    assert any("false verdict" in x for x in p)
    # with a real Sonnet benefit the same rule is a hit, not a false verdict: power 70%
    assert t["D1"]["calibrated_0.6_sonnet+0.15"]["recommend Opus + Sonnet"] > 0.6


def test_p4_gate_flags_outcome_fixed_in_advance():
    """Q2 v1 (proof plus ceiling) and Q3 H3a (symmetry): the same verdict in every world, the null included."""
    t = {"H3": {"expected": {"not supported": 1.0}, "null": {"not supported": 1.0}},
         "H1": {"expected": {"supported": 0.97, "inconclusive": 0.03}, "null": {"inconclusive": 0.95, "supported": 0.05}}}
    p = discrimination.gate(t, ["H3", "H1"], world="expected", null_world="null")
    assert any(x.startswith("H3: outcome fixed in advance") for x in p)
    assert not any(x.startswith("H1") for x in p)
    assert discrimination.fixed_verdict(t, "H1") is None


def test_p1_band_curve_on_q3_h3a():
    """Q3 H3a (band +-0.15, per-seed sd 0.57): at the theory value 0, 600 seeds are decisive; at the band edge no n is.
    The old safeguard world (mean -0.178) had asked for 6,000 seeds."""
    import statistics as st

    def analyse(x):
        m, h = st.fmean(x), 2.64 * st.stdev(x) / len(x) ** 0.5    # 99.17% normal interval
        lo, hi = m - h, m + h
        v = "null" if (lo > -0.15 and hi < 0.15) else "artifact" if (lo > 0.15 or hi < -0.15) else "inconclusive"
        return {"H3a": v}

    curve = discrimination.band_curve(lambda mu, rng: [rng.gauss(mu, 0.57) for _ in range(600)], analyse, "H3a",
                                      [0.0, -0.15], n=200)
    assert curve[0.0] > 0.95 and curve[-0.15] < 0.2


def test_safeguard_docstring_warns_against_band_use():
    assert "band" in discrimination.safeguard.__doc__
