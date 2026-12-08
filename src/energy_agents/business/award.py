"""Read-only reconciliation of Brazilian storage auction selection prices."""

import argparse
import json
from copy import deepcopy
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
from importlib.resources import files
from pathlib import Path
from urllib.parse import urlsplit

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def _data(name):
    return json.loads(files('energy_agents').joinpath(f'data/award/{name}.json').read_text())


def reference_case():
    return _data('case')


def edi_context():
    """Bounded capability metadata adapter; never imports or executes upstream code."""
    return _data('edi_capabilities')


def _decimal(value, name, places, *, positive=False):
    # Decimal strings prevent silent float rounding and locale-dependent parsing.
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError(f'{name} requires a bounded decimal string')
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f'{name} is not decimal') from exc
    if not n.is_finite() or n < 0 or n > Decimal('1e15'):
        raise ValueError(f'{name} outside finite supported range')
    if n.as_tuple().exponent < -places or (positive and n == 0):
        raise ValueError(f'{name} has invalid precision or is zero')
    return n


def validate_case(case):
    """Validate declared provenance and units, not authenticity or legal eligibility."""
    if case['schema_version'] != '1.0' or case['currency'] != 'BRL':
        raise ValueError('Require schema 1.0 and BRL')
    if case['status'] != 'provisional_after_auction':
        raise ValueError('Only provisional auction observations are supported')
    if case['classification'] != 'observed_public_auction_rows':
        raise ValueError('Explicit observed-row classification required')
    as_of = date.fromisoformat(case['as_of'])
    if not isinstance(case['case_id'], str) or not case['case_id'].strip():
        raise ValueError('Identified case required')
    for key in ('auction', 'rule'):
        source = case['sources'][key]
        url = urlsplit(source['url'])
        if (url.scheme != 'https' or not url.netloc or url.username or url.password
                or not source['publisher'].strip() or not source['title'].strip()):
            raise ValueError('Require public HTTPS provenance')
        published = date.fromisoformat(source['publication_date'])
        event = date.fromisoformat(source['event_date'])
        verified = date.fromisoformat(source['verified_on'])
        if max(published, event) > verified or verified > as_of:
            raise ValueError('Source chronology inconsistent')
    rows = case['rows']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise ValueError('Supply 1..100 observed rows')
    seen = set()
    for row in rows:
        for key in ('project_id', 'name'):
            if not isinstance(row[key], str) or not row[key].strip():
                raise ValueError('Project identity required')
        if row['project_id'] in seen:
            raise ValueError('Duplicate project ID')
        seen.add(row['project_id'])
        if row['source'] != 'auction':
            raise ValueError('Row must reference the auction evidence')
        installed = _decimal(row['installed_mw'], 'installed_mw', 3, positive=True)
        injected = _decimal(row['injected_mw'], 'injected_mw', 3, positive=True)
        offered = _decimal(row['offered_mw'], 'offered_mw', 3, positive=True)
        if not offered <= injected <= installed:
            raise ValueError('Require offered <= injected <= installed MW')
        if _decimal(row['beta'], 'beta', 2) not in {Decimal('.9'), Decimal('1')}:
            raise ValueError('Only documented beta 0.9 or 1.0 supported')
        if type(row['years']) is not int or row['years'] != 15:
            raise ValueError('This product has a 15-year term')
        for key in ('price_brl_per_mw_year', 'reported_fixed_brl_year', 'reported_total_brl'):
            _decimal(row[key], key, 2)


def _money(n):
    return format(n.quantize(Decimal('.01')), 'f')


def audit_awards(case):
    """Reconcile RF = Pdisp * offered MW / beta with displayed-price rounding."""
    validate_case(case)
    result = []
    total_error = Decimal(0)
    total_reported = Decimal(0)
    with localcontext() as ctx:
        ctx.prec = 50
        for row in case['rows']:
            price, mw, beta, reported, term_total = (
                Decimal(row[k]) for k in ('price_brl_per_mw_year', 'offered_mw', 'beta',
                                         'reported_fixed_brl_year', 'reported_total_brl')
            )
            naive = price * mw
            reconstructed = naive / beta
            # Pdisp rounded to cents; reported RF rounded to cents independently.
            tolerance = Decimal('.005') * mw / beta + Decimal('.005')
            annual_ok = abs(reconstructed - reported) <= tolerance
            term_ok = abs(term_total - reported * row['years']) <= (
                Decimal('.005') * (row['years'] + 1)
            )
            error = reported - naive
            total_error += error
            total_reported += reported
            result.append({
                'project_id': row['project_id'], 'name': row['name'],
                'naive_brl_year': _money(naive),
                'reconstructed_brl_year': _money(reconstructed),
                'reported_brl_year': _money(reported),
                'interpretation_gap_brl_year': _money(error),
                'rounding_tolerance_brl_year': str(tolerance),
                'reconciled': annual_ok and term_ok,
                'annual_reconciled': annual_ok, 'term_reconciled': term_ok,
                'unindexed_term_total_brl': _money(reported * row['years']),
            })
        return {
            'input_sha256': digest(case), 'currency': 'BRL', 'status': case['status'],
            'classification': 'calculated_reconciliation_of_observed_rows',
            'all_reconciled': all(r['reconciled'] for r in result), 'rows': result,
            'reported_total_brl_year': _money(total_reported),
            'interpretation_gap_brl_year': _money(total_error),
            'human_review_required': True, 'spending_authorized': False,
            'live_llm_executed': False, 'llm_cost': None, 'llm_tokens': None,
            'llm_latency_seconds': None, 'realised_customer_benefit_brl': None,
            'limitations': [
                'Provisional snapshot; qualification can change awards. Refresh before decisions.',
                'Checks declared schema and arithmetic, not source authenticity or eligibility.',
                'Interpretation gap is not incremental revenue, profit or realised savings.',
                'Term total excludes indexation, deductions, tax, costs and discounting; not NPV.',
                'No merchant revenue stacking, bid submission, network fetch or asset control.',
                'No measured agent advantage, customer ROI or independent field validation.',
            ],
        }


def verify_handoff(case, report):
    """Reject tampered, stale or cross-case finance handoffs by full recomputation."""
    expected = audit_awards(case)
    if report != expected:
        raise ValueError('Finance handoff does not match the evidence-bound calculation')
    return {'success': expected['all_reconciled'], 'report': expected,
            'validation': 'deterministic_recomputation_not_independent_review'}


def run_workflow(case, planner=None):
    frozen = deepcopy(case)

    def evidence(context):
        c = context['payload']['case']
        validate_case(c)
        return {'success': True, 'case': c, 'input_sha256': digest(c)}

    def finance(context):
        handoff = context['upstream']['evidence']
        if handoff['input_sha256'] != digest(frozen) or handoff['case'] != frozen:
            raise ValueError('Evidence handoff changed')
        return {'success': True, 'report': audit_awards(handoff['case'])}

    def check(context):
        return verify_handoff(frozen, context['upstream']['finance']['report'])

    return run_orchestrator([
        AgentTask('evidence', 'evidence_contract', payload={'case': frozen}),
        AgentTask('finance', ROLE.id, dependencies=('evidence',)),
        AgentTask('check', 'arithmetic_check', dependencies=('finance',)),
    ], {'evidence_contract': evidence, ROLE.id: finance, 'arithmetic_check': check},
        planner, max_calls=5)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', type=Path)
    parser.add_argument('--output', type=Path, default=Path('outputs/auction_revenue'))
    args = parser.parse_args(argv)
    case = json.loads(args.case.read_text()) if args.case else reference_case()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'report.json').unlink(missing_ok=True)
    run = run_workflow(case)
    for name, value in (('inputs', case), ('workflow', run), ('edi_capabilities', edi_context())):
        (args.output / f'{name}.json').write_text(json.dumps(value, indent=2) + '\n')
    if not run['success']:
        raise SystemExit('Audit failed; inspect workflow.json. No action authorized.')
    report = run['results']['check']['report']
    (args.output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
