"""Conditional PV export-limit release economics; never meter or control authority."""

import argparse
import json
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(files('energy_agents').joinpath(f'data/pv_release/{name}.json').read_text())


def reference_case():
    """Expand a disclosed synthetic daily profile into a complete UTC hour series."""
    c = data_file('case')
    profile = c.pop('synthetic_daily_pv_kw')
    load = c.pop('synthetic_constant_load_kw')
    start, end = instant(c['start']), instant(c['end'])
    c['hours'] = [{'timestamp': (start + timedelta(hours=i)).isoformat(),
                   'pv_kw': profile[i % 24], 'load_kw': load}
                  for i in range(int((end-start).total_seconds() // 3600))]
    return c


def edi_context():
    """Bounded capability discovery only; no prediction metric or storage simulation."""
    return data_file('edi_capabilities')


def instant(value):
    if not isinstance(value, str):
        raise ValueError('UTC timestamp required')
    t = datetime.fromisoformat(value)
    if t.utcoffset() != timedelta(0) or (t.minute, t.second, t.microsecond) != (0, 0, 0):
        raise ValueError('Require UTC timestamps on whole-hour boundaries')
    return t


def quantity(value, low='0', high='1000000'):
    if not isinstance(value, str) or not 1 <= len(value) <= 24:
        raise ValueError('Use bounded decimal strings')
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError('Invalid decimal') from exc
    if (not n.is_finite() or not Decimal(low) <= n <= Decimal(high)
            or n.as_tuple().exponent < -3):
        raise ValueError('Outside finite supported bounds or precision')
    return n


def validate_case(c):
    if (c['version'], c['classification'], c['currency'], c['basis']) != (
            '1.0', 'synthetic', 'EUR', 'conditional_before_tax_no_discount'):
        raise ValueError('Require versioned synthetic conditional EUR scenario')
    if c['evidence'] != data_file('source'):
        raise ValueError('Evidence differs from reviewed parliamentary snapshot')
    if c['scope'] != {
        'new_2027_rooftop': True, 'single_aggregated_installation': True,
        'direct_marketing': False, 'plug_in': False, 'zero_export': False,
        'eligibility_verified': False, 'legal_effect_verified': False,
    }:
        raise ValueError('Unsupported cohort or unverified legal claim')
    if not isinstance(c['case_id'], str) or not c['case_id'].strip():
        raise ValueError('Case ID required')
    capacity = quantity(c['installed_kw'], '3', '99.999')
    quantity(c['connection_limit_kw'], high=str(capacity))
    quantity(c['assumed_export_value_eur_kwh'], '-10', '10')
    quantity(c['incremental_cost_eur'])
    start, end = instant(c['start']), instant(c['end'])
    if start.year != 2027 or end <= start or end-start > timedelta(days=366):
        raise ValueError('Require finite 2027 scenario window up to 366 days')
    for plan in ('baseline', 'earlier'):
        if set(c[plan]) != {'meter_installed', 'control_installed', 'operator_test_passed'}:
            raise ValueError('All three distinct completion assumptions required')
        for value in c[plan].values():
            if value is not None:
                instant(value)
    rows = c['hours']
    if not isinstance(rows, list) or len(rows) != int((end-start).total_seconds()/3600):
        raise ValueError('Complete hourly window required; no missing bins or extrapolation')
    for i, row in enumerate(rows):
        if instant(row['timestamp']) != start + timedelta(hours=i):
            raise ValueError('Require unique contiguous increasing UTC hours')
        quantity(row['pv_kw'], high=str(capacity))
        quantity(row['load_kw'])


def completion(plan):
    """A missing assumed prerequisite leaves the temporary cap in place all window."""
    return None if any(v is None for v in plan.values()) else max(
        instant(v) for v in plan.values())


def physical_audit(c):
    validate_case(c)
    capacity = quantity(c['installed_kw'])
    connection = quantity(c['connection_limit_kw'])
    permanent = capacity >= 20
    totals = {}
    for name in ('baseline', 'earlier'):
        ready = completion(c[name])
        exported = curtailed = self_used = gross = Decimal(0)
        trace = []
        for row in c['hours']:
            pv, load = quantity(row['pv_kw']), quantity(row['load_kw'])
            own = min(pv, load)
            available = pv-own
            released = not permanent and ready is not None and instant(row['timestamp']) >= ready
            cap = min(connection, capacity if released else capacity * Decimal('.5'))
            export = min(available, cap)
            loss = available-export
            gross += pv
            self_used += own
            exported += export
            curtailed += loss
            trace.append({'timestamp': row['timestamp'], 'cap_kw': str(cap),
                          'export_kwh': str(export), 'curtailed_kwh': str(loss)})
        totals[name] = {'assumed_completion': ready.isoformat() if ready else None,
                        'export_kwh': str(exported), 'curtailed_kwh': str(curtailed),
                        'self_consumed_kwh': str(self_used), 'available_pv_kwh': str(gross),
                        'hours': trace}
    return {'input_sha256': digest(c), 'permanent_cap_scenario': permanent, 'plans': totals}


def money(n):
    return format(n.quantize(Decimal('.01'), rounding=ROUND_HALF_UP), 'f')


def screen_release(c, audit=None):
    physical = physical_audit(c)
    if audit is not None and audit != physical:
        raise ValueError('Changed or stale physical handoff')
    plans = physical['plans']
    delta = Decimal(plans['earlier']['export_kwh'])-Decimal(plans['baseline']['export_kwh'])
    gross = delta * quantity(c['assumed_export_value_eur_kwh'], '-10', '10')
    cost = quantity(c['incremental_cost_eur'])
    # The naive comparison drops the cap from day one and ignores all prerequisites.
    available = sum((max(Decimal(0), quantity(r['pv_kw'])-quantity(r['load_kw']))
                     for r in c['hours']), Decimal(0))
    return {
        'input_sha256': digest(c), 'classification': 'synthetic_conditional_scenario',
        'currency': 'EUR', 'start': c['start'], 'end_exclusive': c['end'],
        'permanent_cap_scenario': physical['permanent_cap_scenario'],
        'plans': {k: {a: b for a, b in v.items() if a != 'hours'} for k, v in plans.items()},
        'incremental_export_kwh': str(delta), 'gross_increment_eur': money(gross),
        'incremental_cost_eur': money(cost), 'net_increment_eur': money(gross-cost),
        'break_even_incremental_cost_eur': money(gross),
        'naive_unlimited_export_kwh': str(available),
        'naive_overstatement_vs_earlier_kwh': str(available-Decimal(plans['earlier']['export_kwh'])),
        'eligibility_verified': False, 'legal_effect_verified': False,
        'tariff_verified': False, 'meter_control_authorized': False,
        'human_review_required': True, 'realised_revenue_eur': None,
        'llm': {'executed': False, 'cost': None, 'tokens': None, 'latency_seconds': None},
        'edi_executed': False,
        'limitations': data_file('source')['limitations'],
    }


def verify_handoff(c, report):
    if report != screen_release(c):
        raise ValueError('Changed or stale finance handoff')
    return {'success': True, 'report': report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        case = ctx['payload']['case']
        return {'success': True, 'case': case, 'audit': physical_audit(case)}

    def finance(ctx):
        upstream = ctx['upstream']['evidence']
        if upstream['case'] != frozen:
            raise ValueError('Changed evidence handoff')
        return {'success': True, 'report': screen_release(frozen, upstream['audit'])}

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
    parser.add_argument('--case', type=Path, help='Expanded hourly JSON; see exported inputs.json')
    parser.add_argument('--output', type=Path, default=Path('outputs/pv_release'))
    args = parser.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    outputs = [('inputs', c), ('workflow', run), ('prompts', data_file('skill')),
               ('edi_capabilities', edi_context())]
    if not run['success']:
        for name in ('report', 'physical'):
            (args.output/f'{name}.json').unlink(missing_ok=True)
    if run['success']:
        outputs += [('report', run['results']['check']['report']), ('physical', physical_audit(c))]
    for name, value in outputs:
        (args.output/f'{name}.json').write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')
    if not run['success']:
        raise SystemExit('Validation failed; inspect workflow.json')
    print(json.dumps(run['results']['check']['report'], indent=2))


if __name__ == '__main__':
    main()
