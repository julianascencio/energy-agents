"""Optional backend must execute in operations-integration CI."""

import pytest

from energy_agents.business import italy_capacity as it

pytest.importorskip("energy_methods.bess_service_envelope")


def test_physical_screen_is_separate_from_cdp():
    c = it.reference_case()
    r = it.edi_service_screen(c)
    assert r["execution"]
    assert r["physical_screen"]["available_ac_energy_mwh"] == pytest.approx(480 * 0.9 * 0.95)
    assert r["physical_screen"]["sustainable_power_mw"] == 100
    assert r["physical_screen"]["meets_target"]
    c["service"]["usable_capacity_fraction"] = "0.8"
    r = it.edi_service_screen(c)
    assert r["physical_screen"]["sustainable_power_mw"] == pytest.approx(82.08)
    assert not r["physical_screen"]["meets_target"]
    assert it.audit(c)["screening_cdp_mw"] == "40.0"
    assert not r["cdp_certified"]


def test_source_mismatch_fails(monkeypatch):
    m = it.edi_context()
    m["module_sha256"] = "0" * 64
    monkeypatch.setattr(it, "edi_context", lambda: m)
    with pytest.raises(ValueError, match="source differs"):
        it.edi_service_screen(it.reference_case())
