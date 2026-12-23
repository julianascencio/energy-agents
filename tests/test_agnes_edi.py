"""Actual optional EDI execution; required in operations-integration CI."""

from copy import deepcopy

import pytest

from energy_agents.business import agnes

pytest.importorskip("energy_methods.bess_merchant_finance")


def test_real_edi_adapter_reconciles_fee_funding():
    c = agnes.reference_case()
    r = agnes.edi_margin_bridge(c)
    assert r["execution"] is True
    assert r["module_sha256"] == agnes.edi_context()["module_sha256"]
    assert r["annual_discharge_mwh"][0] == pytest.approx(100 * 365 * .9 * .95)
    # Finite geometric series provides a separate check on total degraded output.
    delivered = 31207.5 * (1 - .98**15) / (1 - .98)
    mid = r["scenarios"][1]["extra_captured_margin_eur_mwh"]
    assert mid == pytest.approx(4125000 / delivered)
    assert mid * sum(r["annual_discharge_mwh"]) == pytest.approx(4125000)
    assert r["input_sha256"] == agnes.audit(c)["input_sha256"]


def test_source_mismatch_fails_before_backend_call(monkeypatch):
    meta = deepcopy(agnes.edi_context())
    meta["module_sha256"] = "0" * 64
    monkeypatch.setattr(agnes, "edi_context", lambda: meta)
    with pytest.raises(ValueError, match="differs"):
        agnes.edi_margin_bridge(agnes.reference_case())
