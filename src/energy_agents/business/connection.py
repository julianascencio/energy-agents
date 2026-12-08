"""Audit supplied solar/BESS schedules at a shared meter; no dispatch or control."""

import argparse
import hashlib
import json
import math
from datetime import datetime, timedelta
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(files('energy_agents').joinpath(f'data/connection/{name}.json').read_text())


def reference_case():
    return data_file('case')


def number(value, name, low=0, high=1e9):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or not low <= value <= high):
        raise ValueError(f'{name} outside finite numeric bounds')
    return value


def validate_case(case):
    """Strictly labelled scenarios; a source snapshot is not external authentication."""
    if (case['version'], case['classification'], case['currency'], case['basis']) != (
            '1.0', 'synthetic', 'AUD', 'finite_window_before_tax'):
        raise ValueError('Require v1 synthetic finite-window AUD')
    if case['source'] != data_file('source'):
        raise ValueError('Source snapshot differs from reviewed evidence')
    for key in ('limitations', 'evidence_gaps'):
        if not isinstance(case[key], list) or not case[key] or not all(
                isinstance(x, str) and x.strip() for x in case[key]):
            raise ValueError('Explicit limitations and evidence gaps required')
    for key in ('export_limit_mw', 'import_limit_mw', 'battery_mw'):
        number(case[key], key, high=10000)
    number(case['battery_mwh'], 'battery_mwh', low=1e-6, high=100000)
    number(case['initial_energy_mwh'], 'initial_energy_mwh', high=case['battery_mwh'])
    for key in ('charge_efficiency', 'discharge_efficiency'):
        number(case[key], key, low=1e-6, high=1)
    number(case['wear_aud_per_discharged_mwh'], 'wear_aud_per_discharged_mwh')
    rows = case['hours']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 8760:
        raise ValueError('Require 1..8760 hourly rows')
    previous = None
    for row in rows:
        timestamp = datetime.fromisoformat(row['timestamp'])
        if timestamp.utcoffset() != timedelta(0) or (
                previous is not None and timestamp - previous != timedelta(hours=1)):
            raise ValueError('Require contiguous unique increasing UTC hours')
        previous = timestamp
        number(row['solar_mw'], 'solar_mw', high=10000)
        number(row['price_aud_mwh'], 'price_aud_mwh', low=-100000, high=100000)
    plans = case['plans']
    if not isinstance(plans, list) or not 2 <= len(plans) <= 20:
        raise ValueError('Require 2..20 supplied plans')
    ids = [p['id'] for p in plans]
    if any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Require unique nonempty plan IDs')
    if case['baseline_plan'] not in ids:
        raise ValueError('Baseline must name a supplied plan')
    for plan in plans:
        number(plan['window_fee_aud'], 'window_fee_aud')
        for key in ('charge_mw', 'discharge_mw'):
            if not isinstance(plan[key], list) or len(plan[key]) != len(rows):
                raise ValueError('Schedules must align with hourly data')
            for value in plan[key]:
                number(value, key, high=case['battery_mw'])


def connection_audit(case):
    """Curtail solar first to meet export limit; reject infeasible battery schedules.

    Each row is one hour. Charge/discharge are AC values, energy is internal MWh.
    No simultaneous charge/discharge; no battery spill; no import-limit repair.
    Equal initial/final inventory prevents free terminal-energy comparisons.
    """
    validate_case(case)
    plans = []
    for plan in case['plans']:
        energy = case['initial_energy_mwh']
        trace = []
        for h, charge, discharge in zip(
                case['hours'], plan['charge_mw'], plan['discharge_mw'], strict=True):
            if charge > 0 and discharge > 0:
                raise ValueError('Simultaneous charging and discharging is unsupported')
            before = energy
            energy += charge * case['charge_efficiency'] - discharge / case['discharge_efficiency']
            if not -1e-8 <= energy <= case['battery_mwh'] + 1e-8:
                raise ValueError('Battery energy bound violated')
            energy = min(case['battery_mwh'], max(0.0, energy))
            requested = h['solar_mw'] + discharge - charge
            curtail = max(0.0, requested - case['export_limit_mw'])
            if curtail > h['solar_mw'] + 1e-8:
                raise ValueError('Export limit cannot be met by solar curtailment alone')
            net = requested - curtail
            if net < -case['import_limit_mw'] - 1e-8:
                raise ValueError('Import limit violated')
            trace.append({
                'timestamp': h['timestamp'], 'solar_available_mwh': h['solar_mw'],
                'charge_mwh': charge, 'discharge_mwh': discharge,
                'energy_before_mwh': before, 'energy_after_mwh': energy,
                'curtailed_solar_mwh': curtail, 'net_export_mwh': net,
                'price_aud_mwh': h['price_aud_mwh'],
                'unconstrained_cash_aud': requested * h['price_aud_mwh'],
                'meter_cash_aud': net * h['price_aud_mwh'],
            })
        if not math.isclose(energy, case['initial_energy_mwh'], rel_tol=0, abs_tol=1e-8):
            raise ValueError('Plans must end with their initial stored energy')
        plans.append({'id': plan['id'], 'hours': trace})
    return {'input_sha256': digest(case), 'plans': plans}


def screen_connection(case, audit=None):
    reference = connection_audit(case)
    if audit is not None and audit != reference:
        raise ValueError('Changed or stale physical handoff')
    plans = []
    for plan, physical in zip(case['plans'], reference['plans'], strict=True):
        rows = physical['hours']
        cash = math.fsum(r['meter_cash_aud'] for r in rows)
        naive = math.fsum(r['unconstrained_cash_aud'] for r in rows)
        throughput = math.fsum(r['discharge_mwh'] for r in rows)
        wear = throughput * case['wear_aud_per_discharged_mwh']
        plans.append({
            'id': plan['id'], 'meter_cash_aud': cash,
            'unconstrained_cash_aud': naive,
            'unconstrained_minus_meter_cash_aud': naive-cash,
            'curtailed_solar_mwh': math.fsum(r['curtailed_solar_mwh'] for r in rows),
            'exported_mwh': math.fsum(max(0, r['net_export_mwh']) for r in rows),
            'imported_mwh': math.fsum(max(0, -r['net_export_mwh']) for r in rows),
            'discharged_mwh': throughput, 'wear_allowance_aud': wear,
            'window_fee_aud': plan['window_fee_aud'],
            'net_margin_aud': cash - wear - plan['window_fee_aud'],
        })
    baseline = next(p for p in plans if p['id'] == case['baseline_plan'])
    for plan in plans:
        plan['net_margin_change_vs_baseline_aud'] = plan['net_margin_aud']-baseline['net_margin_aud']
        plan['fee_headroom_vs_baseline_aud'] = (
            plan['net_margin_change_vs_baseline_aud'] + plan['window_fee_aud'])
    return {'classification': 'modelled_synthetic', 'currency': 'AUD',
            'horizon_hours': len(case['hours']), 'input_sha256': digest(case), 'plans': plans,
            'highest_supplied_margin_plan': max(plans, key=lambda p: p['net_margin_aud'])['id'],
            'limitations': list(case['limitations']), 'evidence_gaps': list(case['evidence_gaps']),
            'human_review_required': True, 'dispatch_authorized': False,
            'llm': {'executed': False, 'tokens': None, 'cost': None, 'latency': None}}


def edi_crosscheck(case):
    """Check every discharge step with the pinned EDI service envelope, not the grid."""
    import energy_methods.bess_service_envelope as method

    audit = connection_audit(case)
    metadata = data_file('edi_capabilities')
    actual = hashlib.sha256(Path(method.__file__).read_bytes()).hexdigest()
    if actual != metadata['source_sha256']:
        raise ValueError('Installed EDI source differs from inspected method')
    checked = 0
    for plan in audit['plans']:
        for row in plan['hours']:
            if row['discharge_mwh'] == 0:
                continue
            result = method.screen_bess_service(
                case['battery_mw'], case['battery_mwh'], 1,
                target_power_mw=row['discharge_mwh'],
                initial_soc_fraction=row['energy_before_mwh']/case['battery_mwh'],
                discharge_efficiency=case['discharge_efficiency'])
            if not result.meets_target or not math.isclose(
                    result.delivered_at_target_mwh, row['discharge_mwh'], abs_tol=1e-8):
                raise ValueError('EDI discharge cross-check disagrees')
            checked += 1
    return {'executed': True, 'checked_discharge_steps': checked, 'parity': True,
            'source_sha256': actual, 'catalogue_commit': metadata['commit'],
            'input_sha256': digest(case), 'scope': 'one-hour discharge envelopes only'}


def run_workflow(case, planner=None):
    def evidence(context):
        c = context['payload']['case']
        return {'success': True, 'case': c, 'audit': connection_audit(c),
                'validation': 'schema_and_arithmetic_not_source_truth'}

    def finance(context):
        upstream = context['upstream']['evidence']
        return {'success': True, 'report': screen_connection(upstream['case'], upstream['audit'])}

    return run_orchestrator(
        [AgentTask('evidence', 'evidence_contract', payload={'case': case}),
         AgentTask('finance', ROLE.id, dependencies=('evidence',))],
        {'evidence_contract': evidence, ROLE.id: finance}, planner, max_calls=4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', type=Path)
    parser.add_argument('--output', type=Path, default=Path('outputs/connection'))
    parser.add_argument('--edi', action='store_true')
    args = parser.parse_args()
    case = json.loads(args.case.read_text()) if args.case else reference_case()
    direct = screen_connection(case)
    workflow = run_workflow(case)
    if not workflow['success'] or workflow['results']['finance']['report'] != direct:
        raise RuntimeError('Scripted/direct parity failed')
    edi = edi_crosscheck(case) if args.edi else {'executed': False, 'parity': None}
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [('inputs', case), ('report', direct), ('workflow', workflow),
                        ('audit', connection_audit(case)), ('edi_execution', edi),
                        ('prompts', data_file('skill')), ('catalogue', data_file('edi_capabilities'))]:
        (args.output / f'{name}.json').write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')
    print(json.dumps(direct, indent=2))


if __name__ == '__main__':
    main()
