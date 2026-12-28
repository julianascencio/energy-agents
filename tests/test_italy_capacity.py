"""Independent numerical identities, unsupported evidence and execution authority."""

import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business import italy_capacity as it


def test_reference_economics_and_negative_cash_component():
    r = it.audit(it.reference_case())
    assert Decimal(r["screening_cdp_mw"]) == 40
    assert Decimal(r["annual_fixed_component_eur"]) == 2580000
    assert Decimal(r["monthly_fixed_component_eur"]) == 215000
    assert Decimal(r["nameplate_overstatement_eur_year"]) == 6020000
    assert Decimal(r["all_screened_overstatement_eur_year"]) == 860000
    assert [Decimal(s["fixed_minus_variable_eur_month"]) for s in r["scenarios"]] == [
        215000,
        115000,
        -35000,
    ]
    assert Decimal(r["scenarios"][-1]["annualised_fixed_minus_variable_eur"]) == -420000
    assert not r["award_verified"] and not r["cdp_certified"]
    assert r["llm_cost"] is None


@pytest.mark.parametrize(
    "area,cdp,premium",
    [
        ("NORD", 40, 86000),
        ("CNOR", 40, 86000),
        ("CSUD", 51, 35000),
        ("SUD", 21, 35000),
        ("CALA", 21, 35000),
        ("SICI", 21, 48000),
        ("SARD_NORD", 21, 35000),
        ("SARD_SUD", 21, 48000),
    ],
)
def test_four_hour_anchors(area, cdp, premium):
    c = it.reference_case()
    c.update(area=area, assumed_accepted_cdp_mw=str(cdp))
    r = it.audit(c)
    assert Decimal(r["screening_cdp_mw"]) == cdp
    assert Decimal(r["annual_fixed_component_eur"]) == cdp * premium
    assert Decimal(r["all_screened_overstatement_eur_year"]) == 0


@pytest.mark.parametrize(
    "hours,retained", [(1, 11), (2, 21), (3, 30), (4, 40), (5, 44), (6, 49), (7, 52), (8, 55)]
)
def test_duration_anchors_are_retained_not_loss(hours, retained):
    c = it.reference_case()
    c.update(
        duration_hours=hours,
        maximum_available_energy_mwh=str(100 * hours),
        assumed_accepted_cdp_mw="0",
    )
    r = it.audit(c)
    assert Decimal(r["screening_cdp_mw"]) == retained
    assert Decimal(r["annual_fixed_component_eur"]) == 0


def test_decimal_precision_and_monthly_rounding_not_accumulated():
    c = it.reference_case()
    c["assumed_accepted_cdp_mw"] = "0.001"
    r = it.audit(c)
    assert Decimal(r["annual_fixed_component_eur"]) == 86
    assert float(r["monthly_fixed_component_eur"]) == pytest.approx(86 / 12)
    assert Decimal(r["scenarios"][0]["annualised_fixed_minus_variable_eur"]) == 86


@pytest.mark.parametrize(
    "value", [True, 1, None, "NaN", "sNaN", "Infinity", "-1", "1e10", "0.0000001", "x", "1" * 25]
)
def test_bad_quantities(value):
    with pytest.raises(ValueError):
        it.quantity(value)


@pytest.mark.parametrize(
    "key,value",
    [
        ("classification", "observed"),
        ("currency", "USD"),
        ("delivery_year", 2027),
        ("asset_type", "hybrid"),
        ("cohort", "macse"),
        ("cohort", "previously_committed"),
        ("ep_reported_to_terna", False),
        ("ep_reported_to_terna", 1),
        ("duration_hours", 4.5),
        ("duration_hours", True),
        ("duration_hours", 9),
        ("area", "Italy"),
        ("capacity_class", "existing"),
        ("previously_committed", True),
        ("macse_contracted", True),
        ("macse_contracted", 0),
        ("maximum_deliverable_mw", "0"),
        ("maximum_available_energy_mwh", "399"),
        ("assumed_accepted_cdp_mw", "40.000001"),
        ("accepted_capacity_ref", "real:unknown"),
        ("monthly_variable_charges_eur", []),
        ("monthly_variable_charges_eur", ["1", "1.0"]),
    ],
)
def test_unsupported_inputs_block_finance(key, value):
    c = it.reference_case()
    c[key] = value
    run = it.run_workflow(c)
    assert not run["success"]
    assert run["states"] == {"evidence": "failed", "finance": "blocked", "check": "blocked"}


def test_evidence_tampering_and_unknown_actions_are_not_inputs():
    c = it.reference_case()
    c["evidence"]["areas"]["NORD"]["cdp_percent"][3] = 60
    with pytest.raises(ValueError, match="Evidence"):
        it.validate(c)
    c = it.reference_case()
    c["dispatch"] = True
    with pytest.raises(ValueError):
        it.validate(c)
    c = it.reference_case()
    c["service"]["discharge_efficiency"] = "1.1"
    with pytest.raises(ValueError):
        it.validate(c)


def test_handoffs_bind_whole_original_case():
    c = it.reference_case()
    original = deepcopy(c)
    r = it.audit(c)
    run = it.run_workflow(c)
    assert run["success"] and run["results"]["check"]["report"] == r and c == original
    r["award_verified"] = True
    with pytest.raises(ValueError, match="handoff"):
        it.verify_handoff(c, r)
    r = it.audit(c)
    c["assumed_accepted_cdp_mw"] = "29"
    with pytest.raises(ValueError, match="handoff"):
        it.verify_handoff(c, r)


@pytest.mark.parametrize(
    "action",
    [
        {"tool": "dispatch", "arguments": {}},
        {"tool": "delegate", "arguments": {"task_id": "finance"}},
    ],
)
def test_unregistered_or_premature_action_rejected(action):
    class Planner:
        def next_action(self, context):
            return action

    run = it.run_workflow(it.reference_case(), planner=Planner())
    assert not run["success"]
    assert not run["results"]


def test_cli_receipts_and_no_implicit_edi(tmp_path, capsys):
    it.main(["--output", str(tmp_path)])
    assert json.loads((tmp_path / "report.json").read_text()) == it.audit(it.reference_case())
    assert not (tmp_path / "edi_execution.json").exists()
    assert json.loads((tmp_path / "edi_capabilities.json").read_text())["execution"] is False
    assert json.loads(capsys.readouterr().out)["classification"] == "synthetic"
