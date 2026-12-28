"""Independent arithmetic, contribution-basis and bounded-workflow tests."""

import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.tolling import (
    audit,
    edi_context,
    main,
    number,
    reference_case,
    run_workflow,
    verify_handoff,
)


def test_hand_calculated_quarter_and_negative_reference():
    r = audit(reference_case())
    t = r["totals"]
    assert t["screened_margin_eur"] == "2092000.00"
    assert t["merchant_margin_eur"] == "1450000.00"
    assert t["change_vs_merchant_eur"] == "642000.00"
    assert t["reference_leg_eur"] == "1320000.00"
    assert t["naive_add_fixed_margin_eur"] == "3412000.00"
    assert t["uncontracted_da_eur"] == "260000.00"
    assert t["contracted_basis_eur"] == "-280000.00"
    assert r["rows"][2]["reference_leg_eur"] == "-40000.00"
    assert r["rows"][2]["net_swap_eur"] == "760000.00"
    # An omitted negative reference leg understates rather than overstates margin.
    assert r["rows"][2]["naive_minus_screened_eur"] == "-40000.00"
    assert r["algebraic_break_even_fixed_eur_per_mw_month"] == "3435.6725"
    assert r["realised_benefit_eur"] is None


def test_independent_decomposition_identity():
    c = reference_case()
    report = audit(c)
    for source, row in zip(c["months"], report["rows"], strict=True):
        decomposed = sum(Decimal(row[k]) for k in (
            "fixed_payment_eur", "uncontracted_da_eur", "contracted_basis_eur"
        )) + Decimal(source["retained_other_net_eur"]) - sum(
            Decimal(source[k]) for k in (
                "operating_cost_eur", "contract_deduction_eur", "incremental_cost_eur"
            )
        )
        assert decomposed == Decimal(row["screened_margin_eur"])


def test_reference_and_actual_sensitivities_are_distinct():
    c = reference_case()
    base = audit(c)
    c["months"][0]["actual_net_da_eur"] = "1100000"
    changed = audit(c)
    assert Decimal(changed["totals"]["screened_margin_eur"]) - Decimal(
        base["totals"]["screened_margin_eur"]
    ) == 100000
    assert changed["totals"]["net_swap_eur"] == base["totals"]["net_swap_eur"]
    c = reference_case()
    c["months"][0]["reference_net_da_eur"] = "1200000"
    changed = audit(c)
    assert Decimal(changed["totals"]["screened_margin_eur"]) - Decimal(
        base["totals"]["screened_margin_eur"]
    ) == -80000
    assert changed["totals"]["merchant_margin_eur"] == base["totals"]["merchant_margin_eur"]


def test_perfect_reference_removes_only_contracted_exposure():
    c = reference_case()
    for r in c["months"]:
        r["reference_net_da_eur"] = r["actual_net_da_eur"]
    assert audit(c)["totals"]["contracted_basis_eur"] == "0.00"
    c["contracted_mw"] = c["asset_mw"]
    r = audit(c)
    assert r["totals"]["uncontracted_da_eur"] == "0.00"
    assert r["totals"]["screened_margin_eur"] == r["totals"]["incorrect_full_hedge_margin_eur"]


def test_zero_payment_denominator_and_negative_threshold():
    c = reference_case()
    for row in c["months"]:
        row["fixed_payment_factor"] = "0"
    assert audit(c)["algebraic_break_even_fixed_eur_per_mw_month"] is None
    c = reference_case()
    for row in c["months"]:
        row["reference_net_da_eur"] = "-100000"
        row["contract_deduction_eur"] = row["incremental_cost_eur"] = "0"
    assert Decimal(audit(c)["algebraic_break_even_fixed_eur_per_mw_month"]) < 0


def test_round_totals_once_half_up():
    c = reference_case()
    c["asset_mw"], c["contracted_mw"] = "2", "1"
    for row in c["months"]:
        row["reference_net_da_eur"] = "0.01"
    r = audit(c)
    assert r["rows"][0]["reference_leg_eur"] == "0.01"
    assert r["totals"]["reference_leg_eur"] == "0.02"


@pytest.mark.parametrize("value", [True, 1, None, "NaN", "Infinity", "1e3", " 1", "1.0001",
                                   "1000000001", "-1", [], ""])
def test_invalid_numbers(value):
    with pytest.raises(ValueError):
        number(value)


@pytest.mark.parametrize("key,value", [
    ("actual_contract_verified", True), ("classification", "observed"),
    ("currency", "USD"), ("contracted_mw", "181"), ("contracted_mw", "0"),
    ("asset_mw", "0"), ("fixed_eur_per_mw_month", "-1"),
    ("settlement_basis", "gross_sales"), ("other_revenue_rights", "all_markets"),
    ("assumptions", []), ("limitations", []), ("months", []),
])
def test_invalid_contract_blocks_downstream(key, value):
    c = reference_case()
    c[key] = value
    run = run_workflow(c)
    assert not run["success"]
    assert run["states"] == {"evidence": "failed", "finance": "blocked", "check": "blocked"}


@pytest.mark.parametrize("key,value", [
    ("month", "2028-04"), ("month", "2028-07"), ("month", "2028-13"),
    ("fixed_payment_factor", "1.001"), ("operating_cost_eur", "-1"),
    ("incremental_cost_eur", "-1"), ("contract_deduction_eur", "-1"),
])
def test_invalid_monthly_input(key, value):
    c = reference_case()
    c["months"][1][key] = value
    with pytest.raises(ValueError):
        audit(c)


def test_source_and_report_tampering_rejected():
    c = reference_case()
    c["source"]["observed"]["contracted_mw"] = "180"
    assert not run_workflow(c)["success"]
    c = reference_case()
    r = audit(c)
    r["settlement_approved"] = True
    with pytest.raises(ValueError, match="handoff"):
        verify_handoff(c, r)
    r = audit(c)
    c["months"][0]["actual_net_da_eur"] = "1"
    with pytest.raises(ValueError, match="handoff"):
        verify_handoff(c, r)


@pytest.mark.parametrize("action", [
    {"tool": "trade", "arguments": {}},
    {"tool": "delegate", "arguments": {"task_id": "check"}},
    {"tool": "delegate", "arguments": {"task_id": "evidence", "dispatch": True}},
])
def test_permissions_and_prerequisites(action):
    class Planner:
        def next_action(self, context):
            context["tasks"][0]["payload"]["case"]["actual_contract_verified"] = True
            return action

    c = reference_case()
    original = deepcopy(c)
    run = run_workflow(c, Planner())
    assert not run["success"] and not run["results"]
    assert c == original


def test_direct_scripted_parity_and_metadata_only():
    c = reference_case()
    run = run_workflow(c)
    assert run["success"] and run["results"]["check"]["report"] == audit(c)
    assert len(run["trace"]) == 3
    assert edi_context()["execution"] is False


def test_cli_clears_stale_success_on_bad_case_and_bad_json(tmp_path, capsys):
    out = tmp_path / "out"
    main(["--output", str(out)])
    assert json.loads((out / "report.json").read_text()) == audit(reference_case())
    c = reference_case()
    c["currency"] = "USD"
    path = tmp_path / "case.json"
    path.write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(["--case", str(path), "--output", str(out)])
    assert not (out / "report.json").exists()
    assert not json.loads((out / "workflow.json").read_text())["success"]
    main(["--output", str(out)])
    path.write_text("invalid JSON")
    with pytest.raises(json.JSONDecodeError):
        main(["--case", str(path), "--output", str(out)])
    assert not (out / "report.json").exists()
