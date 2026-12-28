"""Synthetic fixed-capacity tariff hurdle; no credit or bidding authorization."""

import argparse
import hashlib
import json
import math
from copy import deepcopy
from datetime import date
from importlib.resources import files
from pathlib import Path
from urllib.parse import urlparse

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE, _number
from .tandem import digest


def data_file(name):
    return json.loads(files('energy_agents').joinpath(f'data/storage_tariff/{name}.json').read_text())


def reference_case():
    return data_file('case')


def validate_case(case):
    """Validate declared evidence and scenario schema, not external source truth."""
    if (case['version'], case['classification'], case['currency'], case['cash_basis']) != (
            '1.0', 'synthetic', 'INR', 'nominal_year_end_pretax'):
        raise ValueError('Require synthetic INR nominal year-end pre-tax version 1.0')
    source = case['source']
    if source['classification'] != 'published_research_not_project_actuals':
        raise ValueError('Research is not project cash flow evidence')
    url = urlparse(source['url'])
    if url.scheme != 'https' or not url.netloc or not source['title'].strip():
        raise ValueError('Research title and HTTPS citation required')
    published = date.fromisoformat(source['publication_date'])
    if date.fromisoformat(source['reviewed_date']) < published:
        raise ValueError('Review cannot precede publication')
    if case['authority'] != 'advisory_only' or not case['limitations']:
        raise ValueError('Advisory authority and limitations required')
    a = case['assumptions']
    for key in ('years', 'debt_years'):
        if type(a[key]) is not int or not 1 <= a[key] <= 40:
            raise ValueError('Integer horizon 1..40 required')
    if a['debt_years'] > a['years']:
        raise ValueError('Debt must amortize within the model horizon')
    for key in ('capacity_mw', 'capex_inr', 'upfront_grant_inr', 'debt_inr',
                'bid_inr_per_mw_month'):
        _number(a[key], key, upper=1e13)
    if a['capacity_mw'] <= 0 or a['capex_inr'] <= 0:
        raise ValueError('Positive power and CAPEX required')
    if a['upfront_grant_inr'] + a['debt_inr'] >= a['capex_inr']:
        raise ValueError('Positive initial equity required; grant and debt cannot overfund CAPEX')
    for key in ('debt_rate', 'equity_hurdle'):
        _number(a[key], key, upper=.5)
    _number(a['minimum_cash_cover'], 'minimum cash cover', lower=1, upper=5)
    for key in ('payment_factors', 'cash_costs_inr'):
        if not isinstance(a[key], list) or len(a[key]) != a['years']:
            raise ValueError('Annual vectors must match horizon')
        for value in a[key]:
            _number(value, key, upper=1 if key == 'payment_factors' else 1e13)
    if not any(a['payment_factors']):
        raise ValueError('At least one year must earn revenue')
    if a['merchant_revenue_included'] is not False:
        raise ValueError('Uncontracted merchant income is excluded from this fixed-tariff screen')


def _payment(a):
    # Present value of one annual currency unit: identical cash timing to debt.py.
    factor = math.fsum((1 + a['debt_rate']) ** -y for y in range(1, a['debt_years'] + 1))
    return a['debt_inr'] / factor


def evidence_audit(case):
    validate_case(case)
    a = case['assumptions']
    return {'input_sha256': digest(case), 'source': deepcopy(case['source']),
            'initial_equity_inr': a['capex_inr'] - a['upfront_grant_inr'] - a['debt_inr'],
            'validation': 'schema_and_arithmetic_not_source_truth'}


def screen_tariff(case, audit=None):
    expected = evidence_audit(case)
    if audit is not None and audit != expected:
        raise ValueError('Evidence handoff differs from the input-bound audit')
    a = case['assumptions']
    service = _payment(a)
    coefficients = [12 * a['capacity_mw'] * f for f in a['payment_factors']]
    payments = [service if y < a['debt_years'] else 0 for y in range(a['years'])]
    discount = [(1 + a['equity_hurdle']) ** -(y + 1) for y in range(a['years'])]
    equity_floor = max(0, (expected['initial_equity_inr'] + math.fsum(
        (cost + pay) * d for cost, pay, d in zip(a['cash_costs_inr'], payments, discount)
    )) / math.fsum(c * d for c, d in zip(coefficients, discount)))
    floors, impossible = [], []
    for y, (c, cost, pay) in enumerate(zip(coefficients, a['cash_costs_inr'], payments)):
        # Debt-free years still require nonnegative operating cash, not a fictional DSCR.
        required = cost + pay * a['minimum_cash_cover']
        if c == 0:
            floors.append(None if required else 0.0)
            if required:
                impossible.append(y + 1)
        else:
            floors.append(required / c)
    cash_floor = None if impossible else max(floors)
    required_tariff = None if cash_floor is None else max(cash_floor, equity_floor)
    # Deliberately weak benchmark: a ratio of sums ignores the timing of shortfalls.
    average_floor = math.fsum(cost + pay * a['minimum_cash_cover']
                             for cost, pay in zip(a['cash_costs_inr'], payments)) / sum(coefficients)
    baseline_tariff = max(average_floor, equity_floor)

    def evaluate(tariff):
        rows = []
        for y, (c, cost, pay, d) in enumerate(zip(
                coefficients, a['cash_costs_inr'], payments, discount)):
            cash = tariff * c - cost
            target = pay * a['minimum_cash_cover']
            rows.append({'year': y + 1, 'revenue_inr': tariff * c, 'cash_cost_inr': cost,
                         'cash_before_debt_inr': cash, 'debt_service_inr': pay,
                         'cash_cover_proxy': cash / pay if pay else None,
                         'equity_cash_inr': cash - pay,
                         'discounted_equity_cash_inr': (cash - pay) * d,
                         'target_cash_shortfall_inr': max(0, target - cash)})
        npv = math.fsum(r['discounted_equity_cash_inr'] for r in rows) - expected['initial_equity_inr']
        return {'tariff_inr_per_mw_month': tariff, 'years': rows,
                'equity_npv_at_hurdle_inr': npv,
                'worst_cash_shortfall_inr': max(r['target_cash_shortfall_inr'] for r in rows),
                'passes_arithmetic_screen': npv >= -1e-5 and all(
                    r['target_cash_shortfall_inr'] <= 1e-5 for r in rows)}

    return {'classification': 'modelled_synthetic', 'currency': 'INR',
            'input_sha256': digest(case), 'initial_equity_inr': expected['initial_equity_inr'],
            'annual_debt_service_inr': service, 'annual_cash_tariff_floors': floors,
            'impossible_years': impossible, 'cash_tariff_floor': cash_floor,
            'equity_tariff_floor': equity_floor, 'required_tariff': required_tariff,
            'bid': evaluate(a['bid_inr_per_mw_month']),
            'average_year_baseline': evaluate(baseline_tariff),
            'screened': evaluate(required_tariff) if required_tariff is not None else None,
            'tariff_increase_vs_bid': max(0, required_tariff - a['bid_inr_per_mw_month'])
                if required_tariff is not None else None,
            'human_review_required': True, 'bankability_verified': False,
            'realised_benefit_inr': None, 'limitations': deepcopy(case['limitations']),
            'llm': {'executed': False, 'cost': None, 'tokens': None, 'latency': None}}


def edi_crosscheck(case):
    """Execute EDI's unit-principal annual amortization factor; no FX conversion.

    Only the dimensionless repayment factor is reused from a USD-labelled API.
    Wind output, merchant cash flow and covenant calculations are not invoked.
    """
    import energy_methods.wind_project_finance as method

    validate_case(case)
    context = data_file('edi_capabilities')
    actual = hashlib.sha256(Path(method.__file__).read_bytes()).hexdigest()
    if actual != context['source_sha256']:
        raise ValueError('Installed EDI source differs from the inspected version')
    a = case['assumptions']
    factor = method.constant_annual_debt_payment(1.0, a['debt_rate'], a['debt_years'])
    if not math.isclose(factor * a['debt_inr'], _payment(a), rel_tol=1e-12, abs_tol=1e-6):
        raise ValueError('EDI amortization factor disagrees')
    return {'executed': True, 'parity': True, 'unit_principal_factor': factor,
            'scope': 'annual amortization factor only', 'source_sha256': actual,
            'commit': context['commit'], 'input_sha256': digest(case)}


def run_workflow(case, planner=None):
    def evidence(context):
        c = context['payload']['case']
        return {'success': True, 'case': c, 'audit': evidence_audit(c)}

    def finance(context):
        upstream = context['upstream']['evidence']
        return {'success': True, 'report': screen_tariff(upstream['case'], upstream['audit'])}

    return run_orchestrator(
        [AgentTask('evidence', 'evidence_contract', payload={'case': deepcopy(case)}),
         AgentTask('finance', ROLE.id, dependencies=('evidence',))],
        {'evidence_contract': evidence, ROLE.id: finance}, planner, max_calls=4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', type=Path)
    parser.add_argument('--output', type=Path, default=Path('outputs/storage_tariff'))
    parser.add_argument('--edi', action='store_true')
    args = parser.parse_args()
    case = json.loads(args.case.read_text()) if args.case else reference_case()
    report, workflow = screen_tariff(case), run_workflow(case)
    if not workflow['success'] or workflow['results']['finance']['report'] != report:
        raise RuntimeError('Direct/scripted workflow parity failed')
    edi = edi_crosscheck(case) if args.edi else {'executed': False, 'parity': None}
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [('inputs', case), ('report', report), ('workflow', workflow),
                        ('edi_execution', edi), ('edi_capabilities', data_file('edi_capabilities')),
                        ('skill', data_file('skill'))]:
        (args.output / (name + '.json')).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'required_tariff': report['required_tariff'],
                      'baseline_worst_shortfall': report['average_year_baseline']['worst_cash_shortfall_inr'],
                      'scripted_parity': True, 'edi': edi}, indent=2))


if __name__ == '__main__':
    main()
