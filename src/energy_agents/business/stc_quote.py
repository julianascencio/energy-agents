"""Snapshot-based battery STC quote stress; no entitlement or price-change authority."""

import argparse
import csv
import json
from copy import deepcopy
from datetime import date
from decimal import ROUND_FLOOR, Decimal, InvalidOperation
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest

SNAPSHOT = '2026-12-12'
BASE_FACTORS = {2027: ('5.7', '5.2'), 2028: ('4.6', '4.1'),
                2029: ('3.6', '3.1'), 2030: ('2.6', '2.1')}
PROPOSED_FACTORS = {2027: ('5.7', '5', '4.4', '3.9'),
                    2028: ('3.4', '2.9', '2.4', '2'),
                    2029: ('1.7', '1.5', '1.3', '1'), 2030: ('0',)*4}


def data_file(name):
    return json.loads(files('energy_agents').joinpath(f'data/stc_quote/{name}.json').read_text())


def reference_case():
    return data_file('case')


def edi_context():
    """Return inspected capability metadata; no EDI model is executed."""
    return data_file('edi_capabilities')


def quantity(value, lower='0', upper='1000000'):
    if not isinstance(value, str) or not 1 <= len(value) <= 24:
        raise ValueError('Require bounded decimal strings')
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError('Invalid decimal') from exc
    if (not n.is_finite() or not Decimal(lower) <= n <= Decimal(upper)
            or n.as_tuple().exponent < -3):
        raise ValueError('Require finite bounded quantities with at most three decimals')
    return n


def certification_date(value):
    if not isinstance(value, str):
        raise ValueError('Require ISO date string')
    d = date.fromisoformat(value)
    if d.isoformat() != value or not 2027 <= d.year <= 2030:
        raise ValueError('Supported scenario dates: 2027-01-01 through 2030-12-31')
    return d


def certificate_count(usable_kwh, certified_on, policy):
    """Whole STCs per installation; proposed future rules are a scenario only."""
    capacity = quantity(usable_kwh, '5', '100')
    d = certification_date(certified_on)
    if policy not in {'baseline_snapshot', 'proposal_if_made'}:
        raise ValueError('Explicit policy scenario required')
    proposed = policy == 'proposal_if_made'
    factor = Decimal(PROPOSED_FACTORS[d.year][(d.month-1)//3] if proposed
                     else BASE_FACTORS[d.year][(d.month-1)//6])
    tier2_end, tier2_weight, tier3_weight = Decimal(28), Decimal('.6'), Decimal('.15')
    if proposed and d >= date(2027, 3, 1):
        tier2_weight = Decimal('.3')
    if proposed and d >= date(2027, 4, 1):
        tier2_end, tier3_weight = Decimal(25), Decimal(0)
    weighted = (min(capacity, Decimal(14))
                + max(Decimal(0), min(capacity, tier2_end)-14)*tier2_weight
                + max(Decimal(0), min(capacity, Decimal(50))-28)*tier3_weight)
    raw = weighted*factor
    return {'stcs': int(raw.to_integral_value(rounding=ROUND_FLOOR)),
            'unrounded_stcs': str(raw), 'factor': str(factor),
            'weighted_kwh': str(weighted), 'policy': policy}


def validate_case(c):
    if set(c) != {'version', 'case_id', 'as_of', 'currency', 'classification',
                  'proposal_acknowledged', 'eligibility', 'date_basis', 'quote_basis',
                  'evidence_id', 'assumed_net_aud_per_stc', 'review_cost_aud_per_installation',
                  'assumed_recovery_fraction', 'quotes'}:
        raise ValueError('Unexpected or missing case fields')
    if (c['version'], c['as_of'], c['currency'], c['classification']) != (
            '1.0', SNAPSHOT, 'AUD', 'synthetic'):
        raise ValueError('Use versioned synthetic AUD snapshot')
    if (c['proposal_acknowledged'] is not True or c['eligibility'] != 'unverified'
            or c['date_basis'] != 'assumed_installation_and_certification_same_date'
            or c['quote_basis'] != 'fixed_customer_net_price_installer_bears_stc_change'
            or c['evidence_id'] != 'au-battery-stc-20261211-v1'):
        raise ValueError('Conditional policy, eligibility and quote-risk assumptions required')
    if not isinstance(c['case_id'], str) or not c['case_id'].strip():
        raise ValueError('Case identity required')
    quantity(c['assumed_net_aud_per_stc'], upper='1000')
    quantity(c['review_cost_aud_per_installation'])
    quantity(c['assumed_recovery_fraction'], upper='1')
    if not isinstance(c['quotes'], list) or not 1 <= len(c['quotes']) <= 1000:
        raise ValueError('Require 1..1000 distinct quote groups')
    ids = set()
    for q in c['quotes']:
        if set(q) != {'id', 'usable_kwh', 'certified_on', 'installations'}:
            raise ValueError('Require exact quote group fields; capacity is usable kWh')
        if not isinstance(q['id'], str) or not q['id'].strip() or q['id'] in ids:
            raise ValueError('Unique quote group IDs required')
        ids.add(q['id'])
        if type(q['installations']) is not int or not 1 <= q['installations'] <= 10000:
            raise ValueError('Require bounded positive integer installation count')
        certificate_count(q['usable_kwh'], q['certified_on'], 'baseline_snapshot')


def money(n):
    return format(n.quantize(Decimal('.01')), 'f')


def screen_quotes(c):
    validate_case(c)
    price = quantity(c['assumed_net_aud_per_stc'])
    rows = []
    for q in c['quotes']:
        old = certificate_count(q['usable_kwh'], q['certified_on'], 'baseline_snapshot')
        new = certificate_count(q['usable_kwh'], q['certified_on'], 'proposal_if_made')
        count = q['installations']
        lost = (old['stcs']-new['stcs'])*count
        rows.append({**q, 'baseline_stcs_per_installation': old['stcs'],
                     'proposed_stcs_per_installation': new['stcs'],
                     'stc_reduction': lost, 'conditional_margin_exposure_aud': money(lost*price)})
    reduction = sum(r['stc_reduction'] for r in rows)
    exposure = reduction*price
    count = sum(q['installations'] for q in c['quotes'])
    cost = count*quantity(c['review_cost_aud_per_installation'])
    recovered = exposure*quantity(c['assumed_recovery_fraction'], upper='1')
    return {
        'input_sha256': digest(c), 'evidence_sha256': digest(data_file('evidence')),
        'classification': 'synthetic_conditional_policy_scenario', 'as_of': SNAPSHOT,
        'currency': 'AUD', 'horizon': [min(q['certified_on'] for q in c['quotes']),
                                     max(q['certified_on'] for q in c['quotes'])],
        'rows': rows, 'installations': count, 'stc_reduction': reduction,
        'no_rule_change_exposure_aud': '0.00',
        'conditional_margin_exposure_aud': money(exposure),
        'assumed_review_cost_aud': money(cost),
        'assumed_recovered_exposure_aud': money(recovered),
        'conditional_net_recovery_aud': money(recovered-cost),
        'break_even_recovery_fraction': str(cost/exposure) if exposure else None,
        'eligibility_verified': False, 'proposal_enacted_verified': False,
        'quote_change_authorized': False, 'certificate_creation_authorized': False,
        'human_review_required': True, 'live_llm_executed': False,
        'llm_metrics_scope': 'deterministic_calculator_only; caller planner unmeasured',
        'llm_cost': None, 'llm_tokens': None, 'llm_latency_seconds': None,
        'limitations': [
            'Proposed rules subject to regulations being made; snapshot, not current legal advice.',
            'Synthetic quotes; fixed customer net price and installer risk allocation assumed.',
            'Same dates in both policies: isolates policy change, not installation acceleration.',
            'Per-installation tier sum rounded down; proposed rounding assumed unchanged.',
            'STC value is assumed net of fees/tax, not an observed price or guaranteed payment.',
            'Eligibility, approved products, accreditation, nominal capacity and assignment unchecked.',
            'Recovery fraction and review costs assumed; no consent, repricing or realised savings.',
            'No battery dispatch, bill savings, sizing recommendation, financing or tax model.',
        ],
    }


def verify_handoff(c, report):
    if report != screen_quotes(c):
        raise ValueError('Stale or altered full finance report')
    return {'success': True, 'report': report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        validate_case(ctx['payload']['case'])
        return {'success': True, 'case': ctx['payload']['case']}

    def finance(ctx):
        case = ctx['upstream']['evidence']['case']
        if case != frozen:
            raise ValueError('Altered evidence handoff')
        return {'success': True, 'report': screen_quotes(case)}

    def check(ctx):
        return verify_handoff(frozen, ctx['upstream']['finance']['report'])

    run = run_orchestrator([
        AgentTask('evidence', 'evidence_contract', payload={'case': frozen}),
        AgentTask('finance', ROLE.id, dependencies=('evidence',)),
        AgentTask('check', 'arithmetic_check', dependencies=('finance',)),
    ], {'evidence_contract': evidence, ROLE.id: finance, 'arithmetic_check': check},
        planner, max_calls=5)
    run['planner_execution'] = ('default_deterministic' if planner is None
                                else 'caller_supplied_unmeasured')
    return run


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', type=Path)
    parser.add_argument('--output', type=Path, default=Path('outputs/stc_quote'))
    args = parser.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [('inputs', c), ('workflow', run), ('evidence', data_file('evidence')),
                        ('edi_capabilities', edi_context()), ('skill', data_file('skill'))]:
        (args.output/f'{name}.json').write_text(json.dumps(value, indent=2)+'\n')
    if not run['success']:
        for name in ('report.json', 'quotes.csv'):
            (args.output/name).unlink(missing_ok=True)
        raise SystemExit('Validation failed; inspect workflow.json')
    report = run['results']['check']['report']
    (args.output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    with (args.output/'quotes.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(report['rows'][0]))
        writer.writeheader()
        writer.writerows(report['rows'])
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
