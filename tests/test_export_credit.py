from copy import deepcopy

import pytest

from energy_agents.business.export_credit import (
    edi_context,
    main,
    reference_case,
    run_workflow,
    screen_credit,
    verify_handoff,
)


def test_hand_calculation_and_parity():
    c = reference_case()
    before = deepcopy(c)
    r = screen_credit(c)
    assert r['gross_credit_aud'] == '88.00'
    assert r['naive_all_peak_credit_aud'] == '200.00'
    assert r['overstatement_aud'] == '112.00'
    assert r['conditional_net_increment_aud'] == '28.00'
    assert r['break_even_incremental_cost_aud'] == '88.00'
    assert run_workflow(c)['results']['check']['report'] == r
    assert c == before and not r['export_authorized'] and not r['eligibility_verified']
    assert r['llm_cost'] is None and edi_context()['execution'] is False


def test_zero_exports_cost_and_negative_net():
    c = reference_case()
    for r in c['exports']:
        r['kwh'] = '0'
    assert screen_credit(c)['conditional_net_increment_aud'] == '-60.00'
    c['assumed_incremental_cost_aud'] = '0'
    assert screen_credit(c)['gross_credit_aud'] == '0.00'


def test_break_even_and_reallocation_not_extra_energy():
    c = reference_case()
    c['assumed_incremental_cost_aud'] = '88'
    assert screen_credit(c)['conditional_net_increment_aud'] == '0.00'
    c['exports'][0]['kwh'] = '4000'
    c['exports'][1]['kwh'] = '0'
    assert screen_credit(c)['gross_credit_aud'] == '200.00'
    c['exports'][0]['kwh'] = '0'
    c['exports'][1]['kwh'] = '4000'
    assert screen_credit(c)['gross_credit_aud'] == '60.00'


@pytest.mark.parametrize('bad', ['NaN','Infinity','-1','1.0001',True,1.0,None,'1e10'])
def test_bad_quantities_block_downstream(bad):
    c = reference_case()
    c['exports'][0]['kwh'] = bad
    with pytest.raises(ValueError):
        screen_credit(c)
    assert run_workflow(c)['states'] == {'evidence':'failed','finance':'blocked','check':'blocked'}


@pytest.mark.parametrize('field,value', [('eligibility','approved'),('currency','USD'),
    ('classification','observed'),('period_basis','meter_validated'),('version','2')])
def test_contract_boundaries(field,value):
    c = reference_case()
    c[field] = value
    assert not run_workflow(c)['success']


@pytest.mark.parametrize('change', ['rate','source','date','band','basis','duplicate','empty'])
def test_evidence_and_input_gates(change):
    c = reference_case()
    if change == 'rate':
        c['rates_aud_kwh']['peak'] = '5'
    elif change == 'source':
        c['source']['url'] = 'file:///etc/passwd'
    elif change == 'date':
        c['as_of'] = '2026-11-30'
    elif change in {'band','basis'}:
        c['exports'][0][change] = 'unknown'
    elif change == 'duplicate':
        c['exports'].append(deepcopy(c['exports'][0]))
    else:
        c['exports'] = []
    assert not run_workflow(c)['success']


def test_modified_report_and_stale_handoff():
    c = reference_case()
    r = screen_credit(c)
    r['enrolment_authorized'] = True
    with pytest.raises(ValueError):
        verify_handoff(c,r)
    r = screen_credit(c)
    c['case_id'] = 'different'
    with pytest.raises(ValueError):
        verify_handoff(c,r)


@pytest.mark.parametrize('tool,task', [('dispatch','finance'),('delegate','finance'),
    ('delegate','check'),('enrol_customer','evidence')])
def test_no_forbidden_action_or_early_handoff(tool,task):
    class Planner:
        def next_action(self,context):
            return {'tool':tool,'arguments':{'task_id':task}}
    run = run_workflow(reference_case(),Planner())
    assert not run['success'] and all(t['status']=='rejected' for t in run['trace'])


def test_cli_exports(tmp_path):
    import json
    main(['--output',str(tmp_path)])
    r = json.loads((tmp_path/'workflow.json').read_text())
    assert r['success']
