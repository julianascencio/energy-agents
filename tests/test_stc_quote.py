import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.stc_quote import (
    BASE_FACTORS,
    PROPOSED_FACTORS,
    certificate_count,
    data_file,
    edi_context,
    main,
    reference_case,
    run_workflow,
    screen_quotes,
    verify_handoff,
)


def count(capacity, day, policy='proposal_if_made'):
    return certificate_count(capacity, day, policy)['stcs']


def test_reference_hand_calculation_and_workflow_parity():
    c = reference_case()
    original = deepcopy(c)
    r = screen_quotes(c)
    assert [q['baseline_stcs_per_installation'] for q in r['rows']] == [100, 127, 146]
    assert [q['proposed_stcs_per_installation'] for q in r['rows']] == [90, 86, 86]
    assert r['stc_reduction'] == 10*10 + 41*5 + 60*2 == 425
    assert r['conditional_margin_exposure_aud'] == '16150.00'
    assert r['assumed_review_cost_aud'] == '850.00'
    assert r['conditional_net_recovery_aud'] == '7225.00'
    assert Decimal(r['break_even_recovery_fraction']) == Decimal(850)/16150
    assert run_workflow(c)['results']['check']['report'] == r and c == original
    assert not r['eligibility_verified'] and not r['proposal_enacted_verified']
    assert not r['quote_change_authorized'] and not r['certificate_creation_authorized']
    assert r['llm_cost'] is None and edi_context()['execution'] is False


@pytest.mark.parametrize('day,expected', [
    ('2027-02-28',146), ('2027-03-01',122), ('2027-03-31',122),
    ('2027-04-01',86), ('2027-06-30',86), ('2027-07-01',76),
    ('2027-09-30',76), ('2027-10-01',67), ('2027-12-31',67),
    ('2028-01-01',58), ('2028-04-01',50), ('2028-07-01',41),
    ('2028-10-01',34), ('2029-01-01',29), ('2029-04-01',25),
    ('2029-07-01',22), ('2029-12-31',17), ('2030-01-01',0), ('2030-12-31',0),
])
def test_proposed_transition_dates(day, expected):
    assert count('50', day) == expected


@pytest.mark.parametrize('capacity,march,april', [
    ('5',28,25), ('14',79,70), ('14.001',79,70), ('20',90,79),
    ('25',98,86), ('25.001',98,86), ('28',103,86), ('28.001',103,86),
    ('50',122,86), ('100',122,86),
])
def test_usable_capacity_tiers(capacity,march,april):
    assert count(capacity,'2027-03-01') == march
    assert count(capacity,'2027-04-01') == april


def test_floor_sum_per_installation_not_per_tier_or_portfolio():
    # 14.3 weighted kWh * 5.7 = 81.51 -> 81, not 79 + 1 = 80.
    assert count('14.5','2027-02-01','baseline_snapshot') == 81
    c = reference_case()
    c['quotes'] = [{'id':'two','usable_kwh':'14.5','certified_on':'2027-04-01',
                    'installations':2}]
    r = screen_quotes(c)
    # baseline 2*81, proposal 2*70 -> 22 (not floor(163.02)-floor(141.5)).
    assert r['stc_reduction'] == 22


def test_baseline_changes_and_2030_counterfactual():
    assert count('50','2027-07-01','baseline_snapshot') == 133
    assert count('50','2030-12-31','baseline_snapshot') == 53
    assert count('100','2027-01-01','baseline_snapshot') == 146
    for cap in ('5','14','28','50','100'):
        assert count(cap,'2027-02-28') == count(cap,'2027-02-28','baseline_snapshot')


def test_zero_exposure_and_recovery_downside():
    c = reference_case()
    c['assumed_net_aud_per_stc'] = '0'
    r = screen_quotes(c)
    assert r['conditional_margin_exposure_aud'] == '0.00'
    assert r['break_even_recovery_fraction'] is None
    assert r['conditional_net_recovery_aud'] == '-850.00'
    c = reference_case()
    c['assumed_recovery_fraction'] = '0'
    assert screen_quotes(c)['conditional_net_recovery_aud'] == '-850.00'
    c['assumed_recovery_fraction'] = '1'
    assert screen_quotes(c)['conditional_net_recovery_aud'] == '15300.00'
    c['assumed_net_aud_per_stc'] = '30'
    assert screen_quotes(c)['conditional_margin_exposure_aud'] == '12750.00'


@pytest.mark.parametrize('bad', ['NaN','Infinity','-1','1.0001',True,1.0,None,'1e10',''])
def test_invalid_quantities_fail_closed(bad):
    c = reference_case()
    c['assumed_net_aud_per_stc'] = bad
    with pytest.raises(ValueError):
        screen_quotes(c)
    assert run_workflow(c)['states'] == {'evidence':'failed','finance':'blocked','check':'blocked'}


@pytest.mark.parametrize('capacity', ['0','4.999','100.001','1000','NaN'])
def test_capacity_bounds(capacity):
    with pytest.raises(ValueError):
        count(capacity,'2027-04-01')


@pytest.mark.parametrize('day', ['2026-12-31','2031-01-01','2027-02-29','20270401',
                                  '2027-04-01T00:00:00',None])
def test_unsupported_dates(day):
    with pytest.raises(ValueError):
        count('20', day)


@pytest.mark.parametrize('field,value', [
    ('proposal_acknowledged',False), ('proposal_acknowledged',1),
    ('eligibility','approved'), ('classification','observed'), ('currency','USD'),
    ('as_of','2027-04-01'), ('evidence_id','unverified-news'), ('version','2'),
    ('date_basis','order_date'), ('quote_basis','customer_bears_risk'),
    ('assumed_recovery_fraction','1.001'), ('case_id',''),
])
def test_evidence_and_contract_gates(field,value):
    c = reference_case()
    c[field] = value
    assert not run_workflow(c)['success']


@pytest.mark.parametrize('change', ['duplicate','empty','nominal','extra','count','boolean'])
def test_group_input_gates(change):
    c = reference_case()
    if change == 'duplicate':
        c['quotes'].append(deepcopy(c['quotes'][0]))
    elif change == 'empty':
        c['quotes'] = []
    elif change == 'nominal':
        c['quotes'][0]['nominal_kwh'] = c['quotes'][0].pop('usable_kwh')
    elif change == 'extra':
        c['url'] = 'file:///etc/passwd'
    else:
        c['quotes'][0]['installations'] = True if change == 'boolean' else 0
    assert not run_workflow(c)['success']


def test_source_snapshot_matches_numeric_schedule():
    e = data_file('evidence')
    assert e['proposal_status'] == 'subject_to_regulations_being_made'
    assert {str(k):list(v) for k,v in BASE_FACTORS.items()} == e['baseline_half_year_factors']
    assert {str(k):list(v) for k,v in PROPOSED_FACTORS.items()} == e['proposal_quarter_factors']


@pytest.mark.parametrize('change', ['amount','authority','enactment','date','source'])
def test_entire_handoff_bound_to_original(change):
    c = reference_case()
    r = screen_quotes(c)
    if change == 'amount':
        r['rows'][0]['stc_reduction'] = 9999
    elif change == 'authority':
        r['certificate_creation_authorized'] = True
    elif change == 'enactment':
        r['proposal_enacted_verified'] = True
    elif change == 'date':
        c['quotes'][0]['certified_on'] = '2027-02-01'
    else:
        r['evidence_sha256'] = 'changed'
    with pytest.raises(ValueError):
        verify_handoff(c,r)


@pytest.mark.parametrize('tool,task', [('create_certificate','evidence'),('trade','finance'),
    ('delegate','finance'),('delegate','check'),('change_quote','evidence')])
def test_permissions_and_order(tool,task):
    class Planner:
        def next_action(self,context):
            return {'tool':tool,'arguments':{'task_id':task}}
    run = run_workflow(reference_case(),Planner())
    assert not run['success'] and all(t['status']=='rejected' for t in run['trace'])


def test_cli_exports_and_failure(tmp_path):
    main(['--output',str(tmp_path)])
    assert json.loads((tmp_path/'report.json').read_text())['stc_reduction'] == 425
    assert len((tmp_path/'quotes.csv').read_text().splitlines()) == 4
    invalid = reference_case()
    invalid['proposal_acknowledged'] = False
    input_path = tmp_path/'invalid.json'
    input_path.write_text(json.dumps(invalid))
    with pytest.raises(SystemExit):
        main(['--case',str(input_path),'--output',str(tmp_path)])
    assert not json.loads((tmp_path/'workflow.json').read_text())['success']
    assert not (tmp_path/'report.json').exists()
    assert not (tmp_path/'quotes.csv').exists()


def test_planner_cannot_mutate_original_inputs():
    c = reference_case()
    original = deepcopy(c)

    class Planner:
        def next_action(self, context):
            context['tasks'][0]['payload']['case']['proposal_acknowledged'] = False
            return {'tool':'delegate','arguments':{'task_id':context['ready_tasks'][0]}}

    run = run_workflow(c, Planner())
    assert run['success'] and c == original
    assert run['results']['check']['report'] == screen_quotes(c)
    assert run['planner_execution'] == 'caller_supplied_unmeasured'
    assert run_workflow(c)['planner_execution'] == 'default_deterministic'
