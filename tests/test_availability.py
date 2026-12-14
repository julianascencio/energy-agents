from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.availability import (
    audit,
    edi_compatibility,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
)


def test_independent_arithmetic_and_workflow():
    c = reference_case()
    r = audit(c)
    assert Decimal(r["equivalent_exposure_mwh"]) == Decimal("141386.4")
    assert Decimal(r["equivalent_allowance_eur"]) == Decimal("4241592")
    assert Decimal(r["full_only_allowance_eur"]) == Decimal("3931488")
    assert Decimal(r["incremental_budget_exposure_eur"]) == Decimal("310104")
    assert Decimal(r["mean_full_forced_event_hours"]) == Decimal(414414) / 4523
    assert run_workflow(c)["results"]["check"]["report"] == r
    assert not r["llm_executed"] and r["llm_tokens"] is None
    assert not edi_compatibility()["compatible"]


@pytest.mark.parametrize(
    "key,value",
    [
        ("capacity_mw", "5"),
        ("capacity_mw", True),
        ("capacity_mw", "NaN"),
        ("capacity_mw", "Infinity"),
        ("margin_eur_mwh", "-1"),
        ("horizon_hours", "8784"),
        ("dispatch_fraction", "1.1"),
        ("factor_multiplier", "3"),
        ("country", "US"),
        ("technology", "OCGT"),
        ("field_validated", True),
        ("independent_exposure_assumption", False),
        ("margin_eur_mwh", "0.00001"),
    ],
)
def test_invalid_inputs(key, value):
    c = reference_case()
    c[key] = value
    with pytest.raises(ValueError):
        audit(c)


def test_permissions_evidence_and_schema():
    for key in ["trade", "dispatch", "contact"]:
        c = reference_case()
        c["permissions"][key] = True
        with pytest.raises(ValueError):
            audit(c)
    c = reference_case()
    c["evidence"]["dataset"] = "invented"
    with pytest.raises(ValueError):
        audit(c)
    c = reference_case()
    c["extra"] = 1
    with pytest.raises(ValueError):
        audit(c)


def test_handoff_tampering():
    c = reference_case()
    r = audit(c)
    for key in r:
        bad = deepcopy(r)
        bad[key] = "tampered"
        with pytest.raises(ValueError):
            verify_handoff(c, bad)
    c["margin_eur_mwh"] = "20"
    with pytest.raises(ValueError):
        verify_handoff(c, r)


def test_zero_and_linear_sensitivities():
    c = reference_case()
    c["dispatch_fraction"] = "0"
    assert Decimal(audit(c)["equivalent_allowance_eur"]) == 0
    c = reference_case()
    c["factor_multiplier"] = "0.5"
    assert Decimal(audit(c)["incremental_budget_exposure_eur"]) == Decimal("155052")
    c = reference_case()
    c["review_cost_eur"] = "100000"
    assert Decimal(audit(c)["equivalent_allowance_eur"]) == Decimal("4241592")


def test_cli_removes_stale_report(tmp_path):
    import json

    main(["--output", str(tmp_path)])
    assert (tmp_path / "report.json").exists()
    c = reference_case()
    c["country"] = "US"
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(["--case", str(path), "--output", str(tmp_path)])
    assert not (tmp_path / "report.json").exists()
