import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.pv_release import (
    edi_context,
    main,
    physical_audit,
    reference_case,
    run_workflow,
    screen_release,
    verify_handoff,
)


def test_hand_calculation_energy_balance_and_workflow():
    c = reference_case()
    before = deepcopy(c)
    r = screen_release(c)
    # Daily excess above 9 kW: 1+5+7+7+7+5+1 = 33 kWh; 62 days earlier.
    assert Decimal(r['incremental_export_kwh']) == 33 * 62
    assert r['gross_increment_eur'] == '143.22'
    assert r['net_increment_eur'] == '43.22'
    assert r['break_even_incremental_cost_eur'] == '143.22'
    for plan in r['plans'].values():
        assert Decimal(plan['available_pv_kwh']) == sum(Decimal(plan[k]) for k in (
            'self_consumed_kwh', 'export_kwh', 'curtailed_kwh'))
    run = run_workflow(c)
    assert run['success'] and run['results']['check']['report'] == r
    assert c == before
    assert r['realised_revenue_eur'] is None
    assert not r['eligibility_verified'] and not r['meter_control_authorized']
    assert not r['llm']['executed'] and r['llm']['tokens'] is None
    assert not edi_context()['execution']


def test_last_prerequisite_boundary():
    c = reference_case()
    c['earlier']['operator_test_passed'] = '2027-07-02T12:00:00+00:00'
    a = physical_audit(c)['plans']['earlier']['hours']
    assert a[35]['cap_kw'] == '9.0'  # 11:00, before test
    assert a[36]['cap_kw'] == '18'   # exactly completion timestamp
    assert Decimal(a[35]['curtailed_kwh']) == 7
    assert Decimal(a[36]['curtailed_kwh']) == 0


@pytest.mark.parametrize('missing', ['meter_installed', 'control_installed', 'operator_test_passed'])
def test_missing_prerequisite_never_releases(missing):
    c = reference_case()
    c['earlier'][missing] = None
    a = physical_audit(c)['plans']['earlier']
    assert a['assumed_completion'] is None
    assert Decimal(a['curtailed_kwh']) == 33 * 92
    assert Decimal(screen_release(c)['incremental_export_kwh']) == -33 * 30


@pytest.mark.parametrize('capacity', ['20', '20.001', '99.999'])
def test_permanent_cap_not_lifted_by_meter_or_test(capacity):
    c = reference_case()
    c['installed_kw'] = capacity
    r = screen_release(c)
    assert r['permanent_cap_scenario']
    assert Decimal(r['incremental_export_kwh']) == 0
    assert r['net_increment_eur'] == '-100.00'


def test_just_below_threshold_and_connection_limit():
    c = reference_case()
    c['installed_kw'] = '19.999'
    assert Decimal(screen_release(c)['incremental_export_kwh']) > 0
    c['connection_limit_kw'] = '8'
    r = screen_release(c)
    assert Decimal(r['incremental_export_kwh']) == 0
    assert Decimal(r['naive_overstatement_vs_earlier_kwh']) > 0


def test_self_consumption_first_not_half_of_generation():
    c = reference_case()
    for row in c['hours']:
        row['load_kw'] = '10'
    r = screen_release(c)
    assert Decimal(r['incremental_export_kwh']) == 0
    assert Decimal(r['plans']['baseline']['curtailed_kwh']) == 0


def test_zero_generation_and_negative_value_and_break_even():
    c = reference_case()
    c['assumed_export_value_eur_kwh'] = '-0.07'
    assert screen_release(c)['net_increment_eur'] == '-243.22'
    c['assumed_export_value_eur_kwh'] = '0.07'
    c['incremental_cost_eur'] = '143.22'
    assert screen_release(c)['net_increment_eur'] == '0.00'
    for row in c['hours']:
        row['pv_kw'] = '0'
    assert screen_release(c)['gross_increment_eur'] == '0.00'


@pytest.mark.parametrize('bad', ['NaN', 'Infinity', '-1', '1.0001', True, 1, None, '1e10'])
def test_bad_power_blocks_downstream(bad):
    c = reference_case()
    c['hours'][0]['pv_kw'] = bad
    with pytest.raises(ValueError):
        screen_release(c)
    assert run_workflow(c)['states'] == {
        'evidence': 'failed', 'finance': 'blocked', 'check': 'blocked'}


@pytest.mark.parametrize('change', ['gap', 'duplicate', 'naive_time', 'half_hour', 'outside',
                                    'capacity', 'overpower', 'direct', 'approval', 'source'])
def test_input_and_evidence_boundaries(change):
    c = reference_case()
    if change == 'gap':
        c['hours'].pop()
    elif change == 'duplicate':
        c['hours'][1] = deepcopy(c['hours'][0])
    elif change == 'naive_time':
        c['earlier']['operator_test_passed'] = '2027-07-01T00:00:00'
    elif change == 'half_hour':
        c['earlier']['operator_test_passed'] = '2027-07-01T00:30:00+00:00'
    elif change == 'outside':
        c['end'] = '2027-07-01T00:00:00+00:00'
    elif change == 'capacity':
        c['installed_kw'] = '100'
    elif change == 'overpower':
        c['hours'][10]['pv_kw'] = '19'
    elif change == 'direct':
        c['scope']['direct_marketing'] = True
    elif change == 'approval':
        c['scope']['legal_effect_verified'] = True
    else:
        c['evidence']['text_sha256'] = 'changed'
    assert not run_workflow(c)['success']


def test_stale_and_forged_handoffs():
    c = reference_case()
    a = physical_audit(c)
    a['plans']['earlier']['hours'][10]['cap_kw'] = '999'
    with pytest.raises(ValueError):
        screen_release(c, a)
    r = screen_release(c)
    r['meter_control_authorized'] = True
    with pytest.raises(ValueError):
        verify_handoff(c, r)
    r = screen_release(c)
    c['case_id'] = 'changed'
    with pytest.raises(ValueError):
        verify_handoff(c, r)


@pytest.mark.parametrize('tool,task', [('dispatch', 'evidence'), ('delegate', 'finance'),
                                     ('delegate', 'check'), ('purchase', 'evidence')])
def test_permissions_and_early_handoffs(tool, task):
    class Planner:
        def next_action(self, context):
            context['tasks'][0]['payload']['case']['installed_kw'] = '999'
            return {'tool': tool, 'arguments': {'task_id': task}}
    c = reference_case()
    r = run_workflow(c, Planner())
    assert not r['success']
    assert all(t['status'] == 'rejected' for t in r['trace'])
    assert c['installed_kw'] == '18'


def test_cli_reproducibility(tmp_path):
    main(['--output', str(tmp_path)])
    report = json.loads((tmp_path/'report.json').read_text())
    main(['--case', str(tmp_path/'inputs.json'), '--output', str(tmp_path/'repeat')])
    assert json.loads((tmp_path/'repeat/report.json').read_text()) == report
    assert (tmp_path/'prompts.json').exists() and (tmp_path/'physical.json').exists()


def test_failed_cli_removes_stale_success_artifacts(tmp_path):
    main(['--output', str(tmp_path)])
    c = reference_case()
    c['scope']['eligibility_verified'] = True
    source = tmp_path/'invalid.json'
    source.write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(['--case', str(source), '--output', str(tmp_path)])
    assert not (tmp_path/'report.json').exists()
    assert not (tmp_path/'physical.json').exists()
    assert not json.loads((tmp_path/'workflow.json').read_text())['success']
