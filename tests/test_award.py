from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.award import (
    audit_awards,
    edi_context,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
)


def test_observed_rows_and_independent_hand_calculation():
    report = audit_awards(reference_case())
    assert report['all_reconciled']
    assert report['reported_total_brl_year'] == '118403000.00'
    assert report['interpretation_gap_brl_year'] == '11840300.00'
    a, b = report['rows']
    assert a['naive_brl_year'] == '37955700.00'
    assert a['reconstructed_brl_year'] == '42173000.00'
    assert b['reconstructed_brl_year'] == '76230000.00'
    assert sum(Decimal(r['unindexed_term_total_brl']) for r in report['rows']) == 1776045000
    assert report['realised_customer_benefit_brl'] is None
    assert report['llm_cost'] is None and not report['live_llm_executed']


def test_no_bonus_and_zero_price():
    c = reference_case()
    r = c['rows'][0]
    r.update(beta='1', reported_fixed_brl_year='37955700.00',
             reported_total_brl='569335500.00')
    assert audit_awards(c)['rows'][0]['interpretation_gap_brl_year'] == '0.00'
    r.update(price_brl_per_mw_year='0', reported_fixed_brl_year='0', reported_total_brl='0')
    assert audit_awards(c)['all_reconciled']


def test_rounding_interval_not_false_precision():
    c = reference_case()
    c['rows'] = [c['rows'][0]]
    c['rows'][0].update(offered_mw='40.000', price_brl_per_mw_year='773947.75',
                         reported_fixed_brl_year='34397677.99',
                         reported_total_brl='515965169.85')
    # Synthetic test values reproduce a non-exact displayed-price reconstruction.
    assert audit_awards(c)['all_reconciled']
    c['rows'][0]['reported_fixed_brl_year'] = '34397678.01'
    assert not audit_awards(c)['rows'][0]['annual_reconciled']


def test_near_zero_rounding_is_not_automatically_an_error():
    c = reference_case()
    c['rows'] = [c['rows'][0]]
    c['rows'][0].update(offered_mw='30.001', price_brl_per_mw_year='0.03',
                         reported_fixed_brl_year='1.00', reported_total_brl='15.00')
    assert audit_awards(c)['all_reconciled']


@pytest.mark.parametrize('field,value', [
    ('offered_mw','0'), ('offered_mw','62.151'), ('injected_mw','65'),
    ('installed_mw','NaN'), ('price_brl_per_mw_year','Infinity'),
    ('price_brl_per_mw_year',True), ('price_brl_per_mw_year',759114.0),
    ('price_brl_per_mw_year','-1'), ('price_brl_per_mw_year','1.001'),
    ('offered_mw','1.0001'), ('beta','0'), ('beta','.95'), ('beta',None),
    ('years',True), ('years',14), ('source','unknown'), ('project_id',''),
    ('reported_fixed_brl_year','1e16'), ('name',' '),
])
def test_invalid_row_blocks_finance(field,value):
    c = reference_case()
    c['rows'][0][field] = value
    with pytest.raises(ValueError):
        audit_awards(c)
    r = run_workflow(c)
    assert r['states'] == {'evidence':'failed','finance':'blocked','check':'blocked'}


@pytest.mark.parametrize('field,value', [('status','final'),('currency','USD'),
    ('schema_version','2'),('classification','synthetic'),('case_id','')])
def test_unsupported_contract(field,value):
    c = reference_case()
    c[field] = value
    with pytest.raises(ValueError):
        audit_awards(c)


@pytest.mark.parametrize('field,value', [('url','file:///etc/passwd'),
    ('url','https://user:password@example.com'),('publisher',''),
    ('publication_date','2026-12-06'),('verified_on','2026-12-03')])
def test_evidence_chronology_and_url(field,value):
    c = reference_case()
    c['sources']['auction'][field] = value
    assert not run_workflow(c)['success']


def test_duplicate_empty_rows_and_missing_beta():
    c = reference_case()
    c['rows'].append(deepcopy(c['rows'][0]))
    with pytest.raises(ValueError):
        audit_awards(c)
    c['rows'] = []
    with pytest.raises(ValueError):
        audit_awards(c)
    c = reference_case()
    del c['rows'][0]['beta']
    assert not run_workflow(c)['success']


def test_inconsistent_revenue_is_visible_and_fails_workflow():
    c = reference_case()
    c['rows'][0]['reported_total_brl'] = '1.00'
    assert not audit_awards(c)['rows'][0]['term_reconciled']
    run = run_workflow(c)
    assert not run['success'] and run['states']['check'] == 'failed'


def test_parity_isolation_and_bound_handoff():
    c = reference_case()
    before = deepcopy(c)
    r = run_workflow(c)
    assert r['success'] and r['results']['check']['report'] == audit_awards(c)
    assert c == before
    report = audit_awards(c)
    report['spending_authorized'] = True
    with pytest.raises(ValueError,match='handoff'):
        verify_handoff(c,report)
    report = audit_awards(c)
    c['case_id'] = 'another-case'
    with pytest.raises(ValueError,match='handoff'):
        verify_handoff(c,report)
    assert edi_context()['execution'] is False


@pytest.mark.parametrize('action', [
    {'tool':'submit_bid','arguments':{}}, {'tool':'trade','arguments':{}},
    {'tool':'delegate','arguments':{'task_id':'check'}},
    {'tool':'delegate','arguments':{'task_id':'finance'}},
    {'tool':'delegate','arguments':{'task_id':'evidence','shell':'anything'}},
])
def test_no_external_action_or_premature_handoff(action):
    class Planner:
        def next_action(self, context):
            context['tasks'][0]['payload']['case']['currency'] = 'USD'
            return action
    r = run_workflow(reference_case(),Planner())
    assert not r['success'] and len(r['trace']) == 5
    assert all(t['status'] == 'rejected' for t in r['trace'])


def test_export_success_then_failure_does_not_leave_stale_report(tmp_path):
    import json
    main(['--output', str(tmp_path)])
    assert json.loads((tmp_path/'report.json').read_text())['all_reconciled']
    c = reference_case()
    c['rows'][0]['reported_total_brl'] = '1'
    source = tmp_path/'bad.json'
    source.write_text(json.dumps(c))
    with pytest.raises(SystemExit):
        main(['--case',str(source),'--output',str(tmp_path)])
    assert not (tmp_path/'report.json').exists()
    assert not json.loads((tmp_path/'workflow.json').read_text())['success']
