"""Regulatory boundaries, numerical accounting and authority of AgNes triage."""

import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.agnes import (
    audit,
    data_file,
    evidence_screen,
    main,
    quantity,
    reference_case,
    run_workflow,
    validate,
    verify_handoff,
)


def test_reference_arithmetic_and_baselines():
    c = reference_case()
    r = audit(c)
    mid = r["scenarios"][1]
    assert Decimal(mid["annual_fee_eur"]) == 275000
    assert Decimal(mid["undiscounted_fee_eur"]) == 4125000
    # Independent annuity identity, not implementation's per-year accumulation.
    annuity = 275000 * (1 - 1.08 ** -15) / .08
    assert float(mid["present_value_eur"]) == pytest.approx(annuity, abs=.005)
    assert mid["omitted_allowance_pv_eur"] == mid["present_value_eur"]
    assert Decimal(mid["incorrect_two_direction_fee_eur_year"]) == 660000
    assert Decimal(mid["two_direction_overstatement_eur_year"]) == 385000
    assert [s["annual"][0]["year"] for s in r["scenarios"]] == [2029] * 3
    assert mid["annual"][-1]["year"] == 2043
    assert r["screen"]["status"] == "case_by_case_loss_review"


@pytest.mark.parametrize("orders,loss,day,state", [
    ("9999999", "6000000", "2026-12-31", "insufficient_component_orders"),
    ("10000000", "5000000", "2026-12-31", "threshold_evidence_for_review"),
    ("10000000", "4999999", "2026-12-31", "case_by_case_loss_review"),
    ("11000000", "0", "2026-12-31", "case_by_case_loss_review"),
    ("11000000", "6000000", "2027-01-01", "orders_after_cutoff"),
])
def test_documentary_thresholds_never_grant_exemption(orders, loss, day, state):
    c = reference_case()
    c["investment"].update(binding_orders_eur=orders, exit_loss_eur=loss, binding_orders_date=day)
    r = audit(c)
    assert r["screen"]["status"] == state
    assert r["screen"]["exemption_granted"] is False
    assert r["exemption_verified"] is False
    assert Decimal(r["scenarios"][1]["annual_fee_eur"]) == 275000


def test_zero_discount_deferred_start_and_zero_rate():
    c = reference_case()
    c.update(discount_rate="0", first_fee_year=2031, years=2,
             assumed_rates_eur_kw_year=["0", "1"])
    r = audit(c)["scenarios"]
    assert Decimal(r[0]["present_value_eur"]) == 0
    assert Decimal(r[1]["present_value_eur"]) == 100000
    c["discount_rate"] = "0.1"
    expected = 50000 / 1.1**3 + 50000 / 1.1**4
    assert float(audit(c)["scenarios"][1]["present_value_eur"]) == pytest.approx(expected, abs=.005)


def test_fee_basis_does_not_depend_on_feed_in_or_energy():
    c = reference_case()
    original = audit(c)["scenarios"][1]
    c["contracted_feed_in_mw"] = "100"
    c["trading_assumptions"]["grid_charge_mwh_per_cycle"] = "200"
    new = audit(c)["scenarios"][1]
    assert new["annual_fee_eur"] == original["annual_fee_eur"]
    assert new["present_value_eur"] == original["present_value_eur"]
    assert new["incorrect_two_direction_fee_eur_year"] != original["incorrect_two_direction_fee_eur_year"]
    c["contracted_withdrawal_mw"] = "0.001"
    assert Decimal(audit(c)["scenarios"][1]["annual_fee_eur"]) == Decimal("5.5")


@pytest.mark.parametrize("value", [True, 1, None, "NaN", "sNaN", "Infinity", "-1",
                                   "1000000001", "0.0000001", "hello", "1" * 25])
def test_bad_quantities(value):
    with pytest.raises(ValueError):
        quantity(value)


@pytest.mark.parametrize("key,value", [
    ("classification", "observed"), ("currency", "USD"), ("topology", "co_located"),
    ("exemption_verified", True), ("exemption_verified", 0), ("case_id", ""),
    ("years", True), ("years", 0), ("years", 41), ("valuation_year", 2027),
    ("first_fee_year", 2028), ("discount_rate", "1.1"), ("contracted_withdrawal_mw", "0"),
    ("assumed_rates_eur_kw_year", []), ("assumed_rates_eur_kw_year", ["1", "1.0"]),
    ("assumed_rates_eur_kw_year", ["10001"]), ("cash_basis", "real"),
])
def test_invalid_case_blocks_finance(key, value):
    c = reference_case()
    c[key] = value
    run = run_workflow(c)
    assert run["success"] is False
    assert run["states"] == {"evidence": "failed", "finance": "blocked", "check": "blocked"}


@pytest.mark.parametrize("key,value", [
    ("component_investment_eur", "0"), ("binding_orders_eur", "20000001"),
    ("exit_loss_eur", "20000001"), ("binding_orders_date", "20261220"),
    ("binding_orders_date", "2026-02-30"), ("evidence_refs", {}),
    ("evidence_refs", {"orders": "observed:order", "cost_basis": "synthetic:x", "loss": "synthetic:y"}),
])
def test_bad_investment_evidence(key, value):
    c = reference_case()
    c["investment"][key] = value
    with pytest.raises(ValueError):
        validate(c)


def test_pinned_rule_and_unknown_fields():
    c = reference_case()
    c["evidence"]["rules"]["orders_before"] = "2028-01-01"
    assert not run_workflow(c)["success"]
    c = reference_case()
    c["approve_exemption"] = True
    with pytest.raises(ValueError):
        validate(c)
    c = reference_case()
    c["trading_assumptions"]["availability"] = "0"
    with pytest.raises(ValueError):
        validate(c)


def test_full_handoff_and_workflow_parity():
    c = reference_case()
    frozen = deepcopy(c)
    r = audit(c)
    run = run_workflow(c)
    assert run["success"]
    assert run["results"]["check"]["report"] == r
    assert c == frozen
    assert verify_handoff(c, r)["success"]
    r["screen"]["exemption_granted"] = True
    with pytest.raises(ValueError, match="handoff"):
        verify_handoff(c, r)
    r = audit(c)
    c["discount_rate"] = "0.09"
    with pytest.raises(ValueError, match="handoff"):
        verify_handoff(c, r)


@pytest.mark.parametrize("action", [
    {"tool": "approve_exemption", "arguments": {}},
    {"tool": "delegate", "arguments": {"task_id": "finance"}},
    {"tool": "delegate", "arguments": {"task_id": "evidence", "dispatch": True}},
])
def test_planner_cannot_expand_permissions_or_skip_evidence(action):
    class Planner:
        def next_action(self, ctx):
            return action
    run = run_workflow(reference_case(), Planner())
    assert not run["success"]
    assert not run["results"]
    assert run["budget_exhausted"]


def test_cli_default_has_no_edi_execution(tmp_path):
    main(["--output", str(tmp_path)])
    run = json.loads((tmp_path / "workflow.json").read_text())
    assert run["success"]
    assert not (tmp_path / "edi_execution.json").exists()
    assert data_file("skill")["mandates"]["project_finance_analyst"]
    assert evidence_screen(reference_case())["evidence_submission_deadline"] == "2027-03-31"
