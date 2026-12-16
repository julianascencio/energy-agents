import pytest

from energy_agents.business import cserc_sizing


def test_pinned_edi_physical_diagnostic():
    pytest.importorskip('energy_methods.bess_service_envelope')
    r = cserc_sizing.edi_crosscheck(cserc_sizing.reference_case())
    assert r['executed'] is True and r['compliance_verified'] is False
    assert r['result']['sustainable_power_mw'] == pytest.approx(8.1225)
    assert r['result']['available_ac_energy_mwh'] == pytest.approx(16.245)
    assert r['result']['meets_target'] is False


def test_edi_changed_source_rejected(monkeypatch):
    pytest.importorskip('energy_methods.bess_service_envelope')
    original = cserc_sizing.data_file
    def changed(name):
        data = original(name)
        if name == 'edi_capabilities':
            data['source_sha256'] = 'fake'
        return data
    monkeypatch.setattr(cserc_sizing, 'data_file', changed)
    with pytest.raises(ValueError, match='Installed EDI source'):
        cserc_sizing.edi_crosscheck(cserc_sizing.reference_case())
