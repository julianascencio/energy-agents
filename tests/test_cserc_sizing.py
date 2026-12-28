import json
from copy import deepcopy
from decimal import Decimal

import pytest

from energy_agents.business.cserc_sizing import (
    audit,
    main,
    reference_case,
    run_workflow,
    verify_handoff,
)


def test_published_example_and_conditional_budget():
    c = reference_case()
    before = deepcopy(c)
    r = audit(c)
    assert [Decimal(s['bess_mwh']) for s in r['scenarios']] == [10, 19, 25]
    assert [Decimal(s['equipment_budget_inr']) for s in r['scenarios']] == [
        180000000, 342000000, 450000000]
    assert Decimal(r['worked_minus_flat_budget_inr']) == 162000000
    assert Decimal(r['additive_minus_worked_budget_inr']) == 108000000
    assert r['interpretation_gap'] is True
    assert r['review_cost_inr'] == '100000'
    assert run_workflow(c)['results']['check']['report'] == r
    assert c == before
    for flag in ['compliance_verified', 'procurement_authorized', 'dispatch_authorized']:
        assert r[flag] is False
    assert r['llm'] == {'executed': False, 'tokens': None, 'cost': None, 'latency_seconds': None}


@pytest.mark.parametrize('solar,demand,worked,additive', [
    ('10', '10', '4', '4'), ('5', '10', '2', '2'),
    ('5', '4', '2.6', '3'), ('25', '10.5', '18.7', '24.5'),
    ('10.001', '10', '4.001', '4.0014')])
def test_threshold_and_mw_basis(solar, demand, worked, additive):
    c = reference_case()
    c.update(solar_mw_ac=solar, contract_demand_equivalent_mw=demand,
             demand_basis='explicit synthetic MW assumption')
    r = audit(c)
    assert Decimal(r['scenarios'][1]['bess_mwh']) == Decimal(worked)
    assert Decimal(r['scenarios'][2]['bess_mwh']) == Decimal(additive)


@pytest.mark.parametrize('bad', ['NaN', 'Infinity', '-1', '1e3', '1.0001', True, 25, None, ''])
def test_invalid_quantities_block_downstream(bad):
    c = reference_case()
    c['solar_mw_ac'] = bad
    with pytest.raises(ValueError):
        audit(c)
    assert run_workflow(c)['states'] == {
        'evidence': 'failed', 'finance': 'blocked', 'check': 'blocked'}


@pytest.mark.parametrize('key,value', [
    ('connection', 'off_grid'), ('technology', 'hydro'), ('project_kind', 'expansion'), ('cod', '2027-06-30'),
    ('cod', '2027-02-30'), ('cod', '20270701'), ('solar_mw_ac', '4.999'),
    ('contract_demand_equivalent_mw', '0'), ('contract_demand_equivalent_mw', '10.5'),
    ('demand_basis', ''), ('unit_cost_inr_per_kwh', '0'), ('classification', 'observed'),
    ('currency', 'USD'), ('compliance_verified', True), ('compliance_verified', 0),
    ('evidence', {}), ('horizon', 'annual savings'), ('review_cost_inr', '-1'),
])
def test_scope_and_evidence_gates(key, value):
    c = reference_case()
    c[key] = value
    assert not run_workflow(c)['success']


def test_extra_and_missing_keys():
    c = reference_case()
    c['execute_purchase'] = True
    with pytest.raises(ValueError):
        audit(c)
    del c['execute_purchase']
    del c['cod']
    assert not run_workflow(c)['success']


def test_unit_cost_sensitivity_and_no_false_savings():
    c = reference_case()
    c['unit_cost_inr_per_kwh'] = '9000'
    r = audit(c)
    assert Decimal(r['worked_minus_flat_budget_inr']) == 81000000
    assert Decimal(r['additive_minus_worked_budget_inr']) == 54000000
    assert 'savings' not in r and 'roi' not in r


@pytest.mark.parametrize('field,value', [
    ('procurement_authorized', True), ('evidence_gaps', []),
    ('worked_minus_flat_budget_inr', '0'), ('input_sha256', 'fake')])
def test_modified_handoff(field, value):
    c = reference_case()
    r = audit(c)
    r[field] = value
    with pytest.raises(ValueError):
        verify_handoff(c, r)


def test_stale_case_handoff():
    c = reference_case()
    r = audit(c)
    c['unit_cost_inr_per_kwh'] = '20000'
    with pytest.raises(ValueError):
        verify_handoff(c, r)


@pytest.mark.parametrize('tool,task', [('purchase', 'finance'), ('delegate', 'check')])
def test_forbidden_or_unready_planner(tool, task):
    class Planner:
        def next_action(self, _):
            return {'tool': tool, 'arguments': {'task_id': task}}
    assert not run_workflow(reference_case(), Planner())['success']


def test_cli_exports(tmp_path):
    main(['--output', str(tmp_path)])
    report = json.loads((tmp_path / 'report.json').read_text())
    assert report == audit(reference_case())
    assert json.loads((tmp_path / 'edi_execution.json').read_text()) == {'executed': False}
    assert json.loads((tmp_path / 'prompts.json').read_text())['prohibited']
