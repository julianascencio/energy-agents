"""Conditional bill-credit audit; no eligibility, scheduling or export authority."""

import argparse
import json
from copy import deepcopy
from datetime import date
from decimal import Decimal, InvalidOperation
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(files('energy_agents').joinpath(f'data/export_credit/{name}.json').read_text())


def reference_case():
    return data_file('case')


def edi_context():
    """Metadata-only adapter; dispatch is not executed or inferred from energy bins."""
    return data_file('edi_capabilities')


def quantity(value):
    if not isinstance(value, str) or len(value) > 24:
        raise ValueError('Use bounded decimal strings for kWh and AUD')
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError('Invalid decimal') from exc
    if not number.is_finite() or not 0 <= number <= 1000000000:
        raise ValueError('Quantity outside supported finite range')
    if number.as_tuple().exponent < -3:
        raise ValueError('At most three decimal places')
    return number


def validate_case(c):
    if (c['version'], c['currency'], c['classification']) != ('1.0', 'AUD', 'synthetic'):
        raise ValueError('Require version 1.0, AUD and synthetic customer inputs')
    if c['eligibility'] != 'unverified' or c['period_basis'] != 'user_classified_not_time_validated':
        raise ValueError('This screen cannot verify eligibility or tariff time windows')
    if not c['case_id'] or not c['horizon']:
        raise ValueError('Identify the case and horizon')
    s = c['source']
    if (s['url'] != SOURCE_URL or s['publisher'] != 'Western Australian Government'
            or s['publication_date'] != '2026-12-01'
            or date.fromisoformat(c['as_of']) < date.fromisoformat(s['publication_date'])):
        raise ValueError('Require the versioned government rate announcement')
    if c['rates_aud_kwh'] != {'peak': '0.050', 'off_peak': '0.015'}:
        raise ValueError('Rate changes require a new evidence/version review')
    quantity(c['assumed_incremental_cost_aud'])
    rows = c['exports']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
        raise ValueError('Require 1..1000 nonoverlapping export bins')
    ids = set()
    for r in rows:
        if not isinstance(r['id'], str) or not r['id'].strip() or r['id'] in ids:
            raise ValueError('Unique bin IDs required')
        ids.add(r['id'])
        if r['band'] not in {'peak', 'off_peak'}:
            raise ValueError('Unknown rate band')
        quantity(r['kwh'])
        if r['basis'] != 'exported_not_generated':
            raise ValueError('Credits apply to exports, not gross PV generation')


SOURCE_URL = ('https://www.wa.gov.au/government/media-statements/Cook%20Labor%20Government/'
              'WA-households-to-benefit-from-new-Solar-Export-Rewards-program--20261201')


def screen_credit(c):
    """Calculate an indicative credit, never an actual bill or participation decision."""
    validate_case(c)
    credits = [quantity(r['kwh']) * Decimal(c['rates_aud_kwh'][r['band']])
               for r in c['exports']]
    energy = sum((quantity(r['kwh']) for r in c['exports']), Decimal(0))
    gross = sum(credits, Decimal(0))
    naive = energy * Decimal('0.05')
    cost = quantity(c['assumed_incremental_cost_aud'])
    def money(n):
        return format(n.quantize(Decimal('.01')), 'f')

    return {
        'input_sha256': digest(c), 'classification': 'synthetic_conditional_scenario',
        'horizon': c['horizon'], 'currency': 'AUD',
        'baseline_no_credit_aud': '0.00', 'gross_credit_aud': money(gross),
        'naive_all_peak_credit_aud': money(naive),
        'overstatement_aud': money(naive-gross),
        'assumed_incremental_cost_aud': money(cost),
        'conditional_net_increment_aud': money(gross-cost),
        'break_even_incremental_cost_aud': money(gross),
        'bin_credit_aud_unrounded': [str(v) for v in credits],
        'eligibility_verified': False, 'export_authorized': False,
        'enrolment_authorized': False, 'human_review_required': True,
        'live_llm_executed': False, 'llm_cost': None, 'llm_tokens': None,
        'llm_latency_seconds': None,
        'limitations': [
            'Synthetic exports and costs; observed announcement rates; no field validation.',
            'Peak/off-peak allocation supplied by user, not checked against retailer terms.',
            'No import-bill savings, battery arbitrage, tax or changed export-limit benefit.',
            'No automatic annualization; horizon is explicitly supplied.',
            'Rounding once at total is illustrative, not verified retailer bill rounding.',
            'Eligibility, invitation, meter, connection approval and current terms unresolved.',
        ],
    }


def verify_handoff(c, report):
    if report != screen_credit(c):
        raise ValueError('Stale or altered finance handoff')
    return {'success': True, 'report': report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        validate_case(ctx['payload']['case'])
        return {'success': True, 'case': ctx['payload']['case']}

    def finance(ctx):
        case = ctx['upstream']['evidence']['case']
        if case != frozen:
            raise ValueError('Changed evidence handoff')
        return {'success': True, 'report': screen_credit(case)}

    def check(ctx):
        return verify_handoff(frozen, ctx['upstream']['finance']['report'])

    return run_orchestrator([
        AgentTask('evidence', 'evidence_contract', payload={'case': frozen}),
        AgentTask('finance', ROLE.id, dependencies=('evidence',)),
        AgentTask('check', 'arithmetic_check', dependencies=('finance',)),
    ], {'evidence_contract': evidence, ROLE.id: finance, 'arithmetic_check': check},
        planner, max_calls=5)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', type=Path)
    parser.add_argument('--output', type=Path, default=Path('outputs/export_credit'))
    args = parser.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [('inputs', c), ('workflow', run), ('edi_capabilities', edi_context())]:
        (args.output/f'{name}.json').write_text(json.dumps(value, indent=2)+'\n')
    if not run['success']:
        raise SystemExit('Validation failed; inspect workflow.json')
    print(json.dumps(run['results']['check']['report'], indent=2))


if __name__ == '__main__':
    main()
