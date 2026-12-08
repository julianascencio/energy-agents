"""
Auditing solar and battery schedules at a shared meter
====================================================================================================

Glenrowan's retrofit motivates this comparison; ALL dispatch, connection and
financial inputs here are SYNTHETIC, not Glenrowan data. No dispatch is optimized
or sent. See :doc:`/shared_connection` for the equations, evidence and limitations.
"""
from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.connection import (
    connection_audit,
    reference_case,
    run_workflow,
    screen_connection,
)

case = reference_case()
report = screen_connection(case)
workflow = run_workflow(case)
assert workflow['success'] and workflow['results']['finance']['report'] == report
audit = connection_audit(case)
print('SYNTHETIC AUD, 12 hourly intervals, before tax; not annual revenue or project valuation')
print('Plan | meter cash | unconstrained minus meter cash | wear | fee | net margin')
for plan in report['plans']:
    print(plan['id'], '|', *(round(plan[k], 2) for k in (
        'meter_cash_aud', 'unconstrained_minus_meter_cash_aud', 'wear_allowance_aud',
        'window_fee_aud', 'net_margin_aud')))
print('Scripted/direct parity: True. LLM runs: none; unmeasured LLM metrics: unknown.')

fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
hours = list(range(len(case['hours'])))
axes[0].plot(hours, [h['solar_mw'] for h in case['hours']], '--', color='gray',
             label='Available solar')
for plan in audit['plans']:
    axes[0].step(hours, [h['net_export_mwh'] for h in plan['hours']], where='mid',
                 label=plan['id'])
axes[0].axhline(case['export_limit_mw'], color='black', linestyle=':', label='Export limit')
axes[0].set(xlabel='Hour index (UTC)', ylabel='MW (hourly mean)', title='Shared connection meter')
axes[0].legend(fontsize=8)
for i, plan in enumerate(report['plans']):
    axes[1].bar(i-.18, plan['unconstrained_cash_aud'], .36, color='orange',
                label='Unconstrained cash' if i == 0 else None)
    axes[1].bar(i+.18, plan['meter_cash_aud'], .36, color='teal',
                label='Meter cash' if i == 0 else None)
axes[1].set(xticks=[0,1], xticklabels=['Overlapping','Shifted'], ylabel='AUD / 12 hours',
            title='Valuation before wear and fees')
axes[1].legend(fontsize=8)
for cap in (2,4,6,8):
    margins = []
    peaks = list(range(0,301,25))
    for peak in peaks:
        c = deepcopy(case)
        c['export_limit_mw'] = cap
        for i in (9,10):
            c['hours'][i]['price_aud_mwh'] = peak
        margins.append(screen_connection(c)['plans'][1]['net_margin_change_vs_baseline_aud'])
    axes[2].plot(peaks, margins, label=f'{cap} MW export')
axes[2].axhline(0, color='black', linewidth=.7)
axes[2].set(xlabel='Hours 9 and 10 price (AUD/MWh)', ylabel='Shifted minus overlapping (AUD)',
            title='Fees can exceed scenario benefit')
axes[2].legend(fontsize=8)
fig.suptitle('Synthetic shared-meter audit — supplied schedules, no field validation')
fig.tight_layout()

flat = deepcopy(case)
for row in flat['hours']:
    row['price_aud_mwh'] = 100
print('Flat AUD100/MWh sensitivity: shifted net-margin change AUD',
      round(screen_connection(flat)['plans'][1]['net_margin_change_vs_baseline_aud'], 2))
print('Equal-price sensitivity isolates curtailment: 3.61 MWh * AUD100/MWh - AUD50 fee = AUD311.')

if __name__ == '__main__':
    from pathlib import Path
    Path('outputs/connection').mkdir(parents=True, exist_ok=True)
    fig.savefig('outputs/connection/comparison.png', dpi=150)
