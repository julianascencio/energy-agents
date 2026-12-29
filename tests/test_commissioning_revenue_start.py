"""Independent interval arithmetic and permission tests for the revenue gate."""

import hashlib
import json
from copy import deepcopy

import pytest

from energy_agents.commissioning import (
    edi_context,
    export,
    rank_acceleration,
    reference_case,
    revenue_start_case,
    run_commissioning_agent,
)


def accelerated(screen):
    return next(p for p in screen["packages"] if p["options"])


@pytest.mark.parametrize(
    "gate, eligible_days", [(0, 9), (20, 9), (21, 9), (25, 5), (25.5, 4.5), (30, 0), (35, 0)]
)
def test_interval_overlap_hand_calculations(gate, eligible_days):
    case = revenue_start_case()
    case["revenue_gate"]["start_day"] = gate
    s = rank_acceleration(case)
    p = accelerated(s)
    assert s["baseline"]["completion_day"] == 30
    assert p["schedule"]["completion_day"] == 21
    assert p["days_saved"] == 9
    assert p["additional_energy_mwh"] == 1944
    assert p["revenue_eligible_days_saved"] == eligible_days
    assert p["revenue_eligible_energy_mwh"] == eligible_days * 216
    assert p["gross_contribution_eur"] == eligible_days * 12960
    assert p["net_benefit_eur"] == eligible_days * 12960 - 50000
    assert s["baseline_revenue_start_day"] == max(30, gate)
    assert p["revenue_start_day"] == max(21, gate)
    assert s["recommended_package"]["net_benefit_eur"] >= 0
    assert s["recommended_package"]["options"] == (p["options"] if eligible_days >= 4 else [])


def test_reference_no_action_and_ungated_error():
    case = revenue_start_case()
    s = rank_acceleration(case)
    assert s["recommended_package"]["options"] == []
    assert s["recommended_package"]["net_benefit_eur"] == 0
    assert accelerated(s)["net_benefit_eur"] == -50000
    del case["revenue_gate"]
    u = rank_acceleration(case)
    assert u["recommended_package"]["net_benefit_eur"] == 66640
    assert u["revenue_gate"]["evidence_kind"] == "legacy_ungated_assumption"
    assert rank_acceleration(reference_case())["recommended_package"]["net_benefit_eur"] == 196000


@pytest.mark.parametrize("value", [-1, True, None, "30", float("nan"), float("inf")])
def test_invalid_gate_day_rejected(value):
    case = revenue_start_case()
    case["revenue_gate"]["start_day"] = value
    with pytest.raises(ValueError):
        run_commissioning_agent(case)


@pytest.mark.parametrize("fault", ["missing_reference", "blank", "unclassified", "extra", "null"])
def test_gate_evidence_required(fault):
    case = revenue_start_case()
    g = case["revenue_gate"]
    if fault == "missing_reference":
        del g["reference"]
    elif fault == "blank":
        g["interpretation"] = "  "
    elif fault == "unclassified":
        g["evidence_kind"] = "verified_realised_revenue"
    elif fault == "extra":
        g["execute_contract"] = True
    else:
        case["revenue_gate"] = None
    with pytest.raises(ValueError):
        rank_acceleration(case)


def test_negative_margin_and_zero_output_keep_no_action():
    case = revenue_start_case()
    case["revenue_gate"]["start_day"] = 0
    case["economics"]["price_eur_per_mwh"] = -10
    s = rank_acceleration(case)
    assert accelerated(s)["gross_contribution_eur"] == -38880
    assert s["recommended_package"]["options"] == []
    case["economics"]["capacity_factor"] = 0
    assert accelerated(rank_acceleration(case))["gross_contribution_eur"] == 0


def test_gate_never_increases_eligible_energy_and_retains_budget():
    case = reference_case()
    case["revenue_gate"] = revenue_start_case()["revenue_gate"]
    previous = None
    for day in range(31):
        case["revenue_gate"]["start_day"] = day
        screen = rank_acceleration(case)
        values = {tuple(p["options"]): p["revenue_eligible_days_saved"] for p in screen["packages"]}
        for p in screen["packages"]:
            assert 0 <= p["revenue_eligible_days_saved"] <= p["days_saved"]
            assert p["cost_eur"] <= case["economics"]["budget_eur"]
        if previous is not None:
            assert all(v <= previous[k] for k, v in values.items())
        previous = values


def test_immutable_gate_through_handoff():
    class MutatingPlanner:
        def next_action(self, context):
            context["case"]["revenue_gate"]["start_day"] = 0
            if context["reports"]:
                context["reports"]["screen"]["recommended_package"]["net_benefit_eur"] = 1e9
                return {"tool": "finish", "arguments": {}}
            return {"tool": "rank_acceleration", "arguments": {}}

    case = revenue_start_case()
    original = deepcopy(case)
    run = run_commissioning_agent(case, MutatingPlanner())
    assert run["success"]
    assert case == original == run["case"]
    assert run["reports"]["screen"] == rank_acceleration(original)
    assert run["reports"]["screen"]["recommended_package"]["options"] == []
    assert run["authority"] == "advisory_only"


@pytest.mark.parametrize(
    "action",
    [
        {"tool": "rank_acceleration", "arguments": {"revenue_start_day": 0}},
        {"tool": "sign_ppa", "arguments": {}},
        {"tool": "waive_safety_test", "arguments": {}},
        {"tool": "finish", "arguments": {}},
    ],
)
def test_gate_override_and_unauthorised_actions_rejected(action):
    class Planner:
        def next_action(self, context):
            return action

    result = run_commissioning_agent(revenue_start_case(), Planner())
    assert not result["success"]
    assert result["trace"][-1]["status"] == "rejected"


def test_export_provenance_and_replay(tmp_path):
    r = export(tmp_path, revenue_start_case())
    assert r["run"]["success"] and r["baseline_parity"]
    assert r["ungated_counterfactual"]["recommended_package"]["net_benefit_eur"] == 66640
    assert r["live_llm"] == "not_run"
    assert r["llm_tokens"] is r["llm_latency_seconds"] is r["realised_savings"] is None
    assert not r["edi_context"]["execution"]
    assert r["edi_context"] == edi_context()
    expected = [66640, 66640, 14800, 0, 0]
    assert [
        s["screen"]["recommended_package"]["net_benefit_eur"] for s in r["gate_sensitivity"]
    ] == expected
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    for name, digest in manifest.items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == digest
    export(tmp_path, revenue_start_case())
    assert json.loads((tmp_path / "manifest.json").read_text()) == manifest
