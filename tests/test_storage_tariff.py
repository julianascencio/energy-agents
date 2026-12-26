from copy import deepcopy

import pytest

from energy_agents.business.storage_tariff import (
    data_file,
    edi_crosscheck,
    evidence_audit,
    reference_case,
    run_workflow,
    screen_tariff,
)


def tiny():
    c = reference_case()
    c['assumptions'].update(capacity_mw=1, capex_inr=240, upfront_grant_inr=0,
        debt_inr=120, years=2, debt_years=2, debt_rate=0, equity_hurdle=0,
        minimum_cash_cover=1.5, bid_inr_per_mw_month=10,
        payment_factors=[1, .5], cash_costs_inr=[12, 12])
    return c


def test_hand_calculated_two_year_floor_and_baseline():
    r = screen_tariff(tiny())
    assert r['initial_equity_inr'] == 120
    assert r['annual_debt_service_inr'] == 60
    assert r['cash_tariff_floor'] == 17
    assert r['equity_tariff_floor'] == pytest.approx(264 / 18)
    assert r['required_tariff'] == 17
    assert r['bid']['years'][1]['cash_cover_proxy'] == .8
    assert r['average_year_baseline']['worst_cash_shortfall_inr'] == pytest.approx(14)
    assert not r['average_year_baseline']['passes_arithmetic_screen']
    assert r['screened']['equity_npv_at_hurdle_inr'] == 42
    assert r['screened']['passes_arithmetic_screen']


def test_equity_can_bind_and_debt_free_years_have_no_ratio():
    c = tiny()
    c['assumptions'].update(debt_inr=0, payment_factors=[1, 1])
    r = screen_tariff(c)
    assert r['cash_tariff_floor'] == 1
    assert r['equity_tariff_floor'] == 11
    assert r['required_tariff'] == 11
    assert r['screened']['equity_npv_at_hurdle_inr'] == 0
    assert all(row['cash_cover_proxy'] is None for row in r['screened']['years'])
    c['assumptions'].update(debt_inr=120, debt_years=1)
    r = screen_tariff(c)
    assert r['annual_debt_service_inr'] == 120
    assert r['screened']['years'][1]['debt_service_inr'] == 0
    assert r['screened']['years'][1]['cash_cover_proxy'] is None


def test_zero_payment_year_is_explicitly_infeasible():
    c = tiny()
    c['assumptions']['payment_factors'][1] = 0
    r = screen_tariff(c)
    assert r['required_tariff'] is None and r['screened'] is None
    assert r['impossible_years'] == [2]
    assert r['annual_cash_tariff_floors'][1] is None
    c['assumptions'].update(debt_years=1, cash_costs_inr=[12, 0])
    assert screen_tariff(c)['required_tariff'] is not None


def test_year_six_augmentation_drives_shortfall():
    c = reference_case()
    r = screen_tariff(c)
    assert r['required_tariff'] == pytest.approx(346046.4211699544)
    assert r['average_year_baseline']['worst_cash_shortfall_inr'] == pytest.approx(93198995.82937786)
    assert r['screened']['passes_arithmetic_screen']
    assert r['screened']['years'][5]['cash_cover_proxy'] == pytest.approx(1.25)
    c['assumptions']['cash_costs_inr'][5] -= 100000000
    assert screen_tariff(c)['required_tariff'] < r['required_tariff']


def test_threshold_minimality_and_sensitivity():
    c = reference_case()
    r = screen_tariff(c)
    c['assumptions']['bid_inr_per_mw_month'] = r['required_tariff'] - .01
    assert not screen_tariff(c)['bid']['passes_arithmetic_screen']
    for key in ('debt_rate', 'equity_hurdle', 'minimum_cash_cover'):
        changed = deepcopy(c)
        changed['assumptions'][key] += .02
        assert screen_tariff(changed)['required_tariff'] >= r['required_tariff']
    c['assumptions']['bid_inr_per_mw_month'] = 1e6
    assert screen_tariff(c)['tariff_increase_vs_bid'] == 0


@pytest.mark.parametrize('key,value', [
    ('years', True), ('years', 0), ('years', 41), ('debt_years', 13),
    ('debt_years', 1.5), ('capacity_mw', 0), ('capacity_mw', True),
    ('capex_inr', 0), ('capex_inr', float('nan')), ('debt_inr', -1),
    ('upfront_grant_inr', 2e9), ('debt_inr', 2e9), ('debt_rate', -.1),
    ('debt_rate', .6), ('equity_hurdle', float('inf')), ('minimum_cash_cover', .9),
    ('bid_inr_per_mw_month', -1), ('merchant_revenue_included', True),
    ('merchant_revenue_included', 0), ('payment_factors', [1]*11),
    ('payment_factors', [0]*12), ('payment_factors', [1.01]*12),
    ('payment_factors', [True]*12), ('cash_costs_inr', [-1]*12),
    ('cash_costs_inr', [float('nan')]*12), ('cash_costs_inr', [1]*13),
])
def test_reject_invalid_assumptions(key, value):
    c = reference_case()
    c['assumptions'][key] = value
    with pytest.raises(ValueError):
        screen_tariff(c)


@pytest.mark.parametrize('key,value', [('classification', 'observed'), ('currency', 'USD'),
    ('cash_basis', 'real'), ('authority', 'execute_bid'), ('limitations', [])])
def test_evidence_failure_blocks_finance(key, value):
    c = reference_case()
    c[key] = value
    assert run_workflow(c)['states'] == {'evidence': 'failed', 'finance': 'blocked'}


@pytest.mark.parametrize('key,value', [('url', 'https:///empty'), ('url', 'http://example.org'),
    ('publication_date', '2026-99-00'), ('reviewed_date', '2026-12-01'),
    ('classification', 'actual_cashflow'), ('title', '')])
def test_bad_source_rejected(key, value):
    c = reference_case()
    c['source'][key] = value
    with pytest.raises(ValueError):
        screen_tariff(c)


def test_tampered_audit_and_immutable_workflow():
    c = reference_case()
    before = deepcopy(c)
    audit = evidence_audit(c)
    audit['initial_equity_inr'] = 0
    with pytest.raises(ValueError, match='handoff'):
        screen_tariff(c, audit)
    r = run_workflow(c)
    assert r['success'] and r['results']['finance']['report'] == screen_tariff(c)
    assert c == before
    assert r['results']['finance']['report']['realised_benefit_inr'] is None
    assert not r['results']['finance']['report']['llm']['executed']
    assert data_file('skill')['role'] == 'project_finance_analyst'


@pytest.mark.parametrize('action', [{'tool': 'trade', 'arguments': {}},
    {'tool': 'delegate', 'arguments': {'task_id': 'finance'}},
    {'tool': 'delegate', 'arguments': {'task_id': 'evidence', 'override': True}}])
def test_permissions_and_dependency_order(action):
    class Bad:
        def next_action(self, context):
            return action
    r = run_workflow(reference_case(), Bad())
    assert not r['success'] and not r['results']
    assert all(t['status'] == 'rejected' for t in r['trace'])


def test_planner_cannot_mutate_case():
    class Mutator:
        def next_action(self, context):
            context['tasks'][0]['payload']['case']['assumptions']['capex_inr'] = 1
            return {'tool': 'delegate', 'arguments': {'task_id': context['ready_tasks'][0]}}
    c = reference_case()
    assert run_workflow(c, Mutator())['results']['finance']['report'] == screen_tariff(c)


def test_edi_factor_and_source_guard(monkeypatch):
    pytest.importorskip('energy_methods.wind_project_finance')
    r = edi_crosscheck(reference_case())
    assert r['executed'] and r['parity']
    assert r['unit_principal_factor'] == pytest.approx(.15582008990903382)
    assert edi_crosscheck(tiny())['unit_principal_factor'] == .5
    import energy_agents.business.storage_tariff as module
    bad = data_file('edi_capabilities')
    bad['source_sha256'] = '0'*64
    case = reference_case()
    monkeypatch.setattr(module, 'data_file', lambda _: bad)
    with pytest.raises(ValueError, match='source'):
        edi_crosscheck(case)
