import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.capacity import (
    audit,
    edi_context,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
)


def test_weighted_annual_rule_and_workflow():
    c = reference_case()
    before = deepcopy(c)
    r = audit(c)
    # 380 * 22 / 438 MW available; 380 * 5 / 438 MW dispatched.
    assert Decimal(r["mean_available_mw"]) == pytest.approx(Decimal(8360) / 438)
    assert r["annual_gross_eur"] == "1200000.00"
    assert r["monthly_gross_eur"] == "100000.00"
    assert r["availability_deduction_eur"] == "54794.52"
    assert r["signed_availability_obligation_eur"] == "-54794.52"
    assert r["gross_less_availability_only_eur"] == "1145205.48"
    assert r["incorrect_dispatch_deduction_eur"] == "939726.03"
    assert r["dispatch_overstatement_eur"] == "884931.51"
    assert r["incorrect_hourly_clipping_deduction_eur"] == "158904.11"
    assert r["hourly_clipping_overstatement_eur"] == "104109.59"
    assert run_workflow(c)["results"]["check"]["report"] == r
    assert c == before
    assert not edi_context()["execution"] and not r["settlement_approved"]
    assert not r["external_action_authorized"] and r["realised_benefit_eur"] is None


@pytest.mark.parametrize("unavailable,expected", [("0", "0.00"), ("5", "0.00"),
                                                     ("6", "60000.00"), ("25", "1200000.00")])
def test_threshold_and_zero_dispatch_not_unavailability(unavailable, expected):
    c = reference_case()
    c["stress_bins"] = [{"id": "all", "hours": 438, "declared_unavailable_mw": unavailable,
                         "dispatched_mw": "0"}]
    r = audit(c)
    assert r["availability_deduction_eur"] == expected
    assert r["incorrect_dispatch_deduction_eur"] == "1200000.00"


def test_average_before_clipping_not_hourly_shortfall():
    c = reference_case()
    c["stress_bins"][0]["hours"] = 400
    c["stress_bins"][1]["hours"] = 38
    r = audit(c)
    assert r["availability_deduction_eur"] == "0.00"
    assert Decimal(r["incorrect_hourly_clipping_deduction_eur"]) > 0


def test_distinct_prices_and_no_implicit_deduction_cap():
    c = reference_case()
    old = audit(c)
    c["own_award_eur_per_firm_mw_year"] = "30000"
    r = audit(c)
    assert r["availability_deduction_eur"] == old["availability_deduction_eur"]
    assert r["annual_gross_eur"] == "600000.00"
    c["stress_bins"] = [{"id": "all", "hours": 438, "declared_unavailable_mw": "25",
                         "dispatched_mw": "0"}]
    assert audit(c)["gross_less_availability_only_eur"] == "-600000.00"
    c["auction_mean_eur_per_firm_mw_year"] = "25000"
    assert audit(c)["availability_deduction_eur"] == "600000.00"


def test_split_bins_equivalent_and_order_independent():
    c = reference_case()
    old = audit(c)
    row = c["stress_bins"][0]
    row["hours"] = 190
    c["stress_bins"].append(dict(row, id="split"))
    c["stress_bins"].reverse()
    r = audit(c)
    assert r["availability_deduction_eur"] == old["availability_deduction_eur"]
    assert r["input_sha256"] != old["input_sha256"]


@pytest.mark.parametrize("bad", ["NaN", "Infinity", "-1", "1.0001", True, 1, None,
                                 "1e3", "9999999999", " 1"])
def test_invalid_quantity_blocks_finance(bad):
    c = reference_case()
    c["stress_bins"][0]["declared_unavailable_mw"] = bad
    with pytest.raises(ValueError):
        audit(c)
    assert run_workflow(c)["states"] == {
        "evidence": "failed", "finance": "blocked", "check": "blocked"
    }


@pytest.mark.parametrize("field,value", [
    ("classification", "observed"), ("asset_type", "hybrid"), ("basis", "energy"),
    ("actual_award_verified", True), ("other_obligations_included", True),
    ("year", True), ("year", 2026), ("year", 2100), ("net_capacity_mw", "19"),
    ("awarded_firm_mw", "0"), ("own_award_eur_per_firm_mw_year", "0"),
    ("auction_mean_eur_per_firm_mw_year", "1000001"), ("assumptions", []),
])
def test_invalid_scope(field, value):
    c = reference_case()
    c[field] = value
    assert not run_workflow(c)["success"]


@pytest.mark.parametrize("kind", ["empty", "duplicate", "fractional", "boolean", "low", "high",
                                  "unavailability", "dispatch", "source", "leap"])
def test_invalid_histogram_or_evidence(kind):
    c = reference_case()
    if kind == "empty":
        c["stress_bins"] = []
    if kind == "duplicate":
        c["stress_bins"].append(deepcopy(c["stress_bins"][0]))
    if kind == "fractional":
        c["stress_bins"][0]["hours"] = 380.0
    if kind == "boolean":
        c["stress_bins"][0]["hours"] = True
    if kind == "low":
        c["stress_bins"][0]["hours"] = 379
    if kind == "high":
        c["stress_bins"][0]["hours"] = 819
    if kind == "unavailability":
        c["stress_bins"][0]["declared_unavailable_mw"] = "26"
    if kind == "dispatch":
        c["stress_bins"][0]["dispatched_mw"] = "23"
    if kind == "source":
        c["evidence"]["procedure"]["effective_date"] = "2026-12-22"
    if kind == "leap":
        c["year"] = 2028  # 438 is below 5% of 8784.
    assert not run_workflow(c)["success"]


def test_leap_year_and_upper_boundary():
    c = reference_case()
    c["year"] = 2028
    c["stress_bins"][0]["hours"] = 382
    assert audit(c)["stress_hours"] == 440
    c["stress_bins"][0]["hours"] = 820
    assert audit(c)["stress_hours"] == 878
    c["stress_bins"][0]["hours"] = 821
    with pytest.raises(ValueError):
        audit(c)


def test_report_and_input_handoff_tampering():
    c = reference_case()
    r = audit(c)
    r["external_action_authorized"] = True
    with pytest.raises(ValueError):
        verify_handoff(c, r)
    r = audit(c)
    c["case_id"] = "changed"
    with pytest.raises(ValueError):
        verify_handoff(c, r)


@pytest.mark.parametrize("tool,task", [("dispatch", "finance"), ("trade", "finance"),
                                       ("delegate", "finance"), ("delegate", "check")])
def test_forbidden_or_unready_planner(tool, task):
    class Planner:
        def next_action(self, _):
            return {"tool": tool, "arguments": {"task_id": task}}
    assert not run_workflow(reference_case(), Planner())["success"]


def test_cli_removes_stale_success_on_bad_json_and_invalid_evidence(tmp_path):
    main(["--output", str(tmp_path)])
    assert json.loads((tmp_path / "report.json").read_text()) == audit(reference_case())
    bad = tmp_path / "bad.json"
    bad.write_text("{")
    with pytest.raises(json.JSONDecodeError):
        main(["--output", str(tmp_path), "--case", str(bad)])
    assert not (tmp_path / "report.json").exists()
    c = reference_case()
    c["actual_award_verified"] = True
    bad.write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(["--output", str(tmp_path), "--case", str(bad)])
    assert not (tmp_path / "report.json").exists()
    assert not json.loads((tmp_path / "workflow.json").read_text())["success"]
