import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.rtp_allocation import (
    audit,
    edi_context,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
)


def test_hand_calculated_totals_and_workflow():
    c = reference_case()
    before = deepcopy(c)
    r = audit(c)
    assert [x["incremental_fuel_credit_usd"] for x in r["months"]] == [
        "690000.00", "800000.00", "1000000.00"
    ]
    assert [x["signed_allocation_difference_usd"] for x in r["months"]] == [
        "400000.00", "200000.00", "-200000.00"
    ]
    assert r["totals"] == {
        "incremental_fuel_credit_usd": "2490000.00",
        "all_actual_comparator_usd": "2090000.00",
        "signed_allocation_difference_usd": "400000.00",
        "previously_booked_incremental_credit_usd": "2400000.00",
        "true_up_usd": "90000.00",
        "base_revenue_change_usd": "-2490000.00",
        "modelled_regulatory_balance_change_usd": "2490000.00",
    }
    assert run_workflow(c)["results"]["check"]["report"] == r
    assert c == before
    assert r["customer_bill_savings_usd"] is None and r["commercial_roi"] is None
    assert not r["llm_executed"] and not r["journal_posting_authorized"]
    assert not edi_context()["execution"]


@pytest.mark.parametrize("rtp,expected", [("0", "90000.00"), ("1000", "2090000.00")])
def test_projected_share_extremes(rtp, expected):
    c = reference_case()
    c["months"] = c["months"][:1]
    c["months"][0]["projected"]["rtp_mwh"] = rtp
    assert audit(c)["totals"]["incremental_fuel_credit_usd"] == expected


def test_matching_allocators_have_zero_difference():
    c = reference_case()
    for row in c["months"]:
        row["projected"] = deepcopy(row["actual"])
    assert audit(c)["totals"]["signed_allocation_difference_usd"] == "0.00"


def test_signed_gains_and_reversal_not_clipped():
    c = reference_case()
    row = c["months"][0]
    c["months"] = [row]
    row["costs"] = [{"category": "gas_resale_gain_loss", "incurred_usd": "-100"}]
    row["previously_booked_incremental_credit_usd"] = "20"
    r = audit(c)["totals"]
    assert r["incremental_fuel_credit_usd"] == "-10.00"
    assert r["true_up_usd"] == "-30.00"
    assert r["base_revenue_change_usd"] == "10.00"


def test_months_not_pooled_and_rounding_reconciles():
    c = reference_case()
    for row in c["months"]:
        row["actual"] = {"rtp_mwh": "1", "total_eligible_mwh": "3"}
        row["costs"] = [{"category": "existing_storage", "incurred_usd": "1"}]
        row["previously_booked_incremental_credit_usd"] = "0.30"
    r = audit(c)["totals"]
    assert r["incremental_fuel_credit_usd"] == "0.99"  # Three rounded monthly rows.
    assert r["true_up_usd"] == "0.09"
    assert Decimal(r["base_revenue_change_usd"]) + Decimal(r["incremental_fuel_credit_usd"]) == 0


@pytest.mark.parametrize("bad", ["NaN", "Infinity", "-1", True, 1, None, "1e3", "1.0001", "1000000001"])
def test_invalid_loads_block_dependents(bad):
    c = reference_case()
    c["months"][0]["actual"]["rtp_mwh"] = bad
    assert run_workflow(c)["states"] == {
        "evidence": "failed", "finance": "blocked", "check": "blocked"
    }


@pytest.mark.parametrize("mutation", [
    "zero_total", "rtp_above_total", "duplicate_month", "duplicate_category", "unknown",
    "bad_month", "old_month", "empty", "negative_cost", "wrong_currency", "observed",
    "post_journal", "denominator", "evidence", "verified", "full_scope",
])
def test_contract_rejections(mutation):
    c = reference_case()
    row = c["months"][0]
    if mutation == "zero_total":
        row["projected"]["total_eligible_mwh"] = "0"
    elif mutation == "rtp_above_total":
        row["actual"]["rtp_mwh"] = "1001"
    elif mutation == "duplicate_month":
        c["months"].append(deepcopy(row))
    elif mutation == "duplicate_category":
        row["costs"].append(deepcopy(row["costs"][0]))
    elif mutation == "unknown":
        row["costs"][0]["category"] = "hourly_ppa"
    elif mutation == "bad_month":
        row["month"] = "2027-13"
    elif mutation == "old_month":
        row["month"] = "2026-12"
    elif mutation == "empty":
        c["months"] = []
    elif mutation == "negative_cost":
        row["costs"][0]["incurred_usd"] = "-1"
    elif mutation == "wrong_currency":
        c["currency"] = "EUR"
    elif mutation == "observed":
        c["classification"] = "observed"
    elif mutation == "post_journal":
        c["action"] = "post_journal"
    elif mutation == "denominator":
        c["denominator_basis"] = "non_rtp_only"
    elif mutation == "evidence":
        c["evidence"]["source_status"] = "Final order"
    elif mutation == "verified":
        c["final_order_verified"] = True
    else:
        c["scope"] = "full_tariff"
    with pytest.raises(ValueError):
        audit(c)


@pytest.mark.parametrize("field", ["input_sha256", "totals", "journal_posting_authorized", "limitations"])
def test_tampered_handoff(field):
    c = reference_case()
    r = audit(c)
    r[field] = "changed"
    with pytest.raises(ValueError):
        verify_handoff(c, r)


def test_stale_input_handoff():
    c = reference_case()
    r = audit(c)
    c["months"][0]["actual"]["rtp_mwh"] = "101"
    with pytest.raises(ValueError):
        verify_handoff(c, r)


@pytest.mark.parametrize("tool,task", [("post_journal", "evidence"), ("delegate", "finance"), ("delegate", "check")])
def test_forbidden_actions_and_skipped_handoffs(tool, task):
    class Planner:
        def next_action(self, _):
            return {"tool": tool, "arguments": {"task_id": task}}
    r = run_workflow(reference_case(), Planner())
    assert not r["success"] and not r["results"]


def test_cli_invalid_rerun_removes_stale_report(tmp_path):
    main(["--output", str(tmp_path)])
    assert json.loads((tmp_path / "report.json").read_text())["totals"]["true_up_usd"] == "90000.00"
    c = reference_case()
    c["classification"] = "observed"
    (tmp_path / "bad.json").write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(["--case", str(tmp_path / "bad.json"), "--output", str(tmp_path)])
    assert not (tmp_path / "report.json").exists()


@pytest.mark.parametrize("field", ["fee", "booked"])
def test_fractional_cent_bookings_rejected(field):
    c = reference_case()
    if field == "fee":
        c["assumed_review_fee_usd"] = "0.001"
    else:
        c["months"][0]["previously_booked_incremental_credit_usd"] = "0.005"
    with pytest.raises(ValueError):
        audit(c)
