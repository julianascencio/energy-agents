from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.peak_shortfall import (
    audit,
    edi_context,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
)


def synthetic():
    c = reference_case()
    c["classification"] = "synthetic"
    return c


def test_official_illustration_and_parity():
    c = reference_case()
    before = deepcopy(c)
    r = audit(c)
    assert Decimal(r["penalty_inr"]) == 4207500
    assert [Decimal(x["penalty_inr"]) for x in r["rows"]] == [
        1402500,
        0,
        577500,
        0,
        0,
        825000,
        0,
        0,
        0,
        1402500,
        0,
        0,
    ]
    assert Decimal(r["incorrect_period_pooling_inr"]) == 0
    assert run_workflow(c)["results"]["check"]["report"] == r
    assert c == before and not r["dispatch_authorized"] and not edi_context()["execution"]


@pytest.mark.parametrize(
    "supply,expected", [("900", "0"), ("899", "4125"), ("1001", "0"), ("0", "3712500")]
)
def test_threshold_units(supply, expected):
    c = synthetic()
    c["months"] = c["months"][:1]
    c["months"][0].update(required_mwh="1000", supplied_mwh=supply)
    assert Decimal(audit(c)["penalty_inr"]) == Decimal(expected)


def test_buyers_not_netted():
    c = synthetic()
    r = c["months"][0]
    r.update(required_mwh="1000", supplied_mwh="800")
    other = dict(r, buyer="second", supplied_mwh="1000")
    c["months"] = [r, other]
    assert Decimal(audit(c)["penalty_inr"]) == 412500
    assert Decimal(audit(c)["incorrect_period_pooling_inr"]) == 412500


@pytest.mark.parametrize("bad", ["NaN", "Infinity", "-1", "1.0001", True, 1, None, "1e10"])
def test_invalid_energy_blocks_finance(bad):
    c = synthetic()
    c["months"][0]["supplied_mwh"] = bad
    with pytest.raises(ValueError):
        audit(c)
    assert run_workflow(c)["states"] == {
        "evidence": "failed",
        "finance": "blocked",
        "check": "blocked",
    }


@pytest.mark.parametrize(
    "kind",
    ["source", "duplicate", "empty", "basis", "tariff", "observed", "verified", "illustration"],
)
def test_evidence_contract(kind):
    c = synthetic()
    if kind == "source":
        c["evidence"]["rfs_sha256"] = "fake"
    if kind == "duplicate":
        c["months"].append(deepcopy(c["months"][0]))
    if kind == "empty":
        c["months"] = []
    if kind == "basis":
        c["months"][0]["basis"] = "gross_generation"
    if kind == "tariff":
        c["tariff_inr_kwh"] = "0"
    if kind == "observed":
        c["classification"] = "observed"
    if kind == "verified":
        c["settlement_verified"] = True
    if kind == "illustration":
        c["classification"] = "published_illustration"
        c["tariff_inr_kwh"] = "9"
    assert not run_workflow(c)["success"]


def test_modified_handoff():
    c = reference_case()
    r = audit(c)
    r["dispatch_authorized"] = True
    with pytest.raises(ValueError):
        verify_handoff(c, r)


@pytest.mark.parametrize("tool,task", [("dispatch", "finance"), ("delegate", "finance"), ("delegate", "check")])
def test_forbidden_planner(tool, task):
    class Planner:
        def next_action(self, _):
            return {"tool": tool, "arguments": {"task_id": task}}

    assert not run_workflow(reference_case(), Planner())["success"]


def test_cli(tmp_path):
    main(["--output", str(tmp_path)])
    assert (tmp_path / "workflow.json").exists()


@pytest.mark.parametrize('basis', [None, 'pending', 'claimed', 'approved', True, ''])
def test_relief_cannot_be_adjudicated(basis):
    c = synthetic()
    if basis is None:
        del c['relief_basis']
    else:
        c['relief_basis'] = basis
    with pytest.raises(ValueError, match='Relief'):
        audit(c)
    assert run_workflow(c)['states'] == {
        'evidence': 'failed', 'finance': 'blocked', 'check': 'blocked'}


def test_no_relief_assumption_is_bound_to_report():
    c = reference_case()
    report = audit(c)
    assert not report['liability_determined']
    assert report['relief_basis'] == 'assume_no_relief_for_illustration'
    report['liability_determined'] = True
    with pytest.raises(ValueError):
        verify_handoff(c, report)


def test_old_input_version_rejected():
    c = synthetic()
    c['version'] = '1.0'
    assert not run_workflow(c)['success']
