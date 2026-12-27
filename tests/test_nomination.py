import json
from copy import deepcopy
from datetime import datetime
from decimal import Decimal

import pytest

from energy_agents.business.nomination import (
    audit,
    data_file,
    deadline,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
    vppa_crosscheck,
)


def small():
    c = reference_case()
    c["intervals"] = c["intervals"][:1]
    return c


def test_month_hand_calculation_and_workflow():
    c = reference_case()
    before = deepcopy(c)
    r = audit(c)
    assert r["hours"] == 744
    for k, expected in {
        "load_mwh": 59520,
        "contribution_eur": -920700,
        "fixed_load_baseline_contribution_eur": -409200,
        "baseline_overstatement_eur": 511500,
        "clipped_deviation_error_eur": 725400,
        "all_market_contribution_eur": 0,
        "hindsight_load_only_contribution_eur": -1302000,
        "after_review_contribution_eur": -925700,
    }.items():
        assert Decimal(r[k]) == expected
    assert Decimal(r["conditional_zero_contribution_premium_eur_mwh"]) == Decimal(925700) / 59520
    run = run_workflow(c)
    assert run["success"] and run["results"]["check"]["report"] == r
    assert run["results"]["check"]["crosscheck"]["executed"]
    assert c == before
    assert not r["legal_status_verified"] and not any(r["permissions"].values())
    assert not data_file("edi_capabilities")["execution"]


@pytest.mark.parametrize(
    "load,nominated,market,bill,error",
    [
        ("60", "90", "110", 4350, 3300),
        ("100", "90", "140", 9050, 0),
        ("0", "90", "110", -2250, 9900),
        ("60", "90", "-10", 7950, -300),
        ("90", "90", "110", 7650, 0),
        ("80", "0", "50", 4000, 0),
    ],
)
def test_signed_deviation_and_negative_prices(load, nominated, market, bill, error):
    c = small()
    c["intervals"][0].update(load_mwh=load, nominated_mwh=nominated, market_all_in_eur_mwh=market)
    # A zero-load hour is supported within a window with positive total load.
    if load == "0":
        next_row = deepcopy(c["intervals"][0])
        next_row.update(start_utc="2033-01-01T00:00:00+00:00", load_mwh="1")
        c["intervals"].append(next_row)
    r = audit(c)["rows"][0]
    assert Decimal(r["revenue_eur"]) == bill
    assert Decimal(r["clipped_deviation_error_eur"]) == error
    assert Decimal(r["signed_deviation_mwh"]) == Decimal(load) - Decimal(nominated)
    check = vppa_crosscheck(c)
    assert check["executed"] == (nominated != "0")


def test_realized_prices_cannot_change_nominations():
    c = small()
    c["intervals"][0]["nominated_mwh"] = "70"
    before = deepcopy(c)
    audit(c)
    assert c == before
    for market in ["-100", "500"]:
        c["intervals"][0]["market_all_in_eur_mwh"] = market
        assert audit(c)["rows"][0]["nominated_mwh"] == "70"


@pytest.mark.parametrize("bad", ["NaN", "Infinity", "-1", "101", "0.0001", True, 1, None, "1e100"])
def test_invalid_volume_blocks_finance(bad):
    c = small()
    c["intervals"][0]["nominated_mwh"] = bad
    with pytest.raises(ValueError):
        audit(c)
    assert run_workflow(c)["states"] == {
        "evidence": "failed",
        "finance": "blocked",
        "check": "blocked",
    }


@pytest.mark.parametrize(
    "kind",
    [
        "duplicate",
        "gap",
        "partial",
        "timezone",
        "late",
        "lookahead",
        "out_of_window",
        "source",
        "observed",
        "permission",
        "unknown",
        "empty",
        "capacity",
        "all_zero",
        "cost",
        "missing",
    ],
)
def test_invalid_evidence(kind):
    c = small()
    r = c["intervals"][0]
    if kind == "duplicate":
        c["intervals"].append(deepcopy(r))
    if kind == "gap":
        c["intervals"].append(dict(r, start_utc="2033-01-01T01:00:00+00:00"))
    if kind == "partial":
        r["start_utc"] = "2032-12-31T23:01:00+00:00"
    if kind == "timezone":
        r["start_utc"] = "2033-01-01T00:00:00+01:00"
    if kind == "late":
        r["nominated_at"] = "2032-12-17T00:00:00+00:00"
    if kind == "lookahead":
        r["forecast_at"] = "2032-12-17T00:00:00+00:00"
    if kind == "out_of_window":
        r["start_utc"] = "2038-01-01T00:00:00+00:00"
    if kind == "source":
        c["evidence"]["sha256"] = "unverified"
    if kind == "observed":
        c["classification"] = "observed"
    if kind == "permission":
        c["permissions"]["submit_nomination"] = True
    if kind == "unknown":
        c["external_action"] = "trade"
    if kind == "empty":
        c["intervals"] = []
    if kind == "capacity":
        c["capacity_mw"] = "0"
    if kind == "all_zero":
        r["load_mwh"] = "0"
    if kind == "cost":
        r["other_supply_cost_eur_mwh"] = "-1"
    if kind == "missing":
        del r["nominated_at"]
    assert not run_workflow(c)["success"]


def test_deadline_crosses_spring_dst_in_local_calendar():
    t = datetime.fromisoformat("2033-04-04T11:00:00+00:00")
    assert deadline(t).isoformat() == "2033-03-19T23:00:00+00:00"


@pytest.mark.parametrize("key", ["input_sha256", "contribution_eur", "permissions", "rows"])
def test_changed_handoff_rejected(key):
    c = small()
    r = audit(c)
    r[key] = "altered"
    with pytest.raises(ValueError):
        verify_handoff(c, r)


@pytest.mark.parametrize(
    "tool,task", [("trade", "finance"), ("delegate", "finance"), ("delegate", "check")]
)
def test_planner_cannot_bypass_permissions_or_dependencies(tool, task):
    class Planner:
        def next_action(self, _):
            return {"tool": tool, "arguments": {"task_id": task}}

    assert not run_workflow(small(), Planner())["success"]


def test_cli_and_failed_case(tmp_path):
    main(["--output", str(tmp_path)])
    r = json.loads((tmp_path / "report.json").read_text())
    assert r == audit(reference_case())
    c = small()
    c["permissions"]["trade"] = True
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(["--case", str(path), "--output", str(tmp_path / "failed")])
    assert json.loads((tmp_path / "failed" / "report.json").read_text())["success"] is False
    with pytest.raises(SystemExit):
        main(["--case", str(path), "--output", str(tmp_path)])
    assert json.loads((tmp_path / "report.json").read_text())["success"] is False
