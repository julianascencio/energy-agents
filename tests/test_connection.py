from copy import deepcopy
from importlib.util import find_spec

import pytest

from energy_agents.business.connection import (
    connection_audit,
    data_file,
    edi_crosscheck,
    reference_case,
    run_workflow,
    screen_connection,
)


def test_reference_cash_calculated_without_the_implementation():
    r = screen_connection(reference_case())
    base, shifted = r['plans']
    # Baseline exports 2,4,4,4,4,4,2 MWh at hours 2..8.
    expected_base = 2*30+4*20-4*10-4*20+4*20+4*80+2*150
    assert base['meter_cash_aud'] == expected_base == 720
    assert base['unconstrained_minus_meter_cash_aud'] == pytest.approx(220.5)
    assert base['curtailed_solar_mwh'] == pytest.approx(5.61)
    assert shifted['meter_cash_aud'] == pytest.approx(720+1.805*(200+120))
    assert shifted['curtailed_solar_mwh'] == 2
    assert shifted['net_margin_aud'] == pytest.approx(1211.5)
    assert shifted['net_margin_change_vs_baseline_aud'] == pytest.approx(527.6)
    assert shifted['fee_headroom_vs_baseline_aud'] == pytest.approx(577.6)
    assert not r['dispatch_authorized'] and r['human_review_required']
    assert r['llm'] == dict(executed=False, tokens=None, cost=None, latency=None)


def test_balance_efficiency_and_terminal_inventory():
    c = reference_case()
    a = connection_audit(c)
    for p in a['plans']:
        for r in p['hours']:
            assert r['solar_available_mwh']+r['discharge_mwh'] == pytest.approx(
                r['charge_mwh']+r['curtailed_solar_mwh']+r['net_export_mwh'])
            assert r['energy_after_mwh']-r['energy_before_mwh'] == pytest.approx(
                r['charge_mwh']*.95-r['discharge_mwh']/.95)
            assert -c['import_limit_mw'] <= r['net_export_mwh'] <= c['export_limit_mw']
        assert p['hours'][-1]['energy_after_mwh'] == pytest.approx(0, abs=1e-8)


def test_grid_import_settlement_not_double_counted():
    c = reference_case()
    for row in c['hours']:
        row['solar_mw'] = 0
        row['price_aud_mwh'] = 100
    result = screen_connection(c)
    for plan in result['plans']:
        assert plan['imported_mwh'] == 4
        assert plan['exported_mwh'] == pytest.approx(3.61)
        assert plan['meter_cash_aud'] == pytest.approx(-39)


def test_negative_prices_can_reverse_valuation_error():
    c = reference_case()
    for row in c['hours']:
        row['price_aud_mwh'] = -10
    p = screen_connection(c)['plans'][0]
    assert p['unconstrained_minus_meter_cash_aud'] == pytest.approx(-56.1)


def test_no_connection_collision_has_zero_error():
    c = reference_case()
    c['export_limit_mw'] = 10
    for plan in screen_connection(c)['plans']:
        assert plan['curtailed_solar_mwh'] == 0
        assert plan['unconstrained_minus_meter_cash_aud'] == 0


def test_break_even_fee_and_peak_price_sensitivity():
    c = reference_case()
    margin = screen_connection(c)['plans'][1]['fee_headroom_vs_baseline_aud']
    c['plans'][1]['window_fee_aud'] = margin
    assert screen_connection(c)['plans'][1]['net_margin_change_vs_baseline_aud'] == pytest.approx(0)
    for i in (9,10):
        c['hours'][i]['price_aud_mwh'] = 0
    assert screen_connection(c)['plans'][1]['net_margin_change_vs_baseline_aud'] < 0


@pytest.mark.parametrize('bad',[True, float('nan'), float('inf'), -1, '4'])
def test_invalid_connection_limit(bad):
    c = reference_case()
    c['export_limit_mw'] = bad
    with pytest.raises(ValueError):
        connection_audit(c)


@pytest.mark.parametrize('mutate',[
    lambda c: c.update(classification='observed'),
    lambda c: c.update(currency='USD'),
    lambda c: c.update(evidence_gaps=[]),
    lambda c: c.update(hours=[]),
    lambda c: c.update(charge_efficiency=0),
    lambda c: c.update(discharge_efficiency=1.01),
    lambda c: c.update(battery_mwh=0),
    lambda c: c.update(battery_mwh=3),
    lambda c: c.update(battery_mw=1),
    lambda c: c.update(initial_energy_mwh=9),
    lambda c: c.update(baseline_plan='unknown'),
    lambda c: c['source']['facts'].update(planned_bess_mwh=999),
    lambda c: c['hours'][1].update(timestamp=c['hours'][0]['timestamp']),
    lambda c: c['hours'][1].update(timestamp='2026-12-01T01:00:00'),
    lambda c: c['hours'][1].update(timestamp='2026-12-01T02:00:00+00:00'),
    lambda c: c['hours'][1].update(solar_mw=-1),
    lambda c: c['hours'][1].update(price_aud_mwh=float('nan')),
    lambda c: c['plans'][0].update(id=c['plans'][1]['id']),
    lambda c: c['plans'][0].update(charge_mw=[0]),
    lambda c: c['plans'][0]['discharge_mw'].__setitem__(4, 1),
    lambda c: c['plans'][0]['discharge_mw'].__setitem__(0, 1),
    lambda c: c['plans'][0]['discharge_mw'].__setitem__(7, 0),
    lambda c: c['plans'][0].update(window_fee_aud=-1),
    lambda c: c.update(export_limit_mw=1),
])
def test_bad_input_and_physics_block_finance(mutate):
    c = reference_case()
    mutate(c)
    with pytest.raises(ValueError):
        connection_audit(c)
    result = run_workflow(c)
    assert result['states'] == {'evidence':'failed', 'finance':'blocked'}


def test_import_excess_rejected_even_when_battery_valid():
    c = reference_case()
    c['hours'][4]['solar_mw'] = 0
    c['import_limit_mw'] = 1
    with pytest.raises(ValueError, match='Import limit'):
        connection_audit(c)


def test_handoff_tamper_and_input_change():
    c = reference_case()
    audit = connection_audit(c)
    changed = deepcopy(audit)
    changed['plans'][0]['hours'][0]['meter_cash_aud'] = 100
    with pytest.raises(ValueError, match='handoff'):
        screen_connection(c, changed)
    c['plans'][0]['window_fee_aud'] = 1
    with pytest.raises(ValueError, match='handoff'):
        screen_connection(c, audit)


def test_scripted_workflow_parity_and_input_immutability():
    c = reference_case()
    before = deepcopy(c)
    result = run_workflow(c)
    assert result['success']
    assert result['results']['finance']['report'] == screen_connection(c)
    assert c == before
    assert data_file('skill')['authority'] == 'advisory_only'


def test_scheduler_cannot_control_or_skip_evidence():
    class Planner:
        def next_action(self, context):
            return {'tool':'dispatch_battery', 'arguments':{'mw':2}}
    result = run_workflow(reference_case(), Planner())
    assert not result['success'] and result['budget_exhausted']
    assert result['results'] == {}


@pytest.mark.skipif(find_spec('energy_methods') is None, reason='Optional pinned EDI wheel absent')
def test_real_edi_envelope_execution_and_hash_gate(monkeypatch):
    import energy_agents.business.connection as module
    result = edi_crosscheck(reference_case())
    assert result['executed'] and result['parity'] and result['checked_discharge_steps'] == 4
    original = module.data_file

    def altered(name):
        data = original(name)
        if name == 'edi_capabilities':
            data['source_sha256'] = '0'*64
        return data

    monkeypatch.setattr(module, 'data_file', altered)
    with pytest.raises(ValueError, match='source differs'):
        edi_crosscheck(reference_case())
